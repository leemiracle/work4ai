# Page: Overview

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

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Setup/Setup.vdproj](Setup/Setup.vdproj)
- [UE Explorer.sln](UE Explorer.sln)
- [UE Explorer/Native Tables/NativesTableList_SuddenAttack2.NTL](UE Explorer/Native Tables/NativesTableList_SuddenAttack2.NTL)
- [UE Explorer/Program.cs](UE Explorer/Program.cs)
- [UE Explorer/UEExplorer.csproj](UE Explorer/UEExplorer.csproj)
- [UE Explorer/UI/Tabs/UC_Options.Designer.cs](UE Explorer/UI/Tabs/UC_Options.Designer.cs)
- [UE Explorer/UI/Tabs/UC_Options.cs](UE Explorer/UI/Tabs/UC_Options.cs)
- [UE Explorer/UI/Tabs/UC_Options.nl.resx](UE Explorer/UI/Tabs/UC_Options.nl.resx)
- [UE Explorer/UI/Tabs/UC_Options.resx](UE Explorer/UI/Tabs/UC_Options.resx)

</details>



## Purpose and Scope

This document describes the overall architecture of UE Explorer, including the technology stack, solution structure, layered design, key dependencies, and how major components interact. For details about specific subsystems, see:
- Application startup and main window: [Application Lifecycle](#3)
- Package browsing and decompilation: [Package Explorer](#4)
- Binary data inspection: [Hex Viewer System](#5)
- Plugin architecture: [Extension System](#9)

---

## Technology Stack and Platform

UE Explorer is built on **.NET Framework 4.8** as a Windows desktop application using a hybrid UI approach.

| Technology | Purpose | Version/Details |
|------------|---------|-----------------|
| .NET Framework | Runtime platform | 4.8 (target framework) |
| Windows Forms | Primary UI framework | Native .NET WinForms |
| WPF | Text editing and modern controls | For AvalonEdit integration |
| C# | Primary language | Language version 12 |
| MSBuild SDK | Build system | Microsoft.NET.Sdk |

The project targets **AnyCPU** with overflow checking enabled in both Debug and Release configurations ([UEExplorer.csproj:52](), [UEExplorer.csproj:67-77]()).

**Sources:** [UE Explorer/UEExplorer.csproj:1-66]()

---

## Solution Structure

The UE Explorer solution consists of multiple projects organized to separate concerns and enable extensibility.

```mermaid
graph TB
    subgraph "Main Application"
        UEExplorer["UEExplorer.csproj<br/>(Main executable)"]
    end
    
    subgraph "Core Libraries"
        UELib["Eliot.UELib.csproj<br/>(Package parser)"]
        Utilities["Eliot.Utilities.csproj<br/>(Common utilities)"]
    end
    
    subgraph "Extension Modules"
        ExecGen["Eliot.Extensions.ExecGenerator.csproj<br/>(Code generation plugin)"]
        NTLGen["Eliot.Extensions.NTLGenerator.csproj<br/>(Native table plugin)"]
    end
    
    subgraph "Installation"
        Setup["Setup.vdproj<br/>(Windows installer)"]
    end
    
    subgraph "Testing"
        UELibTest["Eliot.UELib.Test.csproj<br/>(Unit tests)"]
        UELibBench["Eliot.UELib.Benchmark.csproj<br/>(Performance tests)"]
    end
    
    UEExplorer --> UELib
    UEExplorer --> Utilities
    ExecGen --> UEExplorer
    ExecGen --> UELib
    NTLGen --> UELib
    Setup --> UEExplorer
    Setup --> UELib
    Setup --> Utilities
    Setup --> ExecGen
    Setup --> NTLGen
    UELibTest --> UELib
    UELibBench --> UELib
```

**Project Dependency Notes:**
- `UEExplorer` (main app) depends on `UELib` and `Utilities` ([UE Explorer.sln:7-9]())
- `ExecGenerator` has a circular dependency on `UEExplorer` - it references the main app for UI integration ([UE Explorer.sln:13-16]())
- Both test projects depend only on `UELib` ([UE Explorer.sln:30-33]())

**Sources:** [UE Explorer.sln:1-134](), [UE Explorer/UEExplorer.csproj:230-232]()

---

## Layered Architecture

UE Explorer follows a classic **four-tier architecture** that separates UI, application logic, data processing, and infrastructure concerns.

```mermaid
graph TB
    subgraph Presentation["Presentation Layer"]
        ProgramForm["ProgramForm<br/>(Main window)"]
        PackageExplorer["UC_PackageExplorer<br/>(Primary tab control)"]
        HexViewer["HexViewerControl<br/>HexViewerForm"]
        ScriptEditor["UC_UClassFile<br/>(Text editor tab)"]
        OptionsTab["UC_Options<br/>(Settings UI)"]
        TabSystem["TabsCollection<br/>(Tab management)"]
    end
    
    subgraph AppCore["Application Core"]
        ProgramMain["Program.cs<br/>(Entry point)"]
        Settings["XMLSettings<br/>(Configuration)"]
        Extensions["IExtension<br/>(Plugin interface)"]
        ExportHelpers["ExportHelpers<br/>(Export logic)"]
    end
    
    subgraph DataProcessing["Data Processing Layer"]
        UELibPackage["UnrealPackage<br/>(UELib)"]
        Decompiler["IUnrealDecompilable<br/>(Decompilation)"]
        NativeTables["NativesTablePackage<br/>(.NTL files)"]
        ObjectModel["UObject derivatives<br/>(UClass, UFunction, etc.)"]
    end
    
    subgraph Infrastructure["Infrastructure Layer"]
        Resources["Resources.resx<br/>(Localization)"]
        AppConfig["App.config<br/>(Build settings)"]
        UserHistory["UserHistory.settings<br/>(User state)"]
        LogManager["LogManager<br/>(Logging)"]
    end
    
    ProgramForm --> ProgramMain
    PackageExplorer --> UELibPackage
    PackageExplorer --> Decompiler
    ScriptEditor --> Resources
    OptionsTab --> Settings
    TabSystem --> ProgramForm
    
    ProgramMain --> Settings
    ProgramMain --> Extensions
    ProgramMain --> LogManager
    Settings --> AppConfig
    Settings --> UserHistory
    
    ExportHelpers --> UELibPackage
    Decompiler --> NativeTables
    UELibPackage --> ObjectModel
    
    ProgramForm -.-> Resources
    PackageExplorer -.-> Resources
```

**Layer Responsibilities:**

| Layer | Key Classes | Purpose |
|-------|-------------|---------|
| **Presentation** | `ProgramForm`, `UC_PackageExplorer`, `HexViewerControl` | All user interface components and event handling |
| **Application Core** | `Program`, `XMLSettings`, `ExportHelpers` | Application lifecycle, configuration, core business logic |
| **Data Processing** | `UnrealPackage`, `IUnrealDecompilable`, `UObject` | Package parsing, decompilation, object model (provided by UELib) |
| **Infrastructure** | `Resources`, `LogManager`, `Settings.Designer` | Cross-cutting concerns like logging, localization, persistence |

**Sources:** [UE Explorer/Program.cs:23-66](), [UE Explorer/UEExplorer.csproj:1-294]()

---

## Third-Party Dependencies

UE Explorer integrates several external libraries to provide functionality beyond the core .NET Framework.

```mermaid
graph LR
    subgraph "UI Libraries"
        AvalonEdit["AvalonEdit 6.3.1<br/>(WPF text editor)<br/>License: LGPL 3.0"]
        StormTab["Storm.TabControl 1.0<br/>(Tab control)<br/>License: LGPL 2.1"]
        WebView2["WebView2 1.0.3351<br/>(Embedded browser)<br/>License: Microsoft"]
    end
    
    subgraph "Utility Libraries"
        AutoUpdater["AutoUpdater.NET 1.9.2<br/>(Update checking)<br/>License: MIT"]
        Reactive["System.Reactive 6.0<br/>(Reactive extensions)<br/>License: MIT"]
        VisualBasic["Microsoft.VisualBasic 10.3<br/>(SingleInstanceApp)<br/>License: MIT"]
    end
    
    subgraph "Runtime Libraries"
        Memory["System.Memory 4.0.1<br/>(Span support)<br/>License: MIT"]
        Unsafe["System.Runtime.CompilerServices.Unsafe 6.0.3<br/>(Low-level ops)<br/>License: MIT"]
        Resources["System.Resources.Extensions 9.0.7<br/>(Resource serialization)<br/>License: MIT"]
    end
    
    UEExplorer["UEExplorer.exe"] --> AvalonEdit
    UEExplorer --> StormTab
    UEExplorer --> WebView2
    UEExplorer --> AutoUpdater
    UEExplorer --> Reactive
    UEExplorer --> VisualBasic
    UEExplorer --> Memory
    UEExplorer --> Unsafe
    UEExplorer --> Resources
```

**Dependency Details:**

- **AvalonEdit**: Provides the syntax-highlighted text editor for UnrealScript viewing ([UE Explorer/UEExplorer.csproj:105]())
- **Storm.TabControl**: Third-party tab control with enhanced features, referenced as a local DLL ([UE Explorer/UEExplorer.csproj:96-99]())
- **WebView2**: Powers the homepage tab using Chromium-based web rendering ([UE Explorer/UEExplorer.csproj:106]())
- **AutoUpdater.NET**: Handles automatic update checks and installation ([UE Explorer/UEExplorer.csproj:104]())
- **System.Reactive**: Used for observable patterns in UI updates ([UE Explorer/UEExplorer.csproj:107]())
- **Microsoft.VisualBasic**: Required for `SingleInstanceApplication` pattern ([UE Explorer/Program.cs:82-113]())

**Sources:** [UE Explorer/UEExplorer.csproj:95-111](), [UE Explorer/UEExplorer.csproj:268-278]()

---

## Configuration Management Architecture

Configuration is managed through a multi-tier system combining build-time settings, user preferences, and runtime state.

```mermaid
graph TB
    subgraph Sources["Configuration Sources"]
        AppConfig["App.config<br/>(Build-time)"]
        XMLSettings["UEExplorerConfig.xml<br/>(User preferences)"]
        UserHistory["UserHistory.settings<br/>(Window state)"]
        NTLFiles[".NTL Files<br/>(Native tables)"]
    end
    
    subgraph Runtime["Runtime Access Layer"]
        SettingsDesigner["Settings.Designer.cs<br/>(Auto-generated)"]
        ProgramOptions["Program.Options<br/>(XMLSettings instance)"]
        UnrealConfig["UnrealConfig<br/>(Static UELib config)"]
    end
    
    subgraph Consumers["Configuration Consumers"]
        ProgramForm["ProgramForm<br/>(Window state)"]
        UCOptions["UC_Options<br/>(Settings UI)"]
        PackageExplorer["UC_PackageExplorer<br/>(NTL selection)"]
        UELibPackage["UnrealPackage<br/>(Init flags)"]
    end
    
    AppConfig --> SettingsDesigner
    XMLSettings --> ProgramOptions
    UserHistory --> SettingsDesigner
    
    ProgramOptions --> UCOptions
    ProgramOptions --> PackageExplorer
    ProgramOptions --> UELibPackage
    UnrealConfig --> UELibPackage
    
    NTLFiles --> UnrealConfig
    
    UCOptions -->|"SaveConfig()"| XMLSettings
    ProgramForm -->|Reads/Writes| UserHistory
```

**Configuration Loading Flow:**

1. **Application Start**: `Program.Main()` calls `Program.LoadConfig()` ([Program.cs:26](), [Program.cs:165-223]())
2. **XML Deserialization**: Reads `UEExplorerConfig.xml` from `Application.UserAppDataPath` ([Program.cs:158](), [Program.cs:167-181]())
3. **Apply to UELib**: Settings like `SuppressComments`, `PreBeginBracket`, `Indention` are copied to `UnrealConfig` static properties ([Program.cs:190-223]())
4. **Variable Types**: Custom array type definitions are parsed and stored in `UnrealConfig.VariableTypes` ([Program.cs:250-263]())

**Configuration Classes:**

```mermaid
classDiagram
    class XMLSettings {
        +string NTLPath
        +UnrealPackage.InitFlags InitFlags
        +bool bForceVersion
        +ushort Version
        +bool bForceLicenseeMode
        +ushort LicenseeMode
        +bool bSuppressComments
        +string PreBeginBracket
        +string PreEndBracket
        +int Indention
        +string UEModelAppPath
        +List~string~ VariableTypes
    }
    
    class UnrealConfig {
        +static bool SuppressComments
        +static string PreBeginBracket
        +static string PreEndBracket
        +static string Indention
        +static Dictionary VariableTypes
    }
    
    class Program {
        +static XMLSettings Options
        +static void LoadConfig()
        +static void SaveConfig()
        +static void CopyVariableTypes()
    }
    
    Program --> XMLSettings
    Program --> UnrealConfig
```

**Sources:** [UE Explorer/Program.cs:155-287](), [UE Explorer/UI/Tabs/UC_Options.cs:21-122]()

---

## Application Entry Point and Initialization

The application uses a **single-instance pattern** to prevent multiple windows from opening the same file.

```mermaid
sequenceDiagram
    participant User
    participant ProgramMain["Program.Main()"]
    participant LogManager["LogManager"]
    participant SingleInstance["SingleInstanceApplication"]
    participant ProgramForm["ProgramForm"]
    
    User->>ProgramMain: Launch application
    ProgramMain->>LogManager: StartLogStream()
    Note over LogManager: Creates Log.txt in AppData
    
    ProgramMain->>ProgramMain: Parse command line args
    
    alt Console mode (-console flag)
        ProgramMain->>ProgramForm: new ProgramConsole()
    else Single instance (default)
        ProgramMain->>SingleInstance: new SingleInstanceApplication()
        SingleInstance->>SingleInstance: Set IsSingleInstance = true
        SingleInstance->>ProgramForm: OnCreateMainForm()
        Note over ProgramForm: Main window created
        
        alt Instance already running
            User->>SingleInstance: Launch with file
            SingleInstance->>ProgramForm: OnStartupNextInstance()
            ProgramForm->>ProgramForm: LoadFromFile(args[i])
            Note over ProgramForm: Existing window brought to foreground
        end
    end
    
    ProgramForm->>User: Display main window
```

**Key Classes and Methods:**

- **`Program.Main()`**: Entry point that configures logging, parses arguments, and creates the application instance ([Program.cs:26-66]())
- **`SingleInstanceApplication`**: Inherits from `WindowsFormsApplicationBase` to implement single-instance behavior ([Program.cs:82-113]())
- **`OnStartupNextInstance()`**: Handles files passed to a second instance by loading them in the existing window ([Program.cs:101-112]())
- **`LogManager`**: Manages console output redirection to `Log.txt` in the AppData directory ([Program.cs:115-153]())

**Command Line Options:**

| Argument | Behavior |
|----------|----------|
| `-console` | Launches console mode instead of GUI ([Program.cs:40-45]()) |
| `-newwindow` | Forces a new window instance, bypassing single-instance logic ([Program.cs:46-50]()) |
| File path | Opens the specified package file ([Program.cs:107-110]()) |

**Sources:** [UE Explorer/Program.cs:23-113](), [UE Explorer/Program.cs:115-153]()

---

## Data Flow: Package Loading Pipeline

The package loading process transforms binary `.upk`/`.u` files into a navigable object model.

```mermaid
graph TB
    subgraph Input["Input Stage"]
        UserFile["User selects<br/>.upk or .u file"]
        NTLFile["Native Table<br/>.NTL file"]
    end
    
    subgraph Parsing["UELib Parsing Layer"]
        UStream["UStream<br/>(Binary reader)"]
        PackageHeader["Read package header<br/>(Version, Flags, GUID)"]
        NameTable["Read name table<br/>(String pool)"]
        ImportTable["Read import table<br/>(External references)"]
        ExportTable["Read export table<br/>(Object metadata)"]
    end
    
    subgraph ObjectModel["Object Model Construction"]
        UObjectFactory["UObjectFactory<br/>(Object creation)"]
        UClass["UClass instances<br/>(Class definitions)"]
        UFunction["UFunction instances<br/>(Function bytecode)"]
        UProperty["UProperty instances<br/>(Field definitions)"]
        UStruct["UStruct instances<br/>(Data structures)"]
    end
    
    subgraph Presentation["Presentation Layer"]
        PackageTree["Classes TreeView<br/>(Hierarchy)"]
        ContentTree["Content TreeView<br/>(All objects)"]
        TablesView["Import/Export tables<br/>(DataGridView)"]
        MetadataPanel["Metadata display<br/>(Properties)"]
    end
    
    UserFile --> UStream
    UStream --> PackageHeader
    PackageHeader --> NameTable
    NameTable --> ImportTable
    ImportTable --> ExportTable
    
    ExportTable --> UObjectFactory
    NTLFile --> UObjectFactory
    
    UObjectFactory --> UClass
    UObjectFactory --> UFunction
    UObjectFactory --> UProperty
    UObjectFactory --> UStruct
    
    UClass --> PackageTree
    UClass --> ContentTree
    UFunction --> ContentTree
    UProperty --> ContentTree
    UStruct --> ContentTree
    
    ExportTable --> TablesView
    ImportTable --> TablesView
    UClass --> MetadataPanel
```

**Pipeline Stages:**

1. **Binary Deserialization**: `UStream` reads the file sequentially, extracting header, name table, import/export tables ([Provided by UELib]())
2. **Object Factory**: Based on object type in export table, `UObjectFactory` instantiates appropriate `UObject` subclasses ([Provided by UELib]())
3. **Linking**: Import references are resolved to exports or external packages if available ([Provided by UELib]())
4. **Deserialization**: Each object's binary data is deserialized into its properties ([Provided by UELib]())
5. **UI Population**: `UC_PackageExplorer` populates tree views and tables with the loaded objects ([See Package Explorer documentation]())

**Critical Configuration:**

- **InitFlags**: Control which stages execute (e.g., `Link`, `Deserialize`, `RegisterClasses`) ([Program.cs:76-90]())
- **Native Tables**: `.NTL` files map numeric function indices to human-readable names for decompilation ([UE Explorer/Native Tables/]())

**Sources:** [UE Explorer/Program.cs:23-66](), [UE Explorer/UI/Tabs/UC_Options.cs:73-122]()

---

## Native Tables System

Native tables are essential for correct decompilation of UnrealScript bytecode. They map bytecode function indices to function names.

```mermaid
graph LR
    subgraph NTLFiles["Native Table Files"]
        UTNTL[".NTL files<br/>(Binary format)"]
        UT["UT.NTL"]
        UT2004["UT2004.NTL"]
        UT3["UT3.NTL"]
        UDK2011["UDK-2011-08.NTL"]
        UDK2012["UDK-2012-05.NTL"]
        Custom["Custom game .NTL files"]
    end
    
    subgraph Selection["User Selection"]
        UCOptions["UC_Options<br/>(Settings tab)"]
        ComboBox["ComboBox_NativeTable<br/>(Dropdown)"]
    end
    
    subgraph Loading["Loading Process"]
        ProgramOptions["Program.Options.NTLPath"]
        NativesTablePackage["NativesTablePackage<br/>(UELib parser)"]
    end
    
    subgraph Usage["Decompilation Usage"]
        TokenReader["Bytecode token reader<br/>(UELib)"]
        NativeMapper["Map index to name"]
        Decompiler["Generate UnrealScript"]
    end
    
    UTNTL --> UCOptions
    UT --> UCOptions
    UT2004 --> UCOptions
    UT3 --> UCOptions
    UDK2011 --> UCOptions
    UDK2012 --> UCOptions
    Custom --> UCOptions
    
    UCOptions --> ComboBox
    ComboBox --> ProgramOptions
    ProgramOptions --> NativesTablePackage
    
    NativesTablePackage --> TokenReader
    TokenReader --> NativeMapper
    NativeMapper --> Decompiler
```

**Native Table Loading:**

The `UC_Options` tab scans the `Native Tables/` directory and populates a dropdown with available `.NTL` files ([UC_Options.cs:67-71]()). When the user selects one and saves, it's stored in `Program.Options.NTLPath` ([UC_Options.cs:75]()).

**File Format:**

Native table files use the `.NTL` extension and contain binary-encoded mappings of function indices to names. For example, `NativesTableList_SuddenAttack2.NTL` contains entries like:
- Index 0: `Sleep`
- Index 1: `FinishAnim`
- Index 2: `SetCollision`

([UE Explorer/Native Tables/NativesTableList_SuddenAttack2.NTL:1-9]())

**Included Games:**

| File | Game | Lines in Project File |
|------|------|----------------------|
| `NativesTableList_UT.NTL` | Unreal Tournament | [UEExplorer.csproj:201-203]() |
| `NativesTableList_UT2004.NTL` | Unreal Tournament 2004 | [UEExplorer.csproj:204-206]() |
| `NativesTableList_UT3.NTL` | Unreal Tournament 3 | [UEExplorer.csproj:207-209]() |
| `NativesTableList_UDK-2011-08.NTL` | UDK August 2011 | [UEExplorer.csproj:195-197]() |
| `NativesTableList_UDK-2012-05.NTL` | UDK May 2012 | [UEExplorer.csproj:198-200]() |

Additional NTL files are included for games like Brother Bear, Duke Nukem Forever 2011, and Sudden Attack 2 ([UEExplorer.csproj:168-182]()).

**Sources:** [UE Explorer/UI/Tabs/UC_Options.cs:67-71](), [UE Explorer/UEExplorer.csproj:168-209](), [UE Explorer/Native Tables/NativesTableList_SuddenAttack2.NTL:1-9]()

---

## File Type Associations

UE Explorer registers itself as the default handler for Unreal package files through both the Windows installer and programmatic registry manipulation.

```mermaid
graph TB
    subgraph Installer["Windows Installer (Setup.vdproj)"]
        MSI["ue-explorer-win-x86-x64.msi"]
        FileAssoc[".u and .upk<br/>file associations"]
        IconRef["unrealfile.ico"]
    end
    
    subgraph Registry["Registry Integration"]
        ClassesRoot["HKEY_CLASSES_ROOT"]
        ExtensionKeys[".u, .upk, etc.<br/>(Extension keys)"]
        ProgID["UEExplorer.AnyUnrealFile<br/>(ProgID)"]
        ShellCommand["shell\\open in UE Explorer\\command"]
    end
    
    subgraph ProgramAPI["Programmatic API"]
        ToggleRegister["Program.ToggleRegisterFileTypes()"]
        AreRegistered["Program.AreFileTypesRegistered()"]
        UnrealExtensions["UnrealExtensions.FormatUnrealExtensionsAsList()"]
    end
    
    MSI --> FileAssoc
    FileAssoc --> ExtensionKeys
    FileAssoc --> IconRef
    
    ExtensionKeys --> ProgID
    ProgID --> ShellCommand
    
    ToggleRegister --> ClassesRoot
    ToggleRegister --> ExtensionKeys
    AreRegistered --> ClassesRoot
    UnrealExtensions --> ToggleRegister
```

**Installer Configuration:**

The `Setup.vdproj` file defines file associations for `.u` and `.upk` extensions ([Setup/Setup.vdproj:248-260]()):

```xml
<FileAssociation Include=".u">
  <Description>Unreal File</Description>
  <Progid>UEExplorer</Progid>
  <DefaultIcon>unrealfile.ico</DefaultIcon>
</FileAssociation>
<FileAssociation Include=".upk">
  <Description>Unreal File</Description>
  <Progid>UEExplorer</Progid>
  <DefaultIcon>unrealfile.ico</DefaultIcon>
</FileAssociation>
```

**Programmatic Registration:**

The `Program` class provides methods to register/unregister file types at runtime:

- **`AreFileTypesRegistered()`**: Checks if the `UEExplorer.AnyUnrealFile` ProgID exists ([Program.cs:314-317]())
- **`ToggleRegisterFileTypes(bool undo)`**: Adds or removes registry entries for all Unreal file extensions ([Program.cs:319-395]())
- Creates shell command: `"C:\...\UEExplorer.exe" "%1"` ([Program.cs:449]())
- Sets the application icon for file types ([Program.cs:423-443]())

**Sources:** [Setup/Setup.vdproj:248-260](), [UE Explorer/Program.cs:310-454]()

---

## Assembly Metadata and Licensing

The project's assembly metadata defines version information, authorship, and licensing.

```mermaid
graph TB
    subgraph Project["UEExplorer.csproj"]
        Version["Version: 1.6.0"]
        Authors["Authors: EliotVU"]
        Copyright["Copyright: 2009-2025<br/>Eliot van Uytfanghe"]
        Description["Description:<br/>Browser and decompiler<br/>for Unreal Engine packages"]
        License["License: LICENSE.md<br/>(Proprietary)"]
    end
    
    subgraph Dependencies["Dependency Licenses"]
        UELib["Eliot.UELib<br/>MIT License"]
        Utilities["Eliot.Utilities<br/>MIT License"]
        AvalonEdit["AvalonEdit<br/>LGPL 3.0"]
        StormTab["Storm.TabControl<br/>LGPL 2.1"]
        AutoUpdater["AutoUpdater.NET<br/>MIT"]
        WebView2["WebView2<br/>Microsoft"]
    end
    
    subgraph Output["Generated Assemblies"]
        UEExplorerExe["UEExplorer.exe<br/>(Main executable)"]
        AssemblyInfo["Embedded metadata"]
        Manifest["app.manifest<br/>(DPI awareness, UAC)"]
    end
    
    Project --> Version
    Project --> Authors
    Project --> Copyright
    Project --> Description
    Project --> License
    
    Project --> UEExplorerExe
    UEExplorerExe --> AssemblyInfo
    UEExplorerExe --> Manifest
    
    UEExplorerExe -.->|References| UELib
    UEExplorerExe -.->|References| Utilities
    UEExplorerExe -.->|References| AvalonEdit
    UEExplorerExe -.->|References| StormTab
    UEExplorerExe -.->|References| AutoUpdater
    UEExplorerExe -.->|References| WebView2
```

**Assembly Properties:**

| Property | Value | Location |
|----------|-------|----------|
| **Title** | UE Explorer | [UEExplorer.csproj:53]() |
| **Version** | 1.6.0 | [UEExplorer.csproj:54]() |
| **Authors** | EliotVU | [UEExplorer.csproj:55]() |
| **Copyright** | © 2009-2025 Eliot van Uytfanghe | [UEExplorer.csproj:56]() |
| **Description** | Browser and decompiler for Unreal Engine packages (.upk, .u) | [UEExplorer.csproj:57]() |
| **Repository** | https://github.com/UE-Explorer/UE-Explorer | [UEExplorer.csproj:60]() |
| **Project URL** | https://eliotvu.com/portfolio/view/21/ue-explorer | [UEExplorer.csproj:61]() |

**Application Manifest:**

The `app.manifest` file configures:
- **DPI Awareness**: Per-monitor DPI awareness for modern Windows displays ([UEExplorer.csproj:49](), [UEExplorer.csproj:90]())
- **UAC**: Requests `asInvoker` execution level (no elevation required) ([UEExplorer.csproj:50](), [UEExplorer.csproj:93]())

**License Compliance:**

The main application is proprietary ([UEExplorer.csproj:65]()), but it depends on:
- **MIT-licensed** libraries: UELib, Utilities, AutoUpdater.NET ([Eliot.UELib.csproj](), [Eliot.Utilities.csproj]())
- **LGPL-licensed** UI components: AvalonEdit (LGPL 3.0), Storm.TabControl (LGPL 2.1) ([UEExplorer.csproj:105](), [UEExplorer.csproj:96]())
- **Microsoft-licensed** libraries: WebView2 ([UEExplorer.csproj:106]())

**Sources:** [UE Explorer/UEExplorer.csproj:53-66](), [UE Explorer/UEExplorer.csproj:89-94]()

---

## Build Configuration

UE Explorer supports multiple build configurations with different optimization and debugging settings.

```mermaid
graph TB
    subgraph Configurations["Build Configurations"]
        DebugAnyCPU["Debug | AnyCPU"]
        ReleaseAnyCPU["Release | AnyCPU"]
        Debugx86["Debug | x86"]
        Releasex86["Release | x86"]
    end
    
    subgraph DebugSettings["Debug Settings"]
        DefineDebug["DefineConstants:<br/>TRACE;DEBUG;DEBUG_WITH_LOCALHOST"]
        CheckOverflow["CheckForOverflowUnderflow: true"]
        DebugType["DebugType: full"]
    end
    
    subgraph ReleaseSettings["Release Settings"]
        NoDebug["DebugType: none"]
        Optimized["Optimized: true"]
        StillCheck["CheckForOverflowUnderflow: true"]
    end
    
    subgraph CommonSettings["Common Settings"]
        Framework["TargetFramework: net48"]
        Language["LangVersion: 12"]
        Nullable["Nullable: enable"]
        Platform["PlatformTarget: AnyCPU"]
    end
    
    DebugAnyCPU --> DebugSettings
    Debugx86 --> DebugSettings
    ReleaseAnyCPU --> ReleaseSettings
    Releasex86 --> ReleaseSettings
    
    DebugSettings --> CommonSettings
    ReleaseSettings --> CommonSettings
```

**Configuration Details:**

**Debug | AnyCPU** ([UEExplorer.csproj:79-83]()):
- Defines `DEBUG_WITH_LOCALHOST` for local testing endpoints ([UEExplorer.csproj:80]())
- Enables overflow checking ([UEExplorer.csproj:81]())
- Generates full debug symbols

**Release | AnyCPU** ([UEExplorer.csproj:84-88]()):
- No debug type generated (DebugType: none) ([UEExplorer.csproj:85]())
- Still enables overflow checking for safety ([UEExplorer.csproj:86]())
- Uses VSHostingProcess for performance profiling ([UEExplorer.csproj:87]())

**Debug/Release | x86** ([UEExplorer.csproj:67-78]()):
- Similar settings but targets x86 platform specifically
- Legacy configurations for 32-bit compatibility

**Conditional Compilation:**

The `DEBUG_WITH_LOCALHOST` symbol changes the website URLs used in the application:

```csharp
internal const string WEBSITE_URL =
#if DEBUG_WITH_LOCALHOST
    "https://localhost/Eliot/";
#else
    "https://eliotvu.com/";
#endif
```
([Program.cs:289-294]())

This allows testing against a local development server without changing production URLs.

**Sources:** [UE Explorer/UEExplorer.csproj:67-88](), [UE Explorer/Program.cs:289-307]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/Program.cs](UE Explorer/Program.cs)
- [UE Explorer/UI/Main/ProgramForm.Designer.cs](UE Explorer/UI/Main/ProgramForm.Designer.cs)
- [UE Explorer/UI/Main/ProgramForm.cs](UE Explorer/UI/Main/ProgramForm.cs)
- [UE Explorer/UI/Main/ProgramForm.nl.resx](UE Explorer/UI/Main/ProgramForm.nl.resx)
- [UE Explorer/UI/Main/ProgramForm.resx](UE Explorer/UI/Main/ProgramForm.resx)
- [UE Explorer/UI/Tabs/UC_Options.Designer.cs](UE Explorer/UI/Tabs/UC_Options.Designer.cs)
- [UE Explorer/UI/Tabs/UC_Options.cs](UE Explorer/UI/Tabs/UC_Options.cs)
- [UE Explorer/UI/Tabs/UC_Options.nl.resx](UE Explorer/UI/Tabs/UC_Options.nl.resx)
- [UE Explorer/UI/Tabs/UC_Options.resx](UE Explorer/UI/Tabs/UC_Options.resx)

</details>



## Purpose and Scope

This document describes the application lifecycle of UE Explorer, from program entry to shutdown. It covers the startup sequence, main window initialization, menu system, status bar management, and cleanup procedures. For information about tab management and the specific tab types (Package Explorer, Hex Viewer, etc.), see [Tab Management](#8). For configuration persistence details, see [Configuration System](#7).

---

## Application Entry Point

UE Explorer begins execution in `Program.Main()`, which sets up logging, processes command-line arguments, and initializes the Windows Forms application context.

```mermaid
flowchart TD
    Entry["Program.Main()"]
    StartLog["LogManager.StartLogStream()"]
    ProcessArgs["Process Command-Line Arguments"]
    CheckConsole{"Contains '-console'?"}
    CheckNewWindow{"Contains '-newwindow'?"}
    SingleInst["Create SingleInstanceApplication"]
    ProgramConsole["Launch ProgramConsole"]
    NewWindow["Launch New ProgramForm"]
    RunApp["app.Run()"]
    Exception["Exception Handler"]
    EndLog["LogManager.EndLogStream()"]
    
    Entry --> StartLog
    StartLog --> ProcessArgs
    ProcessArgs --> CheckConsole
    CheckConsole -->|Yes| ProgramConsole
    CheckConsole -->|No| CheckNewWindow
    CheckNewWindow -->|Yes| NewWindow
    CheckNewWindow -->|No| SingleInst
    SingleInst --> RunApp
    ProgramConsole --> EndLog
    NewWindow --> EndLog
    RunApp --> EndLog
    Entry -.->|try/catch| Exception
    Exception --> EndLog
```

**Sources:** [UE Explorer/Program.cs:26-66]()

### Single Instance Behavior

The `SingleInstanceApplication` class (derived from `Microsoft.VisualBasic.ApplicationServices.WindowsFormsApplicationBase`) enforces single-instance behavior. When a second instance is launched with file arguments, those files are passed to the existing instance rather than creating a new window.

| Class | Property | Purpose |
|-------|----------|---------|
| `SingleInstanceApplication` | `IsSingleInstance = true` | Ensures only one application instance runs |
| `OnCreateMainForm()` | Creates `ProgramForm` | Instantiates main window |
| `OnStartupNextInstance()` | Processes `CommandLine` args | Forwards files to existing instance |
| `OnUnhandledException()` | Shows `ExceptionDialog` | Global exception handler |

**Sources:** [UE Explorer/Program.cs:82-113]()

### Logging System

The `LogManager` static class redirects `Console.Out` to a timestamped log file in the application data directory. If the primary log file is locked, it creates numbered variants (Log1.txt, Log2.txt, etc.).

**Sources:** [UE Explorer/Program.cs:115-153]()

---

## Startup Sequence

The following diagram shows the complete initialization flow from application launch to a ready-to-use window:

```mermaid
sequenceDiagram
    participant Main as Program.Main
    participant SIA as SingleInstanceApplication
    participant PF as ProgramForm
    participant Config as Program.LoadConfig
    participant Tabs as TabsCollection
    participant UC as UC_Default
    
    Main->>Main: StartLogStream()
    Main->>SIA: new SingleInstanceApplication()
    Main->>SIA: Run()
    SIA->>PF: OnCreateMainForm()
    SIA->>PF: Show()
    
    Note over PF: Constructor
    PF->>PF: InitializeComponent()
    PF->>Settings: Restore WindowState/Size/Location
    
    Note over PF: ProgramForm_Load Event
    PF->>Config: InitializeConfig()
    Config->>Config: Deserialize UEExplorerConfig.xml
    Config->>UnrealConfig: Apply settings
    
    PF->>PF: InitializeUI()
    PF->>ProgressStatus: Status = progressStatusLabel
    PF->>ProgressStatus: Loading = loadingProgressBar
    PF->>PF: Set NTL dropdown text
    PF->>PF: Set platform dropdown text
    
    PF->>Tabs: new TabsCollection()
    PF->>UC: InsertTab(typeof(UC_Default))
    
    PF->>Environment: GetCommandLineArgs()
    loop For Each File Arg
        PF->>PF: BeginInvoke(LoadFromFile)
    end
    
    Note over PF: ProgramForm_Shown Event
    PF->>AutoUpdater: CheckForUpdates()
```

**Sources:** [UE Explorer/Program.cs:26-66](), [UE Explorer/UI/Main/ProgramForm.cs:25-55]()

### Initialization Steps

1. **Logging Initialization** - `LogManager.StartLogStream()` creates a log file and redirects console output
2. **Application Instance** - `SingleInstanceApplication` checks for existing instances
3. **Window Construction** - `ProgramForm` constructor restores window state from `Settings.Default`
4. **Configuration Loading** - `Program.LoadConfig()` deserializes `UEExplorerConfig.xml` and applies settings to `UnrealConfig`
5. **UI Initialization** - `InitializeUI()` binds status bar controls and sets dropdown values
6. **Tab System** - `TabsCollection` is created and homepage tab (`UC_Default`) is inserted
7. **File Processing** - Command-line file arguments are queued for loading via `BeginInvoke(LoadFromFile)`
8. **Update Check** - `AutoUpdater.Start()` checks for available updates

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:36-55]()

---

## Main Window (ProgramForm)

`ProgramForm` is the primary application window, containing the menu strip, tab container, and status bar. It coordinates all major subsystems and manages the lifetime of tab components.

```mermaid
graph TB
    ProgramForm["ProgramForm (Form)"]
    
    subgraph "Top Region"
        MainMenu["mainMenuStrip (MenuStrip)"]
        FileMenu["File Menu"]
        EditMenu["Edit Menu"]
        ToolsMenu["Tools Menu"]
        OptionsMenu["Options Menu"]
        HelpMenu["Help Menu"]
    end
    
    subgraph "Center Region"
        Container["containerPanel (Panel)"]
        TabStrip["TabComponentsStrip (TabStrip)"]
        TabItems["Tab Items (TabStripItem)"]
        TabContent["UserControl_Tab Components"]
    end
    
    subgraph "Bottom Region"
        StatusBar["mainStatusStrip (StatusStrip)"]
        ProgressLabel["progressStatusLabel"]
        ProgressBar["loadingProgressBar"]
        NTLDropdown["nativeTableDropDownButton"]
        PlatformDropdown["platformMenuItem"]
    end
    
    ProgramForm --> MainMenu
    ProgramForm --> Container
    ProgramForm --> StatusBar
    
    MainMenu --> FileMenu
    MainMenu --> EditMenu
    MainMenu --> ToolsMenu
    MainMenu --> OptionsMenu
    MainMenu --> HelpMenu
    
    Container --> TabStrip
    TabStrip --> TabItems
    TabItems --> TabContent
    
    StatusBar --> ProgressLabel
    StatusBar --> ProgressBar
    StatusBar --> NTLDropdown
    StatusBar --> PlatformDropdown
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.Designer.cs:38-198]()

### Key Properties and Fields

| Member | Type | Purpose |
|--------|------|---------|
| `Tabs` | `TabsCollection` | Manages all open tabs |
| `TabComponentsStrip` | `TabStrip` | Visual tab strip control |
| `mainMenuStrip` | `MenuStrip` | Application menu bar |
| `mainStatusStrip` | `StatusStrip` | Bottom status bar |
| `progressStatusLabel` | `ToolStripStatusLabel` | Status text display |
| `loadingProgressBar` | `ToolStripProgressBar` | Progress indicator |
| `nativeTableDropDownButton` | `ToolStripDropDownButton` | NTL file selector |
| `platformMenuItem` | `ToolStripDropDownButton` | Platform selector (PC/Console/Auto) |

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:20-23](), [UE Explorer/UI/Main/ProgramForm.Designer.cs:442-454]()

### Window State Persistence

The window size, location, and state (maximized/normal) are persisted across sessions using `Settings.Default`:

- **On Construction** - `WindowState`, `Size`, and `Location` are restored from settings
- **On Closing** - `OnClosing()` saves current bounds to settings, normalizing minimized state

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:25-32](), [UE Explorer/UI/Main/ProgramForm.cs:252-268]()

---

## Menu System

The menu system provides access to file operations, tools, configuration, and help resources. Extensions are loaded lazily when the Tools menu is first opened.

### Menu Structure

```mermaid
graph LR
    MenuBar["Menu Bar"]
    
    File["File"]
    Open["Open File (Ctrl+O)"]
    Save["Save File"]
    Recent["Recent Files"]
    Exit["Exit (Alt+F4)"]
    
    Edit["Edit"]
    Find["Find (Ctrl+F)"]
    
    Tools["Tools"]
    Extensions["Extensions"]
    CacheExtractor["Cache Extractor"]
    ColorGen["Color Generator"]
    Registry["Registry Features"]
    
    Options["Options"]
    
    Help["Help"]
    Issue["Report an Issue"]
    Updates["Check for Updates"]
    Website["Home"]
    Forum["Forums"]
    Donate["Donate"]
    Contact["Contact"]
    Social["Social (Facebook)"]
    About["About"]
    
    MenuBar --> File
    MenuBar --> Edit
    MenuBar --> Tools
    MenuBar --> Options
    MenuBar --> Help
    
    File --> Open
    File --> Save
    File --> Recent
    File --> Exit
    
    Edit --> Find
    
    Tools --> Extensions
    Tools --> CacheExtractor
    Tools --> ColorGen
    Tools --> Registry
    
    Help --> Issue
    Help --> Updates
    Help --> Website
    Help --> Forum
    Help --> Donate
    Help --> Contact
    Help --> Social
    Help --> About
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.Designer.cs:199-391]()

### File Menu Operations

| Menu Item | Shortcut | Handler | Action |
|-----------|----------|---------|--------|
| Open File | Ctrl+O | `OpenFileMenuItem_Click` | Shows OpenFileDialog, calls `LoadFromFile()` |
| Save File | - | `SaveFileToolMenu` | Calls `TabsSelectedComponent.TabSave()` |
| Recent Files | - | `mostRecentMenuItem_DropDownOpening` | Rebuilds list from `UserHistory.Default.RecentFiles` |
| Exit | Alt+F4 | `ExitMenuItem_Click` | Calls `Application.Exit()` |

The `LoadFromFile()` method determines file type by extension and creates appropriate tabs:
- `.uc` or `.uci` files → `UC_UClassFile` (script editor)
- All other files → `UC_PackageExplorer` (package browser)

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:176-205](), [UE Explorer/UI/Main/ProgramForm.cs:302-322]()

### Recent Files Management

Recent files are tracked in `UserHistory.Default.RecentFiles` (limited to 15 entries). When a file is loaded:
1. Remove existing entry if present
2. Add file path to end of list (most recent position)
3. Remove oldest entry if count exceeds 15
4. Save to `UserHistory.xml`

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:69-82]()

### Tools Menu and Extension Loading

Extensions are loaded lazily on first Tools menu opening via `InitializeExtensions()`:

```mermaid
flowchart TD
    MenuOpen["ToolsMenuItem_DropDownOpening"]
    CheckEnabled{"menuItem13.Enabled?"}
    AlreadyLoaded["Extensions Already Loaded"]
    InitExt["InitializeExtensions()"]
    ScanDir["Scan 'Extensions' Directory"]
    LoadDLL["Load Each .dll File"]
    FindInterface["Find IExtension Types"]
    CreateInstance["Activator.CreateInstance()"]
    Initialize["ext.Initialize(this)"]
    GetAttr["GetCustomAttribute<ExtensionTitleAttribute>()"]
    AddMenuItem["Add to menuItem13.DropDownItems"]
    BindEvent["item.Click += ext.OnActivate"]
    EnableMenu["menuItem13.Enabled = true"]
    
    MenuOpen --> CheckEnabled
    CheckEnabled -->|true| AlreadyLoaded
    CheckEnabled -->|false| InitExt
    InitExt --> ScanDir
    ScanDir --> LoadDLL
    LoadDLL --> FindInterface
    FindInterface --> CreateInstance
    CreateInstance --> Initialize
    Initialize --> GetAttr
    GetAttr --> AddMenuItem
    AddMenuItem --> BindEvent
    BindEvent --> EnableMenu
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:164-174](), [UE Explorer/UI/Main/ProgramForm.cs:86-141]()

Extension DLLs must:
- Implement `IExtension` interface
- Have `ExtensionTitleAttribute` on the implementation class
- Reside in the `Extensions` subdirectory

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:86-141]()

### Options Menu

Clicking Options opens or focuses the `UC_Options` tab using `TabsInsertTab()`, which ensures only one instance exists.

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:228-229]()

---

## Status Bar (ProgressStatus)

The `ProgressStatus` static class provides centralized access to status bar controls throughout the application. It exposes thread-safe methods for updating status text and progress indicators.

```mermaid
classDiagram
    class ProgressStatus {
        <<static>>
        +ToolStripProgressBar Loading
        +ToolStripStatusLabel Status
        -string _SavedStatus
        +SetStatus(status)
        +SaveStatus()
        +ResetStatus()
        +IncrementValue()
        +ResetValue()
        +GetProgress() int
        +SetMaxProgress(max)
        +Reset()
        +Dispose()
    }
    
    class ProgramForm {
        -ToolStripProgressBar loadingProgressBar
        -ToolStripStatusLabel progressStatusLabel
    }
    
    class PackageExplorer {
    }
    
    class HexViewer {
    }
    
    ProgramForm --> ProgressStatus : "InitializeUI()"
    PackageExplorer ..> ProgressStatus : "Uses"
    HexViewer ..> ProgressStatus : "Uses"
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:496-556]()

### Status Bar API

| Method | Purpose |
|--------|---------|
| `SetStatus(string)` | Updates status label text and refreshes display |
| `SaveStatus()` | Stores current status text in `_SavedStatus` |
| `ResetStatus()` | Restores status text from `_SavedStatus` |
| `IncrementValue()` | Increments progress bar by 1 |
| `SetMaxProgress(int)` | Sets progress bar maximum value |
| `ResetValue()` | Hides progress bar and resets to 0 |
| `Reset()` | Resets both status and progress |
| `Dispose()` | Cleans up references |

Typical usage pattern during package loading:
```
ProgressStatus.SaveStatus()
ProgressStatus.SetMaxProgress(objectCount)
for each object:
    ProgressStatus.SetStatus("Processing object...")
    ProgressStatus.IncrementValue()
ProgressStatus.Reset()
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:496-556]()

### Native Table and Platform Dropdowns

The status bar includes two configuration dropdowns:

**Native Table Dropdown** (`nativeTableDropDownButton`):
- Displays current NTL file name from `Program.Options.NTLPath`
- Rebuilt on opening from files in "Native Tables" directory
- Selection updates `Program.Options.NTLPath` and calls `Program.SaveConfig()`

**Platform Dropdown** (`platformMenuItem`):
- Options: Auto, PC, Console
- Updates `Program.Options.Platform` and calls `Program.SaveConfig()`

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:143-162](), [UE Explorer/UI/Main/ProgramForm.cs:235-240]()

---

## Drag-and-Drop Support

`ProgramForm` implements full drag-and-drop support for Unreal Engine files:

```mermaid
sequenceDiagram
    participant User
    participant OS as Operating System
    participant PF as ProgramForm
    participant Filter as Extension Filter
    participant Load as LoadFromFile
    
    User->>OS: Drag Files Over Window
    OS->>PF: DragEnter Event
    PF->>PF: Check DataFormats.FileDrop
    PF-->>OS: Set Effect = Link
    
    User->>OS: Continue Dragging
    OS->>PF: DragOver Event
    PF->>PF: Check DataFormats.FileDrop
    PF-->>OS: Set Effect = Link
    
    User->>OS: Drop Files
    OS->>PF: DragDrop Event
    PF->>Filter: Check Extension Valid
    Filter->>Filter: .u, .uc, .uci, .upk, etc.
    loop For Each Valid File
        Filter->>Load: BeginInvoke(LoadFromFile)
    end
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:361-391]()

The allowed extensions are obtained from `UnrealExtensions.FormatUnrealExtensionsAsFilter()` with script extensions (`.uc`, `.uci`) added explicitly.

---

## Configuration System Integration

`ProgramForm` interacts with configuration at two levels:

### Application-Level Settings

`Settings.Default` (auto-generated from App.config) stores:
- `WindowState` - Window maximized/normal state
- `WindowSize` - Window dimensions
- `WindowLocation` - Window position

These are persisted automatically via `Settings.Default.Save()` on window close.

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:252-268]()

### XML Configuration

`Program.LoadConfig()` deserializes `UEExplorerConfig.xml` into `Program.Options` (type `XMLSettings`), which includes:
- Native table path (`NTLPath`)
- Platform setting (`Platform`)
- Decompiler output settings
- Variable type definitions
- Init flags for package loading

These settings are applied to `UnrealConfig` static properties for use throughout the application.

**Sources:** [UE Explorer/Program.cs:165-223]()

---

## Shutdown Sequence

Application shutdown follows this sequence:

```mermaid
flowchart TD
    UserExit["User Triggers Exit"]
    FormClosing["FormClosing Event (OnClosing)"]
    CheckState{"WindowState?"}
    SaveRestoreBounds["Save RestoreBounds"]
    SaveCurrentBounds["Save Current Location/Size"]
    NormalizeState["Normalize Minimized to Normal"]
    SaveSettings["Settings.Default.Save()"]
    FormClosed["FormClosed Event (OnClosed)"]
    EndLog["LogManager.EndLogStream()"]
    DisposeTabs["Tabs.Dispose()"]
    DisposeProgress["ProgressStatus.Dispose()"]
    DisposeComponents["components.Dispose()"]
    Exit["Application Exits"]
    
    UserExit --> FormClosing
    FormClosing --> CheckState
    CheckState -->|"Not Normal"| SaveRestoreBounds
    CheckState -->|"Normal"| SaveCurrentBounds
    SaveRestoreBounds --> NormalizeState
    SaveCurrentBounds --> NormalizeState
    NormalizeState --> SaveSettings
    SaveSettings --> FormClosed
    FormClosed --> EndLog
    FormClosing --> DisposeTabs
    DisposeTabs --> DisposeProgress
    DisposeProgress --> DisposeComponents
    DisposeComponents --> Exit
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:250-289]()

### Cleanup Details

1. **Window State** - `OnClosing()` saves window bounds and state, converting minimized to normal
2. **Logging** - `OnClosed()` calls `LogManager.EndLogStream()` to flush and close log file
3. **Resources** - `Dispose()` cleans up `ProgressStatus`, `components`, and `Tabs` collection

If tabs hold unsaved changes, the disposal may trigger save prompts (implementation in specific tab types).

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:250-289]()

---

## Context Menu and Tab Interaction

The tab strip has a context menu (`tabsContextMenuStrip`) with tab-specific actions:

| Menu Item | Shortcut | Handler | Condition |
|-----------|----------|---------|-----------|
| Open in File Explorer | Ctrl+K | `openInFileExplorerToolStripMenuItem_Click` | Only enabled for `UC_PackageExplorer` tabs |

The menu opening event (`tabsContextMenuStrip_Opening`) checks the selected tab type and enables/disables items accordingly.

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:464-493]()

### Tab Tooltips

Temporary solution for displaying full tab names on hover:
- `TabStripItemMouseEnter` - Shows tooltip with tab's `Name` property
- `TabStripItemMouseLeave` - Hides tooltip

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:444-461]()

---

## Summary

The application lifecycle centers around `ProgramForm` as the primary coordinator. Key lifecycle phases:

1. **Startup** - `Program.Main` → `SingleInstanceApplication` → `ProgramForm.Load`
2. **Initialization** - Config load → UI setup → Tab system → Homepage display
3. **Runtime** - Event-driven menu/toolbar/drag-drop interactions
4. **Shutdown** - State persistence → Resource cleanup → Log closure

The architecture separates concerns cleanly:
- `Program` class handles entry point, configuration, and registry
- `ProgramForm` manages UI lifecycle and coordinates subsystems
- `ProgressStatus` provides thread-safe status bar access
- `TabsCollection` manages tab instances and lifecycle (see [Tab Management](#8))

**Sources:** [UE Explorer/Program.cs:1-456](), [UE Explorer/UI/Main/ProgramForm.cs:1-557]()

---

# Page: Package Explorer

# Package Explorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.resx)

</details>



## Purpose and Scope

The Package Explorer is the primary user interface component for browsing and analyzing Unreal Engine package files (`.upk`, `.u`). It provides comprehensive visualization of package structure, including class hierarchies, content objects, dependencies, and internal data tables. The explorer enables decompilation of UnrealScript classes, navigation through object relationships, and export of package contents.

For information about the binary data inspection features, see [Hex Viewer System](#5). For script file editing, see [Script Editor](#6). For details on the underlying package parsing engine, see [Architecture and Design](#2).

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1-100]()

---

## Component Architecture

The Package Explorer is implemented as `UC_PackageExplorer`, a WinForms UserControl that manages multiple sub-components for different views of package data. It integrates with the UELib parsing engine and coordinates between data sources and presentation layers.

```mermaid
graph TB
    subgraph "UC_PackageExplorer Component"
        Main["UC_PackageExplorer<br/>UserControl_Tab"]
        UnrealPkg["_UnrealPackage<br/>UnrealPackage"]
        ClassesList["_ClassesList<br/>List&lt;UClass&gt;"]
        State["_State<br/>XMLSettings.State"]
    end
    
    subgraph "UI Panels - Left Side"
        TabControl["TabControl_General<br/>TabControl"]
        PackageTab["TabPage_Package<br/>Metadata Display"]
        ClassesTab["TabPage_Classes<br/>Class Hierarchy"]
        ContentTab["TabPage_Content<br/>Content Objects"]
        DepsTab["TabPage_Deps<br/>Dependencies"]
        TablesTab["TabPage_Tables<br/>Raw Tables"]
        ChunksTab["TabPage_Chunks<br/>Compression Info"]
    end
    
    subgraph "UI Panels - Right Side"
        ContentPanel["Panel_Content"]
        Toolbar["ToolStrip_Content<br/>Navigation Controls"]
        TextPanel["TextEditorPanel<br/>WPF AvalonEdit"]
        WPFHost["ElementHost<br/>WPF Integration"]
    end
    
    subgraph "Data Trees"
        TreeClasses["TreeView_Classes<br/>Class Nodes"]
        TreeContent["TreeView_Content<br/>Object Nodes"]
        TreeDeps["TreeView_Deps<br/>Import Packages"]
        TreeImports["TreeView_Imports<br/>Import Table"]
        TreeExports["TreeView_Exports<br/>Export Table"]
    end
    
    subgraph "Data Grids"
        GridFlags["DataGridView_Flags<br/>Package Flags"]
        GridNames["DataGridView_NameTable<br/>Name Table"]
        GridGens["DataGridView_GenerationsTable<br/>Generations"]
        GridChunks["DataGridView_Chunks<br/>Compressed Chunks"]
    end
    
    Main --> UnrealPkg
    Main --> ClassesList
    Main --> State
    Main --> TabControl
    Main --> ContentPanel
    
    TabControl --> PackageTab
    TabControl --> ClassesTab
    TabControl --> ContentTab
    TabControl --> DepsTab
    TabControl --> TablesTab
    TabControl --> ChunksTab
    
    PackageTab --> GridFlags
    ClassesTab --> TreeClasses
    ContentTab --> TreeContent
    DepsTab --> TreeDeps
    TablesTab --> GridNames
    TablesTab --> TreeImports
    TablesTab --> TreeExports
    TablesTab --> GridGens
    ChunksTab --> GridChunks
    
    ContentPanel --> Toolbar
    ContentPanel --> WPFHost
    WPFHost --> TextPanel
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:29-92](), [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:28-153]()

---

## Core Data Structures

The Package Explorer maintains several key data structures that bridge the UELib package model with the user interface:

| Field | Type | Purpose |
|-------|------|---------|
| `_UnrealPackage` | `UnrealPackage` | Primary package object from UELib |
| `_ClassesList` | `List<UClass>` | Cached list of class objects for the Classes tab |
| `_State` | `XMLSettings.State` | Persisted UI state (search text, filters) |
| `FileName` | `string` | Full path to the loaded package file |
| `_CancellationTokenSource` | `CancellationTokenSource` | Manages async operation cancellation |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:31-42](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:440](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:152]()

---

## Package Loading Pipeline

```mermaid
flowchart TD
    Start["InitializeFromFile(filePath)"] --> SaveStatus["ProgressStatus.SaveStatus()"]
    SaveStatus --> LoadPkg["LoadPackage()"]
    
    LoadPkg --> SuspendLayout["SuspendLayout()"]
    SuspendLayout --> CheckOverrides["Apply Version/Licensee Overrides"]
    CheckOverrides --> ReadSig["Read File Signature<br/>(4 bytes)"]
    
    ReadSig --> ValidateSig{"Validate Signature<br/>0x9E2A83C1?"}
    ValidateSig -->|Invalid| ShowWarning["MessageBox: Unknown Signature"]
    ShowWarning -->|User Cancels| CloseTab["Close Tab"]
    ShowWarning -->|User Continues| SuppressSig["UnrealConfig.SuppressSignature = true"]
    ValidateSig -->|Valid| SuppressSig
    
    SuppressSig --> LoadUnreal["UnrealLoader.LoadPackage(FileName)"]
    LoadUnreal --> CheckCompressed{"Compressed Chunks?"}
    
    CheckCompressed -->|Yes| RemoveTabs["Remove Classes/Content/Deps/Tables"]
    RemoveTabs --> InitMeta1["InitializeMetaInfo()"]
    InitMeta1 --> InitUI1["InitializeUI()"]
    InitUI1 --> ShowCompMsg["Show Decompression Message"]
    ShowCompMsg --> EndCompressed["Return (Limited Mode)"]
    
    CheckCompressed -->|No| RemoveChunks["Remove Chunks Tab"]
    RemoveChunks --> LoadNTL["Load Native Table List<br/>(NTLPath + .NTL)"]
    LoadNTL --> InitMeta2["InitializeMetaInfo()"]
    InitMeta2 --> InitPkg["InitializePackage()"]
    
    InitPkg --> SetupEvents["Setup Package Events<br/>NotifyPackageEvent<br/>NotifyObjectAdded"]
    SetupEvents --> CalcProgress["Calculate Progress Max<br/>(Construct + Deserialize + Link)"]
    CalcProgress --> SetPlatform["Set CookerPlatform<br/>from platformMenuItem"]
    SetPlatform --> CallInit["_UnrealPackage.InitializePackage<br/>(Program.Options.InitFlags)"]
    CallInit --> ReadMeta["ReadMetaInfo()"]
    ReadMeta --> CleanupEvents["Remove Event Handlers"]
    CleanupEvents --> InitUI2["InitializeUI()"]
    InitUI2 --> ShowMeta{"ONLOAD_MESSAGE?"}
    ShowMeta -->|Yes| ShowMsg["MessageBox: Metadata Message"]
    ShowMeta -->|No| Complete["ResumeLayout()"]
    ShowMsg --> Complete
    
    Complete --> ResetStatus["ProgressStatus.ResetStatus()"]
```

**Key Signature Validation Logic:**

The loader checks for known package signatures to identify valid Unreal packages. Supported signatures include:
- `0x9E2A83C1` - Standard Unreal Package
- `0x9E2A83C2` - Killing Floor variant
- `0xEA31928C` - Hawken variant
- `0xA1B2C93F` - ArcticCombat variant

If an unknown signature is detected, the user is prompted to continue or abort.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:154-170](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:172-268](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:324-379]()

---

## Metadata Initialization

The `InitializeMetaInfo()` method populates the Package tab with summary information extracted from the package header:

```mermaid
graph LR
    subgraph "Package Summary Data"
        Version["Version"]
        Licensee["LicenseeVersion"]
        Flags["PackageFlags"]
        GUID["Guid"]
        Engine["EngineVersion"]
        Cooker["CookerVersion"]
        Folder["FolderName"]
        Build["Build.Name"]
    end
    
    subgraph "UI Labels (TabPage_Package)"
        VersionValue["VersionValue.Text"]
        LicenseeValue["LicenseeValue.Text"]
        FlagsValue["FlagsValue.Text"]
        LabelGUID["Label_GUID.Text"]
        EngineValue["EngineValue.Text"]
        CookerValue["CookerValue.Text"]
        FolderValue["FolderValue.Text"]
        BuildValue["BuildValue.Text"]
    end
    
    subgraph "Package Flags Grid"
        FlagsGrid["DataGridView_Flags"]
        FlagRows["Flag Name | Condition"]
    end
    
    Version --> VersionValue
    Licensee --> LicenseeValue
    Flags --> FlagsValue
    Flags --> FlagsGrid
    GUID --> LabelGUID
    Engine --> EngineValue
    Cooker --> CookerValue
    Folder --> FolderValue
    Build --> BuildValue
    
    FlagsGrid --> FlagRows
```

**Flag Enumeration Process:**

The package flags are enumerated using `EnumerateFlags()` extension method and displayed in a DataGridView with two columns: Flag name and "True" condition. The `Protected` flag is filtered out from display.

**Embedded Metadata Support:**

The system reads developer-embedded metadata from special `UConst` objects prefixed with `META_DECOMPILER_`:
- `META_DECOMPILER_VAR_AUTHOR` → Displays author information
- `META_DECOMPILER_VAR_COPYRIGHT` → Displays copyright notice
- `META_DECOMPILER_EVENT_ONLOAD_MESSAGE` → Shows popup message when package loads

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:270-322](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:383-421]()

---

## Tab-Based Navigation System

The Package Explorer uses lazy loading for tab content to optimize initial load times. Content is only populated when a tab is first selected:

```mermaid
stateDiagram-v2
    [*] --> TabControl_Loaded
    TabControl_Loaded --> TabPage_Package : Default Selection
    
    state "Tab Selection Event" as TabSelecting {
        [*] --> CheckTabType
        CheckTabType --> TabPage_Classes : Classes Tab
        CheckTabType --> TabPage_Content : Content Tab
        CheckTabType --> TabPage_Deps : Dependencies Tab
        CheckTabType --> TabPage_Tables : Tables Tab
        
        TabPage_Classes --> CheckClassesEmpty{"TreeView_Classes<br/>Nodes.Count == 0?"}
        CheckClassesEmpty --> CreateClassesList : Yes
        CheckClassesEmpty --> [*] : No (Already Loaded)
        
        TabPage_Content --> CheckContentEmpty{"TreeView_Content<br/>Nodes.Count == 0?"}
        CheckContentEmpty --> CreateContentList : Yes
        CheckContentEmpty --> [*] : No (Already Loaded)
        
        TabPage_Deps --> CheckDepsEmpty{"TreeView_Deps<br/>Nodes.Count == 0?"}
        CheckDepsEmpty --> CreateDependenciesList : Yes
        CheckDepsEmpty --> [*] : No (Already Loaded)
        
        TabPage_Tables --> CheckNamesEmpty{"DataGridView_NameTable<br/>Rows.Count == 0?"}
        CheckNamesEmpty --> AddNameNodeAsync : Yes
        CheckNamesEmpty --> [*] : No (Already Loaded)
    }
```

**Tab Validation Logic:**

Before tabs are displayed, `ValidateTabs()` removes tabs that don't have applicable data:
- Removes `TabPage_Classes` if no classes exist in `_ClassesList`
- Removes `TabPage_Deps` if `Imports` table is empty
- Removes `TabPage_Content` if no root-level exports exist
- Removes `TabPage_Generations` if no generation data exists
- Removes `TabPage_Chunks` if no compressed chunks exist

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:679-715](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:537-571]()

---

## Classes Tab: Hierarchical Class View

The Classes tab displays all `UClass` objects in the package, organized in a sortable tree structure with lazy-loading child nodes.

```mermaid
graph TB
    subgraph "Classes Tab Population"
        NotifyObjectAdded["NotifyObjectAdded Event<br/>(During Package Init)"]
        CheckClassIndex{"ExportTable.ClassIndex == 0<br/>AND Name != 'none'?"}
        AddToList["_ClassesList.Add((UClass)obj)"]
        
        NotifyObjectAdded --> CheckClassIndex
        CheckClassIndex -->|Yes| AddToList
    end
    
    subgraph "UI Construction (Async)"
        TabSelected["User Selects Classes Tab"]
        DisableFilter["classesFilterTextBox.Enabled = false"]
        SortList["_ClassesList.Sort() by Name"]
        BuildNodes["Task: Build ObjectNode Tree<br/>Parallel Iteration"]
        AddDummy["Add 'DUMMYNODE' for Expandable"]
        ApplyColors["Set ForeColor:<br/>Red if Errorlized<br/>Gray if Hidden+Deprecated"]
        PopulateTree["TreeView_Classes.Nodes.AddRange()"]
        EnableFilter["classesFilterTextBox.Enabled = true"]
        
        TabSelected --> DisableFilter
        DisableFilter --> SortList
        SortList --> BuildNodes
        BuildNodes --> AddDummy
        AddDummy --> ApplyColors
        ApplyColors --> PopulateTree
        PopulateTree --> EnableFilter
    end
    
    subgraph "Node Expansion"
        UserExpands["User Expands Node"]
        CheckInitialized{"!HasInitializedNodes?"}
        RemoveDummy["Remove 'DUMMYNODE'"]
        InitNodes["UObject.InitializeNodes(node)"]
        
        UserExpands --> CheckInitialized
        CheckInitialized -->|Yes| RemoveDummy
        RemoveDummy --> InitNodes
    end
```

**Node Visual Indicators:**

- **Red text**: Object failed deserialization (`ObjectState.Errorlized`)
- **Gray text**: Class is both `Hidden` and `Deprecated`
- **Icon**: Determined by `UObject.GetImageName()` (e.g., "UClass", "UClass-Abstract", "UClass-Within")

**Filtering Mechanism:**

The `classesFilterTextBox` supports real-time filtering. When text changes, it triggers node visibility updates based on name matching. The `checkBoxDeepFiltering` option enables recursive filtering through child nodes.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:613-619](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:621-677](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1047-1067]()

---

## Content Tab: Object Hierarchy View

The Content tab displays all root-level exported objects with their nested children, representing the package's content structure.

```mermaid
graph TB
    subgraph "Content List Population"
        FilterExports["Filter Exports:<br/>OuterIndex.IsNull<br/>AND ClassIndex NOT Null"]
        BuildHash["Build HashSet of<br/>Outer Indices"]
        ParallelBuild["Parallel.For:<br/>Create ObjectNode[]"]
        CheckExpandable{"Export has children?<br/>(index in HashSet)"}
        AddDummyContent["Add 'DUMMYNODE'"]
        SetTreeRoot["TreeView_Content.Nodes<br/>.AddRange(root)"]
        
        FilterExports --> BuildHash
        BuildHash --> ParallelBuild
        ParallelBuild --> CheckExpandable
        CheckExpandable -->|Yes| AddDummyContent
        CheckExpandable -->|No| SetTreeRoot
        AddDummyContent --> SetTreeRoot
    end
    
    subgraph "Lazy Child Loading"
        BeforeExpand["TreeView_Content.BeforeExpand"]
        CheckDummyContent{"Node contains<br/>'DUMMYNODE'?"}
        RemoveDummyContent["Remove 'DUMMYNODE'"]
        CreateContentNodesFor["CreateContentNodesFor()<br/>Recursive Build"]
        FindChildren["Find all Exports where<br/>OuterIndex == parent.Index"]
        
        BeforeExpand --> CheckDummyContent
        CheckDummyContent -->|Yes| RemoveDummyContent
        RemoveDummyContent --> CreateContentNodesFor
        CreateContentNodesFor --> FindChildren
        CheckDummyContent -->|No| BeforeExpand
    end
```

**Node Coloring Logic:**

The `InitializeObjectNode()` method applies semantic colors to nodes:
- **CadetBlue**: Object constructed from an archetype
- **DarkOrange**: Object's class type is not supported by the package
- **Red**: Deserialization error occurred

**Special Icon Handling:**

- Forced exports in cooked packages display "Package" icon
- Import objects that are packages display "Package" icon

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:886-932](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:839-859](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:862-884](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:764-805]()

---

## Dependencies Tab: Import Package Tree

The Dependencies tab visualizes the package's external dependencies by organizing import table entries in a hierarchical structure by package name.

```mermaid
graph TB
    subgraph "Dependencies Tree Construction"
        FilterPackages["Filter Imports:<br/>OuterIndex.IsNull<br/>AND ClassName == 'Package'"]
        CreateRootNodes["Create TreeNode for<br/>Each Package Import"]
        GetDependencyOn["GetDependencyOn()<br/>Recursive Method"]
        FindChildImports["Find all Imports where<br/>OuterIndex == parent"]
        RecurseChildren["Recursively call<br/>GetDependencyOn()"]
        SetToolTip["Set ToolTipText = ClassName"]
        InitObjectNode["InitializeObjectNode()<br/>Set Icon & Color"]
        
        FilterPackages --> CreateRootNodes
        CreateRootNodes --> GetDependencyOn
        GetDependencyOn --> FindChildImports
        FindChildImports --> RecurseChildren
        RecurseChildren --> SetToolTip
        SetToolTip --> InitObjectNode
    end
    
    subgraph "Visual Properties"
        IconMapping["Icon from Object.GetImageName()"]
        ColorMapping["Color from Object State"]
        ToolTipInfo["ToolTip = Import.ClassName"]
    end
    
    InitObjectNode --> IconMapping
    InitObjectNode --> ColorMapping
    InitObjectNode --> ToolTipInfo
```

**Async Population:**

Like other tabs, the dependencies list is constructed asynchronously using `Task.Factory.StartNew()` with `TaskCreationOptions.LongRunning` to avoid blocking the UI thread during deep hierarchy traversal.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:717-748](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:750-762]()

---

## Tables Tab: Raw Data Inspection

The Tables tab provides direct access to the package's internal data structures through four sub-tabs:

```mermaid
graph TB
    subgraph "Tables Tab Structure"
        TabControl_Tables["TabControl_Tables"]
        
        TabPage_Names["TabPage_Names<br/>DataGridView_NameTable"]
        TabPage_Exports["TabPage_Exports<br/>TreeView_Exports"]
        TabPage_Imports["TabPage_Imports<br/>TreeView_Imports"]
        TabPage_Generations["TabPage_Generations<br/>DataGridView_GenerationsTable"]
        
        TabControl_Tables --> TabPage_Names
        TabControl_Tables --> TabPage_Exports
        TabControl_Tables --> TabPage_Imports
        TabControl_Tables --> TabPage_Generations
    end
    
    subgraph "Name Table Display"
        NameTableData["_UnrealPackage.Names<br/>List&lt;UNameTableItem&gt;"]
        NameGridRow["Name | Flags (Hex)"]
        
        NameTableData --> NameGridRow
    end
    
    subgraph "Export Table Display"
        ExportTableData["_UnrealPackage.Exports<br/>List&lt;UExportTableItem&gt;"]
        ExportTree["Hierarchical TreeView<br/>by OuterIndex"]
        
        ExportTableData --> ExportTree
    end
    
    subgraph "Import Table Display"
        ImportTableData["_UnrealPackage.Imports<br/>List&lt;UImportTableItem&gt;"]
        ImportTree["Hierarchical TreeView<br/>by OuterIndex"]
        
        ImportTableData --> ImportTree
    end
    
    subgraph "Generations Table"
        GenData["_UnrealPackage.Summary<br/>.Generations"]
        GenGrid["NameCount | ExportCount | NetObjectCount"]
        
        GenData --> GenGrid
    end
```

**Name Table Format:**

Each row displays a `UNameTableItem` with:
- **Name**: The string value (Column1)
- **Flags**: Hexadecimal representation of name flags (Column2)

The name table is populated on-demand via `AddNameNodeAsync()` which uses `Invoke()` for cross-thread updates.

**Export/Import Trees:**

These views use `UTableNode` objects (or similar node types) to represent table entries in a hierarchical TreeView, allowing users to explore object relationships through `OuterIndex` references.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:575-593](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:819-837]()

---

## Decompilation and Display System

When a user selects a node that implements `IUnrealDecompilable`, the Package Explorer decompiles the object and displays the result in the TextEditorPanel.

```mermaid
flowchart TD
    NodeSelect["TreeView Node Selected<br/>(Classes or Exports)"]
    OutputNode["OutputNodeObject(treeNode)"]
    
    OutputNode --> CheckDecompilable{"Is IUnrealDecompilable?"}
    CheckDecompilable -->|No| Return["Return"]
    CheckDecompilable -->|Yes| Decompile["unrealDecompilable.Decompile()"]
    
    Decompile --> SetText["SetContentText(obj, text)"]
    SetText --> CheckObject{"Is IDecompilableObject?"}
    
    CheckObject -->|Yes| GetObject["Get UObject from node"]
    GetObject --> BuildTitle["newTitle = obj.GetOuterGroup()"]
    BuildTitle --> SetTitle["SetContentTitle(newTitle)"]
    SetTitle --> CheckError{"obj.DeserializationState<br/>has Errorlized?"}
    CheckError -->|Yes| InitError["InitializeNodeError()<br/>Set Red Color, Tooltip"]
    CheckError -->|No| Complete
    
    CheckObject -->|No| SimpleTitle["newTitle = node.Text<br/>(or parent.Text + '.' + node.Text)"]
    SimpleTitle --> Complete["Display Complete"]
    
    InitError --> Complete
```

**Decompilation Text Output:**

The `SetContentText()` method updates the `TextEditorPanel.TextEditor.Text` property with the decompiled UnrealScript code. The AvalonEdit control applies syntax highlighting based on `UnrealScript.xshd` definition loaded during initialization.

**Error Display:**

When decompilation errors occur:
- Node foreground color set to `Color.Red`
- Tooltip displays exception message with:
  - Exception message text
  - Position where error occurred: `ExceptionPosition / SerialSize`
  - Full stack trace

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:971-1020](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1022-1025](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1027-1040]()

---

## Context Menu System

The Package Explorer provides dynamic context menus for nodes, with options that vary based on the object type and its properties.

```mermaid
graph TB
    subgraph "Context Menu Trigger"
        RightClick["TreeNode Right-Click"]
        ShowNodeMenu["ShowNodeContextMenuStrip()"]
        SelectNode["Set TreeView.SelectedNode"]
        BuildItems["BuildItemNodes()"]
        
        RightClick --> ShowNodeMenu
        ShowNodeMenu --> SelectNode
        SelectNode --> BuildItems
    end
    
    subgraph "Menu Item Construction"
        CheckType["Check node/object type"]
        
        AddDecompile["OBJECT: View Object<br/>(IUnrealDecompilable)"]
        AddOuter["VIEW_OUTER: View Outer<br/>(obj.Outer != null)"]
        AddSuper["VIEW_SUPER: View Parent<br/>(UStruct.Super != null)"]
        AddWithin["VIEW_WITHIN: View Within<br/>(UClass.IsClassWithin())"]
        AddReplication["REPLICATION: View Replication<br/>(UClass with ByteCodeManager)"]
        AddTokens["TOKENS: View Tokens<br/>(ByteCodeManager != null)"]
        AddDisasm["TOKENS_DISASSEMBLE: Disassembled<br/>(ByteCodeManager != null)"]
        AddScript["SCRIPT: View Script<br/>(ScriptText != null)"]
        AddProcessed["PROCESSEDSCRIPT: Processed Script<br/>(ProcessedText != null)"]
        AddCpp["CPPSCRIPT: View CPP Text<br/>(CppText != null)"]
        AddDefProps["DEFAULTPROPERTIES: View Defaults<br/>(Properties.Any())"]
        AddViewable["OPEN_UEMODELVIEWER: Open in UModel<br/>(IUnrealViewable)"]
        AddMetadata["USED_TAGS: View Used Tags<br/>(UMetaData)"]
        AddBuffer["VIEW_BUFFER: View Buffer<br/>(IBuffered)"]
        
        CheckType --> AddDecompile
        CheckType --> AddOuter
        CheckType --> AddSuper
        CheckType --> AddWithin
        CheckType --> AddReplication
        CheckType --> AddTokens
        CheckType --> AddDisasm
        CheckType --> AddScript
        CheckType --> AddProcessed
        CheckType --> AddCpp
        CheckType --> AddDefProps
        CheckType --> AddViewable
        CheckType --> AddMetadata
        CheckType --> AddBuffer
    end
```

**Menu Item Action Handling:**

Each menu item is assigned a string `Name` (e.g., "OBJECT", "VIEW_OUTER") that identifies the action. When clicked, the `PerformNodeAction()` method uses a large switch statement to route the action:

- **OBJECT**: Calls `OutputNodeObject()` to decompile
- **VIEW_BUFFER**: Opens `HexViewerForm` with object's buffer
- **VIEW_OUTER**: Navigates to outer object
- **VIEW_SUPER**: Navigates to parent struct/class
- **TOKENS**: Displays bytecode tokens
- **DEFAULTPROPERTIES**: Shows default property values
- And many more specialized actions...

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1102-1122](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1124-1241](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1243-1460]()

---

## Search and Navigation Features

The Package Explorer provides multiple search mechanisms for locating objects and navigating through the package structure.

### Search by Object Group

```mermaid
flowchart LR
    Input["SearchObjectTextBox"]
    Trigger["SearchByObjectGroupButton<br/>Click or Enter Key"]
    DoSearch["DoSearchObjectByGroup(text)"]
    
    ShowDialog["Show SearchObjectGroupDialog<br/>(Modal)"]
    UserSelect["User Selects Object"]
    Navigate["Navigate to Object"]
    
    Input --> Trigger
    Trigger --> DoSearch
    DoSearch --> ShowDialog
    ShowDialog --> UserSelect
    UserSelect --> Navigate
```

**Object Group Dialog:**

The `SearchObjectGroupDialog` presents a list of objects matching the search criteria, organized by type (exports, imports, names, etc.). Users can select an item to navigate directly to it.

### Find in Document

The "Find in Document" feature searches within the currently displayed decompiled text:

```mermaid
graph LR
    SearchBox["SearchBox.Text"]
    FindButton["FindButton.Click"]
    ExecuteFind["ExecuteSearch()"]
    TextEditor["TextEditorPanel.TextEditor"]
    FindNext["Find Next Occurrence"]
    Highlight["Highlight Match"]
    
    SearchBox --> FindButton
    FindButton --> ExecuteFind
    ExecuteFind --> TextEditor
    TextEditor --> FindNext
    FindNext --> Highlight
```

Keyboard shortcut: `F3` (findNextToolStripMenuItem)

### Find in Classes

The "Find in Classes" feature searches across all class names in the Classes tab:

```mermaid
graph LR
    ClassesFilter["classesFilterTextBox"]
    FilterLogic["Filter TreeView_Classes Nodes"]
    HideNonMatch["Hide Non-Matching Nodes"]
    DeepFilter{"checkBoxDeepFiltering?"}
    RecursiveHide["Recursively Filter Children"]
    
    ClassesFilter --> FilterLogic
    FilterLogic --> HideNonMatch
    HideNonMatch --> DeepFilter
    DeepFilter -->|Yes| RecursiveHide
```

The class filter supports real-time filtering as the user types.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1462-1475](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1477-1499](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1620-1686]()

---

## Navigation History System

The Package Explorer maintains a navigation history allowing users to move backward and forward through viewed objects.

```mermaid
stateDiagram-v2
    [*] --> HistoryStack
    
    state HistoryStack {
        [*] --> Current
        Current --> ViewObject : User Selects New Object
        ViewObject --> PushHistory : AddToHistory(obj)
        PushHistory --> Current : Set new Current
        
        Current --> PrevButton : User Clicks Previous
        PrevButton --> PopHistory : Remove from Stack
        PopHistory --> RestoreView : Navigate to Previous
        RestoreView --> Current
        
        Current --> NextButton : User Clicks Next
        NextButton --> ForwardStack : Move Forward
        ForwardStack --> Current
    }
```

**History Implementation:**

The history is managed through:
- `PrevButton` (ToolStripDropDownButton): Shows previous items as dropdown menu
- `NextButton` (ToolStripButton): Navigates forward in history
- `recentToolStripDropDownButton`: Shows recent history list

Each history entry stores a reference to the viewed object, allowing quick restoration of the view state.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1501-1535](), [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:108-110]()

---

## Export Functionality

The Package Explorer provides multiple export options for extracting package contents to disk.

### Export Single Class

```mermaid
flowchart TD
    ToolButton["ExportButton (ToolStrip)"]
    ShowDialog["SaveFileDialog<br/>Filter: *.uc"]
    UserSave["User Specifies File"]
    WriteFile["File.WriteAllText()<br/>TextEditorPanel.TextEditor.Text"]
    
    ToolButton --> ShowDialog
    ShowDialog --> UserSave
    UserSave --> WriteFile
```

Exports the currently displayed decompiled class to a `.uc` file.

### Export All Classes

```mermaid
flowchart TD
    MenuItem["exportDecompiledClassesToolStripMenuItem"]
    CallExport["DoExportPackageClasses(false)"]
    
    CallExport --> ExportMethod["_UnrealPackage.ExportPackageClasses()"]
    ExportMethod --> CreateDir["Create Directory:<br/>PackageName/Classes/"]
    CreateDir --> IterateClasses["For Each UClass"]
    IterateClasses --> Decompile["Decompile to .uc"]
    Decompile --> WriteFile["Write to File"]
    WriteFile --> ShowResult["MessageBox: Export Complete"]
    ShowResult --> OfferOpen{"User Clicks Yes?"}
    OfferOpen -->|Yes| OpenFolder["Process.Start(exportPath)"]
```

### Export Scripts

The `exportScriptClassesToolStripMenuItem` exports raw script bytecode or script text (if available) instead of decompiled source. This is useful for preserving the original compiled form.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:423-438](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:934-960]()

---

## UI State Persistence

The Package Explorer persists user preferences and UI state through the `XMLSettings.State` object:

| Persisted State | Property | Usage |
|-----------------|----------|-------|
| Search Object Value | `_State.SearchObjectValue` | Restores last search text in SearchObjectTextBox |
| Splitter Distance | `Settings.Default.PackageExplorer_SplitterDistance` | Restores left/right panel split position |

**State Synchronization:**

The state is automatically updated when relevant controls change:
```csharp
SearchObjectTextBox.TextChanged += (e, sender) =>
{
    _State.SearchObjectValue = SearchObjectTextBox.Text;
    _State.Update();
};
```

The state is loaded from `Program.Options.GetState(FileName)` during initialization and persisted back to XML configuration when modified.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:85](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:512-519](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:58-60]()

---

## Async Operations and Threading

The Package Explorer uses asynchronous patterns to keep the UI responsive during long-running operations:

```mermaid
graph TB
    subgraph "UI Thread"
        TabSelect["Tab Selection Event"]
        BeginInvoke["BeginInvoke()"]
        UpdateUI["Update TreeView/Grid"]
    end
    
    subgraph "Background Thread"
        TaskFactory["Task.Factory.StartNew()"]
        LongRunning["TaskCreationOptions.LongRunning"]
        BuildData["Build Node/Row Data"]
        SortFilter["Sort and Filter"]
    end
    
    subgraph "Synchronization"
        UIScheduler["TaskScheduler.FromCurrentSynchronizationContext()"]
        ContinueWith["ContinueWith(result, uiScheduler)"]
    end
    
    TabSelect --> TaskFactory
    TaskFactory --> LongRunning
    LongRunning --> BuildData
    BuildData --> SortFilter
    SortFilter --> ContinueWith
    ContinueWith --> UIScheduler
    UIScheduler --> BeginInvoke
    BeginInvoke --> UpdateUI
```

**Cancellation Support:**

All async operations use `_CancellationTokenSource` to allow cancellation when the tab is closed or disposed:
```csharp
Task.Factory.StartNew(() => { ... }, 
    _CancellationTokenSource.Token, 
    TaskCreationOptions.LongRunning, 
    TaskScheduler.Default)
```

**Progress Reporting:**

Long operations report progress through `ProgressStatus` static class:
- `ProgressStatus.SetStatus(message)` - Updates status text
- `ProgressStatus.SetMaxProgress(max)` - Sets progress bar maximum
- `ProgressStatus.IncrementValue()` - Increments progress bar

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:629-676](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:719-747](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:891-931]()

---

## Package Reload Functionality

The Package Explorer supports reloading the current package without closing the tab:

```mermaid
flowchart LR
    ReloadButton["ReloadButton<br/>(ToolStripMenuItem)"]
    GetPath["filePath = _UnrealPackage<br/>.FullPackageName"]
    CloseTab["ParentForm.Tabs<br/>.CloseTab(this)"]
    LoadNew["ParentForm<br/>.LoadFromFile(filePath)"]
    
    ReloadButton --> GetPath
    GetPath --> CloseTab
    CloseTab --> LoadNew
```

This is useful when the package file has been modified externally or when the user wants to reset the view state.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:962-969]()

---

## Disposal and Cleanup

The Package Explorer implements proper resource disposal to prevent memory leaks:

```mermaid
flowchart TD
    Dispose["Dispose(disposing)"]
    ResetProgress["ProgressStatus.ResetStatus()<br/>ProgressStatus.ResetValue()"]
    
    CheckDisposing{"disposing?"}
    DisposePens["_BorderPen.Dispose()<br/>_LinePen.Dispose()"]
    DisposeWPF["WPFHost.Dispose()"]
    DisposePackage["_UnrealPackage?.Dispose()"]
    DisposeComponents["components?.Dispose()"]
    
    CancelToken["_CancellationTokenSource.Cancel()"]
    DisposeToken["_CancellationTokenSource.Dispose()"]
    
    BaseDispose["base.Dispose(disposing)"]
    
    Dispose --> ResetProgress
    ResetProgress --> CheckDisposing
    CheckDisposing -->|True| DisposePens
    DisposePens --> DisposeWPF
    DisposeWPF --> DisposePackage
    DisposePackage --> DisposeComponents
    CheckDisposing -->|False| CancelToken
    DisposeComponents --> CancelToken
    CancelToken --> DisposeToken
    DisposeToken --> BaseDispose
```

**Key Resources Disposed:**
- `_BorderPen`, `_LinePen` - GDI+ drawing resources
- `WPFHost` - WPF ElementHost for AvalonEdit
- `_UnrealPackage` - UELib package object
- `_CancellationTokenSource` - Async operation cancellation

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:446-476]()

---

## Integration with UELib

The Package Explorer acts as the primary consumer of the UELib parsing engine. Key integration points:

| UELib Component | Usage in Package Explorer |
|-----------------|---------------------------|
| `UnrealLoader.LoadPackage()` | Initial package loading |
| `UnrealPackage.InitializePackage()` | Package object construction and linking |
| `UnrealPackage.NotifyPackageEvent` | Progress reporting during initialization |
| `UnrealPackage.NotifyObjectAdded` | Populating `_ClassesList` during construction |
| `IUnrealDecompilable.Decompile()` | Generating UnrealScript source code |
| `NativesTablePackage` | Native function name resolution for decompilation |
| `UObject.InitializeNodes()` | Lazy loading of object child nodes in trees |

**Package Initialization Flags:**

The initialization process is controlled by `Program.Options.InitFlags` which can include:
- `UnrealPackage.InitFlags.Construct` - Construct object instances
- `UnrealPackage.InitFlags.Deserialize` - Deserialize object data
- `UnrealPackage.InitFlags.Link` - Link object references
- `UnrealPackage.InitFlags.Import` - Import external objects (typically disabled)

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:223](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:327-370](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:256-263]()

---

# Page: Package Loading and Initialization

# Package Loading and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Setup/Setup.vdproj](Setup/Setup.vdproj)
- [UE Explorer/Native Tables/NativesTableList_SuddenAttack2.NTL](UE Explorer/Native Tables/NativesTableList_SuddenAttack2.NTL)
- [UE Explorer/UEExplorer.csproj](UE Explorer/UEExplorer.csproj)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.resx)

</details>



## Purpose and Scope

This document describes the process by which UE Explorer loads and initializes Unreal Engine package files (.upk, .u, etc.) for browsing and decompilation. It covers file validation, binary parsing via UELib, Native Table List (NTL) loading, and metadata extraction. For information about the UI components that display this loaded data, see [User Interface Components](#4.2). For details on the decompilation process that follows initialization, see [Decompilation System](#4.3).

## Loading Sequence Overview

```mermaid
sequenceDiagram
    participant User
    participant ProgramForm
    participant UC_PackageExplorer
    participant FileStream
    participant UnrealLoader
    participant UnrealPackage
    participant ProgressStatus

    User->>ProgramForm: Open .upk/.u file
    ProgramForm->>UC_PackageExplorer: InitializeFromFile(filePath)
    UC_PackageExplorer->>ProgressStatus: SaveStatus()
    
    UC_PackageExplorer->>UC_PackageExplorer: LoadPackage()
    UC_PackageExplorer->>ProgressStatus: SetStatus("PACKAGE_LOADING")
    
    UC_PackageExplorer->>FileStream: Read first 4 bytes
    FileStream-->>UC_PackageExplorer: signature bytes
    UC_PackageExplorer->>UC_PackageExplorer: Validate signature
    
    alt Invalid Signature
        UC_PackageExplorer->>User: Show warning dialog
        alt User declines
            UC_PackageExplorer->>ProgramForm: Close tab
        end
    end
    
    UC_PackageExplorer->>UnrealLoader: LoadPackage(FileName)
    UnrealLoader-->>UC_PackageExplorer: UnrealPackage instance
    
    alt Compressed Package
        UC_PackageExplorer->>User: Show compression notice
        UC_PackageExplorer->>UC_PackageExplorer: Remove most tabs
        UC_PackageExplorer->>UC_PackageExplorer: InitializeMetaInfo()
        UC_PackageExplorer->>UC_PackageExplorer: InitializeUI()
    else Normal Package
        UC_PackageExplorer->>UC_PackageExplorer: Load NTL file
        UC_PackageExplorer->>UC_PackageExplorer: InitializeMetaInfo()
        UC_PackageExplorer->>UC_PackageExplorer: InitializePackage()
        UC_PackageExplorer->>UnrealPackage: InitializePackage(flags)
        UnrealPackage->>UC_PackageExplorer: NotifyPackageEvent callbacks
        UC_PackageExplorer->>ProgressStatus: IncrementValue()
        UC_PackageExplorer->>UC_PackageExplorer: ReadMetaInfo()
        UC_PackageExplorer->>UC_PackageExplorer: InitializeUI()
    end
    
    UC_PackageExplorer->>ProgressStatus: ResetStatus()
    UC_PackageExplorer-->>User: Display package contents
```

**Purpose**: This diagram shows the complete loading flow from user file selection through package initialization and UI display.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:154-379]()

## Entry Point and File Validation

### InitializeFromFile Method

The loading process begins with `InitializeFromFile(string filePath)`, which wraps the loading logic in exception handling and status management.

```mermaid
flowchart TD
    InitializeFromFile["InitializeFromFile(filePath)"]
    SaveStatus["ProgressStatus.SaveStatus()"]
    LoadPackage["LoadPackage()"]
    CatchException["Catch UnrealException"]
    ResetStatus["ProgressStatus.ResetStatus()"]
    ThrowException["Throw exception"]
    
    InitializeFromFile --> SaveStatus
    SaveStatus --> LoadPackage
    LoadPackage --> CatchException
    CatchException --> ResetStatus
    ResetStatus --> ThrowException
    LoadPackage --> ResetStatus
```

**Purpose**: Shows the entry point wrapper that manages progress state and exception handling.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:154-170]()

### Package Signature Validation

Before loading, UE Explorer validates the package file signature to detect non-standard or foreign formats. The validation process:

1. **Read First 4 Bytes**: Opens a `FileStream` and reads the signature
2. **Check Against Known Signatures**: Compares to:
   - `UnrealPackage.Signature` (0x9E2A83C1)
   - `UnrealPackage.Signature_BigEndian`
   - Killing Floor signature (0x9E2A83C2)
   - Hawken signature (0xEA31928C)
   - ArcticCombat signature (0xA1B2C93F)

3. **User Confirmation**: If signature doesn't match, prompts user to continue or abort

```mermaid
flowchart TD
    OpenStream["FileStream(FileName, Read)"]
    ReadBytes["stream.Read(buffer, 0, 4)"]
    ToUInt32["BitConverter.ToUInt32(buffer, 0)"]
    CheckSignature{"signature matches\nknown values?"}
    SetSuppress["UnrealConfig.SuppressSignature = true"]
    LoadPackage["UnrealLoader.LoadPackage(FileName)"]
    ShowWarning["MessageBox.Show(PACKAGE_UNKNOWN_SIGNATURE)"]
    UserChoice{"User clicks Yes?"}
    CloseTab["Close tab and return"]
    
    OpenStream --> ReadBytes
    ReadBytes --> ToUInt32
    ToUInt32 --> CheckSignature
    CheckSignature -->|No| ShowWarning
    ShowWarning --> UserChoice
    UserChoice -->|No| CloseTab
    UserChoice -->|Yes| SetSuppress
    CheckSignature -->|Yes| SetSuppress
    SetSuppress --> LoadPackage
```

**Purpose**: Illustrates the signature validation flow that protects against loading invalid files while allowing user override for custom formats.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:188-224]()

### Known Package Signatures

| Signature | Value | Description |
|-----------|-------|-------------|
| Standard Unreal | `0x9E2A83C1` | Default Unreal Engine package |
| Big Endian | (byte-swapped) | Console platforms |
| Killing Floor | `0x9E2A83C2` | KF-specific variant |
| Hawken | `0xEA31928C` | Custom signature |
| ArcticCombat | `0xA1B2C93F` | Custom signature |

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:198-207]()

## Version and Platform Override

Before parsing, UE Explorer applies user-configured overrides for package version and licensee version, which is useful for packages with incorrect or missing version information.

```mermaid
flowchart TD
    CheckLicensee{"Program.Options\n.bForceLicenseeMode?"}
    SetLicensee["UnrealPackage.OverrideLicenseeVersion\n= Program.Options.LicenseeMode"]
    CheckVersion{"Program.Options\n.bForceVersion?"}
    SetVersion["UnrealPackage.OverrideVersion\n= Program.Options.Version"]
    BeginLoad["Begin loading package"]
    
    CheckLicensee -->|Yes| SetLicensee
    SetLicensee --> CheckVersion
    CheckLicensee -->|No| CheckVersion
    CheckVersion -->|Yes| SetVersion
    SetVersion --> BeginLoad
    CheckVersion -->|No| BeginLoad
```

**Purpose**: Shows how user-configured version overrides are applied before package loading begins.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:175-183]()

## Compressed Package Handling

UE Explorer detects compressed packages by checking `UnrealPackage.Summary.CompressedChunks`. If compression is detected:

1. **Remove Non-Essential Tabs**: Classes, Content, Dependencies, and Tables tabs are removed since compressed data cannot be browsed
2. **Initialize Basic Metadata**: Only package-level metadata is displayed
3. **Show Decompression Guide**: Prompts user with instructions to decompress using external tools

```mermaid
flowchart TD
    LoadComplete["UnrealLoader.LoadPackage() complete"]
    CheckCompressed{"CompressedChunks != null\n&& .Any()?"}
    RemoveTabs["Remove Classes, Content, Deps, Tables tabs"]
    InitMeta["InitializeMetaInfo()"]
    InitUI["InitializeUI()"]
    ShowDialog["MessageBox: PACKAGE_IS_COMPRESSED"]
    UserOK{"User clicks OK?"}
    OpenGildor["Process.Start(gildor.org)"]
    ShowHowto["MessageBox: COMPRESSED_HOWTO"]
    Return["Return early"]
    ContinueNormal["Continue normal initialization"]
    
    LoadComplete --> CheckCompressed
    CheckCompressed -->|Yes| RemoveTabs
    RemoveTabs --> InitMeta
    InitMeta --> InitUI
    InitUI --> ShowDialog
    ShowDialog --> UserOK
    UserOK -->|Yes| OpenGildor
    OpenGildor --> ShowHowto
    ShowHowto --> Return
    UserOK -->|No| Return
    CheckCompressed -->|No| ContinueNormal
```

**Purpose**: Demonstrates the specialized handling path for compressed packages that cannot be fully browsed without decompression.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:226-247]()

## Native Table List (NTL) Loading

Native Table Lists map native function indices to their actual names, which is critical for correct decompilation. UE Explorer loads the appropriate NTL file based on user settings.

### NTL Loading Process

```mermaid
flowchart TD
    BuildPath["ntlPath = Path.Combine(StartupPath,\n'Native Tables',\nProgram.Options.NTLPath + '.NTL')"]
    CheckExists{"File.Exists(ntlPath)?"}
    OpenStream["FileStream.Open(ntlPath, Read, Shared)"]
    CreateNTL["new NativesTablePackage()"]
    Deserialize["NTLPackage.Deserialize(stream)"]
    AssignToPackage["_UnrealPackage.NTLPackage = NTLPackage"]
    ContinueInit["Continue initialization"]
    
    BuildPath --> CheckExists
    CheckExists -->|Yes| OpenStream
    OpenStream --> CreateNTL
    CreateNTL --> Deserialize
    Deserialize --> AssignToPackage
    AssignToPackage --> ContinueInit
    CheckExists -->|No| ContinueInit
```

**Purpose**: Shows how the Native Table List file is located, loaded, and attached to the package for use during decompilation.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:256-263]()

### Available NTL Files

The following NTL files ship with UE Explorer (from project file):

| NTL File | Game/Engine |
|----------|-------------|
| `NativesTableList_UT.NTL` | Unreal Tournament |
| `NativesTableList_UT2004.NTL` | Unreal Tournament 2004 |
| `NativesTableList_UT3.NTL` | Unreal Tournament 3 |
| `NativesTableList_UDK-2011-08.NTL` | UDK August 2011 |
| `NativesTableList_UDK-2012-05.NTL` | UDK May 2012 |
| `NativesTableList_Brother_Bear.NTL` | Brother Bear |
| `NativesTableList_DukeNukemForever2011.NTL` | Duke Nukem Forever |
| `NativesTableList_X-COM_Enforcer.NTL` | X-COM Enforcer |
| `NativesTableList_SuddenAttack2.NTL` | Sudden Attack 2 |
| Others | Various games |

Sources: [UE Explorer/UEExplorer.csproj:168-209]()

## Package Initialization via UELib

After loading the binary package data, UE Explorer invokes UELib's initialization system to construct the object model.

### Initialization Flags

The initialization process is controlled by flags configured in `Program.Options.InitFlags`:

| Flag | Purpose |
|------|---------|
| `Construct` | Construct object instances from export/import tables |
| `Deserialize` | Deserialize object binary data |
| `Link` | Link object references |
| `Import` | (Disabled) Import external package objects |

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:331-343]()

### Initialization Sequence

```mermaid
flowchart TD
    CreateClassList["_ClassesList = new List<UClass>()"]
    AttachEvents["Attach NotifyPackageEvent\nand NotifyObjectAdded"]
    ResetProgress["ProgressStatus.ResetValue()"]
    CalcMax["Calculate max progress:\nExports + Imports + Deserialize"]
    SetMax["ProgressStatus.SetMaxProgress(max)"]
    ShowLoading["ProgressStatus.Loading.Visible = true"]
    
    TryBlock["try block"]
    GetPlatform["Parse platformMenuItem.Text"]
    SetPlatform["_UnrealPackage.CookerPlatform = platform"]
    InitPackage["_UnrealPackage.InitializePackage(\nProgram.Options.InitFlags)"]
    ReadMeta["ReadMetaInfo()"]
    
    CatchBlock["catch exception"]
    FinallyBlock["finally block"]
    DetachEvents["Detach event handlers"]
    ResetProgress2["ProgressStatus.ResetValue()"]
    
    CreateClassList --> AttachEvents
    AttachEvents --> ResetProgress
    ResetProgress --> CalcMax
    CalcMax --> SetMax
    SetMax --> ShowLoading
    ShowLoading --> TryBlock
    
    TryBlock --> GetPlatform
    GetPlatform --> SetPlatform
    SetPlatform --> InitPackage
    InitPackage --> ReadMeta
    ReadMeta --> FinallyBlock
    
    TryBlock --> CatchBlock
    CatchBlock --> FinallyBlock
    FinallyBlock --> DetachEvents
    DetachEvents --> ResetProgress2
```

**Purpose**: Illustrates the initialization orchestration including platform detection, progress tracking, and event management.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:324-379]()

### Package Event Notifications

During initialization, UELib fires events that UC_PackageExplorer handles for progress tracking and class collection:

```mermaid
stateDiagram-v2
    [*] --> Construct: InitializePackage called
    Construct --> Deserialize: All objects constructed
    Deserialize --> Link: All objects deserialized
    Link --> [*]: All objects linked
    
    note right of Construct
        Event: Construct
        Handler: SetStatus("CONSTRUCTING_OBJECTS")
    end note
    
    note right of Deserialize
        Event: Deserialize
        Handler: SetStatus("DESERIALIZING_OBJECTS")
    end note
    
    note right of Link
        Event: Link
        Handler: SetStatus("LINKING_OBJECTS")
    end note
```

**Purpose**: Shows the initialization phases and their corresponding status updates.

| Event ID | Status Message | Purpose |
|----------|----------------|---------|
| `Construct` | `CONSTRUCTING_OBJECTS` | Creating object instances |
| `Deserialize` | `DESERIALIZING_OBJECTS` | Reading object data |
| `Import` | `IMPORTING_OBJECTS` | Loading external refs (disabled) |
| `Link` | `LINKING_OBJECTS` | Resolving references |
| `Object` | (increments progress) | Per-object processing |

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:478-502]()

### Class Collection

As objects are constructed, `_OnNotifyObjectAdded` collects all `UClass` objects into `_ClassesList` for the Classes tab:

```mermaid
flowchart TD
    ObjectAdded["NotifyObjectAdded event"]
    CheckClass{"ObjectRef.ExportTable != null\n&& ClassIndex == 0\n&& Name != 'none'?"}
    AddToList["_ClassesList.Add((UClass)ObjectRef)"]
    Continue["Continue processing"]
    
    ObjectAdded --> CheckClass
    CheckClass -->|Yes| AddToList
    AddToList --> Continue
    CheckClass -->|No| Continue
```

**Purpose**: Demonstrates how UClass objects are identified and collected during package initialization for later UI display.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:613-619]()

## Metadata Extraction

### InitializeMetaInfo

This method extracts and displays package-level metadata from the `UnrealPackage.Summary`:

```mermaid
flowchart TD
    subgraph "Basic Info"
        Version["VersionValue.Text = Version.ToString()"]
        Flags["FlagsValue.Text = FlagToString(PackageFlags)"]
        Licensee["LicenseeValue.Text = LicenseeVersion"]
        GUID["Label_GUID.Text = Summary.Guid"]
    end
    
    subgraph "Optional Info"
        CheckEngine{"Summary.EngineVersion != 0?"}
        ShowEngine["Display EngineVersion\n(version/licensee format)"]
        
        CheckFolder{"Summary.FolderName != 'None'?"}
        ShowFolder["Display FolderName"]
        
        CheckCooker{"Summary.CookerVersion != 0?"}
        ShowCooker["Display CookerVersion\n(version/licensee format)"]
    end
    
    subgraph "Build and Flags"
        Build["BuildValue.Text = Build.Name"]
        EnumerateFlags["Summary.PackageFlags.EnumerateFlags()"]
        PopulateGrid["Add each flag to DataGridView_Flags"]
    end
    
    CheckEngine -->|Yes| ShowEngine
    CheckFolder -->|Yes| ShowFolder
    CheckCooker -->|Yes| ShowCooker
```

**Purpose**: Visualizes the package metadata extraction and display process.

**Metadata Fields Displayed:**

| Field | Source | Format |
|-------|--------|--------|
| Version | `UnrealPackage.Version` | Integer |
| Flags | `Summary.PackageFlags` | Comma-separated flags |
| Licensee | `UnrealPackage.LicenseeVersion` | Integer |
| GUID | `Summary.Guid` | GUID string |
| Engine Version | `Summary.EngineVersion` | version/licensee |
| Folder | `Summary.FolderName` | String |
| Cooker Version | `Summary.CookerVersion` | version/licensee |
| Build | `UnrealPackage.Build.Name` | Enum name |
| Individual Flags | `PackageFlags` enum | Grid of flag=value |

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:270-322]()

### ReadMetaInfo

This method reads custom decompiler metadata embedded as `UConst` objects with names starting with `META_DECOMPILER`:

```mermaid
flowchart TD
    FindConsts["Find all UConst objects\nwhere Name starts with\n'META_DECOMPILER'"]
    
    ForEachConst["For each const"]
    GetValue["value = ((UConst)obj).Value"]
    GetParams["parms = Name.Substring(16).Split('_')"]
    
    SwitchType{"parms[0]"}
    
    VAR["'VAR'"]
    SwitchVarType{"parms[1]"}
    Author["'AUTHOR': Display author"]
    Copyright["'COPYRIGHT': Display copyright"]
    
    EVENT["'EVENT'"]
    SwitchEvent{"parms[1]"}
    OnLoad["'ONLOAD'"]
    SwitchOnLoad{"parms[2]"}
    Message["'MESSAGE': Set ONLOAD_MESSAGE"]
    
    FindConsts --> ForEachConst
    ForEachConst --> GetValue
    GetValue --> GetParams
    GetParams --> SwitchType
    
    SwitchType --> VAR
    VAR --> SwitchVarType
    SwitchVarType --> Author
    SwitchVarType --> Copyright
    
    SwitchType --> EVENT
    EVENT --> SwitchEvent
    SwitchEvent --> OnLoad
    OnLoad --> SwitchOnLoad
    SwitchOnLoad --> Message
```

**Purpose**: Shows the metadata extraction system for custom decompiler messages embedded in packages.

**Supported Metadata Constants:**

| Const Name | Purpose | Display Target |
|------------|---------|----------------|
| `META_DECOMPILER_VAR_AUTHOR` | Package author | `LABEL_Author` |
| `META_DECOMPILER_VAR_COPYRIGHT` | Copyright notice | `LABEL_Copyright` |
| `META_DECOMPILER_EVENT_ONLOAD_MESSAGE` | Load-time message | `ONLOAD_MESSAGE` (shown in dialog) |

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:383-421]()

## Error Handling

### Exception Hierarchy

```mermaid
flowchart TD
    InitializeFromFile["InitializeFromFile()"]
    SaveStatus["ProgressStatus.SaveStatus()"]
    TryBlock["try block"]
    LoadPackage["LoadPackage()"]
    
    CatchUnreal["catch (UnrealException)"]
    WrapException["throw new UnrealException(\n'Couldn't load or initialize package',\nexception)"]
    
    FinallyBlock["finally block"]
    ResetStatus["ProgressStatus.ResetStatus()"]
    
    InitializeFromFile --> SaveStatus
    SaveStatus --> TryBlock
    TryBlock --> LoadPackage
    
    LoadPackage --> CatchUnreal
    CatchUnreal --> WrapException
    
    LoadPackage --> FinallyBlock
    WrapException --> FinallyBlock
    FinallyBlock --> ResetStatus
```

**Purpose**: Demonstrates the exception handling structure that ensures progress state is always restored.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:154-170]()

### LoadPackage Exception Scenarios

Within `LoadPackage()`, specific exceptions are thrown:

```mermaid
flowchart TD
    LoadPackage["LoadPackage()"]
    
    TrySignature["try: Read signature"]
    CatchSigError["catch (Exception e)"]
    ThrowSigError["throw new UnrealException(e.Message, e)"]
    
    TryLoad["try: UnrealLoader.LoadPackage()"]
    CatchLoadError["catch (Exception e)"]
    ThrowLoadError["throw new UnrealException(e.Message, e)"]
    
    TryInit["try: InitializePackage()"]
    CatchInitError["catch (Exception e)"]
    ThrowInitError["throw new UnrealException(\n'Couldn't load ' + FileName +\n'! Event:Initializing Package',\ne)"]
    
    LoadPackage --> TrySignature
    TrySignature --> CatchSigError
    CatchSigError --> ThrowSigError
    
    LoadPackage --> TryLoad
    TryLoad --> CatchLoadError
    CatchLoadError --> ThrowLoadError
    
    LoadPackage --> TryInit
    TryInit --> CatchInitError
    CatchInitError --> ThrowInitError
```

**Purpose**: Shows the three main error points and how they're wrapped in `UnrealException` for consistent error reporting.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:172-379]()

## Summary

The package loading and initialization process in UE Explorer follows this sequence:

1. **Entry Point**: `InitializeFromFile()` provides progress state management and exception handling
2. **Validation**: File signature is verified against known Unreal and custom game signatures
3. **Configuration**: Version and licensee overrides are applied if configured
4. **Binary Loading**: `UnrealLoader.LoadPackage()` parses the package file structure
5. **Compression Check**: Compressed packages receive limited UI and user guidance
6. **NTL Loading**: Native Table List is loaded based on user settings
7. **Object Construction**: UELib's `InitializePackage()` constructs, deserializes, and links objects
8. **Metadata Extraction**: Package metadata and custom decompiler information is extracted
9. **UI Initialization**: Tab views are populated with the loaded data

This architecture separates concerns between file I/O and validation (UC_PackageExplorer), binary parsing (UELib), and UI display (various tab components), enabling robust error handling and progress feedback throughout the loading process.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:154-570]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.resx)

</details>



This page documents the user interface components that comprise the Package Explorer's visual structure. It covers the main layout, navigation panels, tree views, data grids, and toolbars that allow users to browse and inspect Unreal Engine packages. For information about how packages are loaded and initialized, see [Package Loading and Initialization](#4.1). For details on the decompilation system that generates the content displayed in the text editor, see [Decompilation System](#4.3).

## Main Layout Structure

The Package Explorer uses a two-panel split container layout defined in the `UC_PackageExplorer` control:

```mermaid
graph TB
    UC_PackageExplorer["UC_PackageExplorer<br/>Main Container"]
    splitContainer1["splitContainer1<br/>SplitContainer"]
    
    Panel_Main["Panel_Main<br/>Navigation Panel<br/>(Left Side)"]
    Panel_Content["Panel_Content<br/>Content Display Panel<br/>(Right Side)"]
    
    panel1["panel1<br/>Tab Container"]
    panel2["panel2<br/>Toolbar Container"]
    ToolStrip_Main["ToolStrip_Main<br/>Search and Tools"]
    
    panel3["panel3<br/>Content Toolbar"]
    panel4["panel4<br/>Editor Container"]
    ToolStrip_Content["ToolStrip_Content<br/>Navigation Bar"]
    WPFHost["WPFHost<br/>ElementHost"]
    TextEditorPanel["TextEditorPanel<br/>AvalonEdit (WPF)"]
    
    TabControl_General["TabControl_General<br/>Main Tab Control"]
    
    UC_PackageExplorer --> splitContainer1
    splitContainer1 --> Panel_Main
    splitContainer1 --> Panel_Content
    
    Panel_Main --> panel1
    Panel_Main --> panel2
    panel1 --> TabControl_General
    panel2 --> ToolStrip_Main
    
    Panel_Content --> panel3
    Panel_Content --> panel4
    panel3 --> ToolStrip_Content
    panel4 --> WPFHost
    WPFHost --> TextEditorPanel
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:28-105](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:58-92]()

The split container is initialized with `FixedPanel.Panel1`, meaning the left navigation panel has a fixed width while the right content panel resizes. The splitter distance is restored from user settings via `Settings.Default.PackageExplorer_SplitterDistance`.

## Navigation Panel: Tab Control Structure

The left panel contains `TabControl_General`, which organizes package information into six primary tabs:

```mermaid
graph TD
    TabControl_General["TabControl_General"]
    
    TabPage_Package["TabPage_Package<br/>Icon: Package (42)"]
    TabPage_Classes["TabPage_Classes<br/>Icon: UClass (39)"]
    TabPage_Content["TabPage_Content<br/>Icon: Content (18)"]
    TabPage_Deps["TabPage_Deps<br/>Icon: DependancyGraph (44)"]
    TabPage_Chunks["TabPage_Chunks<br/>Icon: Chunks (24)"]
    TabPage_Tables["TabPage_Tables<br/>Icon: Table (19)"]
    
    TabControl_General --> TabPage_Package
    TabControl_General --> TabPage_Classes
    TabControl_General --> TabPage_Content
    TabControl_General --> TabPage_Deps
    TabControl_General --> TabPage_Chunks
    TabControl_General --> TabPage_Tables
    
    PackageMeta["Package Metadata Display"]
    ClassTree["TreeView_Classes"]
    ContentTree["TreeView_Content"]
    DepsTree["TreeView_Deps"]
    ChunksGrid["DataGridView_Chunks"]
    TablesNested["TabControl_Tables<br/>(Nested)"]
    
    TabPage_Package --> PackageMeta
    TabPage_Classes --> ClassTree
    TabPage_Content --> ContentTree
    TabPage_Deps --> DepsTree
    TabPage_Chunks --> ChunksGrid
    TabPage_Tables --> TablesNested
    
    NameTable["TabPage_Names<br/>DataGridView_NameTable"]
    ExportTable["TabPage_Exports<br/>TreeView_Exports"]
    ImportTable["TabPage_Imports<br/>TreeView_Imports"]
    GenTable["TabPage_Generations<br/>DataGridView_GenerationsTable"]
    
    TablesNested --> NameTable
    TablesNested --> ExportTable
    TablesNested --> ImportTable
    TablesNested --> GenTable
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:265-276](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:522-571]()

Tabs use lazy loading—content is populated only when the tab is first selected, triggered by the `TabControl_General_Selecting` event handler at [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:679-715](). Some tabs are conditionally removed if the package lacks corresponding data (e.g., `TabPage_Deps` is removed if there are no imports).

## Package Metadata Display

The **Package** tab displays package header information and flags in a static layout:

| Component | Purpose | Data Source |
|-----------|---------|-------------|
| `Label_GUID` | Package unique identifier | `_UnrealPackage.Summary.Guid` |
| `VersionValue` | Package format version | `_UnrealPackage.Version` |
| `LicenseeValue` | Licensee version number | `_UnrealPackage.LicenseeVersion` |
| `FlagsValue` | Hexadecimal flag representation | `_UnrealPackage.Summary.PackageFlags` |
| `BuildValue` | Detected Unreal build | `_UnrealPackage.Build.Name` |
| `EngineValue` | Engine version (optional) | `_UnrealPackage.Summary.EngineVersion` |
| `CookerValue` | Cooker version (optional) | `_UnrealPackage.Summary.CookerVersion` |
| `FolderValue` | Package folder (optional) | `_UnrealPackage.Summary.FolderName` |
| `DataGridView_Flags` | Individual flag breakdown | Enumerated from `PackageFlags` |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:270-322]()

Two numeric up-down controls (`Num_ObjectIndex`, `Num_NameIndex`) allow users to look up objects and names by index, triggering searches via `Num_ObjectIndex_ValueChanged` and `Num_NameIndex_ValueChanged` handlers.

## TreeView Components

### Classes TreeView

The `TreeView_Classes` displays all `UClass` objects in the package as a filterable tree:

```mermaid
graph LR
    TreeView_Classes["TreeView_Classes"]
    ObjectNode["ObjectNode<br/>Custom TreeNode"]
    UObject["UObject Reference"]
    
    classesFilterTextBox["classesFilterTextBox<br/>Filter Input"]
    checkBoxDeepFiltering["checkBoxDeepFiltering<br/>Deep Filter Toggle"]
    _CheckBox_ToggleHierachy["_CheckBox_ToggleHierachy<br/>Hierarchy Toggle"]
    
    TreeView_Classes --> ObjectNode
    ObjectNode --> UObject
    
    classesFilterTextBox -.->|Filters| TreeView_Classes
    checkBoxDeepFiltering -.->|Recursive Filter| TreeView_Classes
    _CheckBox_ToggleHierachy -.->|Flat/Hierarchy| TreeView_Classes
    
    BeforeExpand["BeforeExpand Event<br/>_OnClassesNodeExpand"]
    AfterSelect["AfterSelect Event<br/>_OnClassesNodeSelected"]
    NodeMouseClick["NodeMouseClick Event<br/>TreeView_Classes_NodeMouseClick"]
    
    TreeView_Classes --> BeforeExpand
    TreeView_Classes --> AfterSelect
    TreeView_Classes --> NodeMouseClick
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:621-677](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1022-1025](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1047-1067]()

The tree is populated asynchronously using `Task.Factory.StartNew` to sort and create nodes on a background thread, then populated via `BeginInvoke` on the UI thread. Each node is an `ObjectNode` containing a reference to its `UObject`. Nodes initially contain a placeholder "DUMMYNODE" that is replaced with child nodes when expanded.

**Node Initialization Flow:**

1. `CreateClassesList` method builds sorted list of `UClass` objects
2. Parallel node creation with image keys based on `obj.GetImageName()`
3. Dummy nodes added to expandable items
4. Color coding applied: red for errors, gray for hidden/deprecated classes
5. Expansion triggers `InitializeNodes` on the UObject to populate children

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:621-677]()

### Content TreeView

The `TreeView_Content` displays the package's export hierarchy organized by outer relationships:

```mermaid
graph TD
    TreeView_Content["TreeView_Content"]
    RootNodes["Root Export Objects<br/>(OuterIndex.IsNull)"]
    ObjectNode2["ObjectNode<br/>(Tag = UExportTableItem)"]
    
    contentFilterTextBox["contentFilterTextBox<br/>Filter Input"]
    Button_Export["Button_Export<br/>Export Selected"]
    
    TreeView_Content --> RootNodes
    RootNodes --> ObjectNode2
    
    contentFilterTextBox -.->|Filters| TreeView_Content
    Button_Export -.->|Triggers| Button_Export_Click
    
    BeforeExpand2["BeforeExpand Event<br/>TreeView_Content_BeforeExpand"]
    AfterSelect2["AfterSelect Event<br/>TreeView_Content_AfterSelect"]
    NodeMouseClick2["NodeMouseClick Event<br/>TreeView_Content_NodeMouseClick"]
    
    TreeView_Content --> BeforeExpand2
    TreeView_Content --> AfterSelect2
    TreeView_Content --> NodeMouseClick2
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:886-932](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:839-884]()

Unlike the classes tree, the content tree uses lazy recursive loading. The `CreateContentNodesFor` method only creates immediate children, adding "DUMMYNODE" placeholders to any node that has children. When the user expands a node, `TreeView_Content_BeforeExpand` removes the dummy and populates the actual children.

**Node Color Coding:**

- **CadetBlue**: Object constructed from an archetype
- **DarkOrange**: Class type not supported by deserializer
- **Red**: Deserialization error occurred

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:764-805]()

### Dependencies TreeView

The `TreeView_Deps` displays imported packages and their nested imports:

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:717-748](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:750-762]()

The tree is built by filtering imports with `OuterIndex.IsNull` and `ClassName == "Package"`, then recursively calling `GetDependencyOn` to build the hierarchy. Each node's tooltip displays the import's class name.

## Data Grid Components

### Flags Grid

`DataGridView_Flags` displays package flags as a two-column table:

| Column | Description |
|--------|-------------|
| **Flag** | Enumerated flag name from `PackageFlag` enum |
| **Condition** | Always "True" for set flags |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:310-321]()

Flags are extracted by calling `EnumerateFlags()` on the package flags value, converting indices to enum names.

### Name Table Grid

`DataGridView_NameTable` displays the package's name table:

| Column | Description |
|--------|-------------|
| **Name** | String value from `UNameTableItem.Name` |
| **Flags** | Hexadecimal representation of name flags |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:575-593]()

Populated asynchronously via `AddNameNodeAsync` which uses `Invoke` to safely add rows from a background thread.

### Generations Table Grid

`DataGridView_GenerationsTable` displays package generation history:

| Column | Description |
|--------|-------------|
| **Names** | `gen.NameCount` - Number of names in generation |
| **Exports** | `gen.ExportCount` - Number of exports in generation |
| **Net Objects** | `gen.NetObjectCount` - Number of networked objects |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:818-824]()

### Chunks Grid

`DataGridView_Chunks` displays compressed chunk information for cooked packages:

| Column | Description |
|--------|-------------|
| **Uncompressed Offset** | Offset in uncompressed data |
| **Uncompressed Size** | Size when decompressed |
| **Compressed Offset** | Offset in compressed file |
| **Compressed Size** | Size in compressed form |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:826-837]()

## Content Display Panel

The right panel displays decompiled code and object information:

```mermaid
graph TD
    Panel_Content["Panel_Content"]
    panel3["panel3<br/>Top Section"]
    panel4["panel4<br/>Main Editor"]
    
    ToolStrip_Content["ToolStrip_Content<br/>Navigation Toolbar"]
    WPFHost["WPFHost<br/>ElementHost Container"]
    TextEditorPanel["TextEditorPanel<br/>WPF Control"]
    
    Panel_Content --> panel3
    Panel_Content --> panel4
    panel3 --> ToolStrip_Content
    panel4 --> WPFHost
    WPFHost --> TextEditorPanel
    
    PrevButton["PrevButton<br/>Back Navigation"]
    NextButton["NextButton<br/>Forward Navigation"]
    recentToolStripDropDownButton["Recent History"]
    ExportButton["ExportButton<br/>Save as .uc"]
    SearchBox["SearchBox<br/>Find in Document"]
    FindButton["FindButton<br/>Execute Search"]
    Label_ObjectName["Label_ObjectName<br/>Current Object Path"]
    ViewTools["ViewTools<br/>Context Actions"]
    
    ToolStrip_Content --> PrevButton
    ToolStrip_Content --> NextButton
    ToolStrip_Content --> recentToolStripDropDownButton
    ToolStrip_Content --> ExportButton
    ToolStrip_Content --> SearchBox
    ToolStrip_Content --> FindButton
    ToolStrip_Content --> Label_ObjectName
    ToolStrip_Content --> ViewTools
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:102-119]()

### Text Editor Panel

The `TextEditorPanel` is a WPF control hosted via `ElementHost`, using the AvalonEdit library for syntax highlighting:

**Initialization Steps:**

1. Folding manager installed for code block collapsing ([UE Explorer/UI/Tabs/UC_PackageExplorer.cs:63-65]())
2. UnrealScript syntax highlighting loaded from `Config/UnrealScript.xshd` ([UE Explorer/UI/Tabs/UC_PackageExplorer.cs:67-77]())
3. Context menu event handlers attached ([UE Explorer/UI/Tabs/UC_PackageExplorer.cs:79-84]())

**Context Menu Actions:**

- **Search Wiki**: Opens UnrealWiki search for selected text
- **Search Document**: Finds next occurrence in current document
- **Search Package**: Searches across all classes
- **Search Object**: Searches by object group

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:99-150]()

### Navigation History

Navigation buttons maintain a history stack of viewed objects:

- `PrevButton`: Dropdown showing previous objects, clicking navigates back
- `NextButton`: Returns to next object after going back
- `recentToolStripDropDownButton`: Shows complete recent history

The history is managed via `_RecentHistory` list and `_HistoryPosition` index in the code.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1405-1504]()

## Filter and Search Components

### TreeView Filters

Both `TreeView_Classes` and `TreeView_Content` have filter text boxes that dynamically hide/show nodes:

```mermaid
graph LR
    FilterTextBox["Filter TextBox"]
    TextChanged["TextChanged Event"]
    FilterTree["FilterTreeNodes Method"]
    DeepFilter["checkBoxDeepFiltering<br/>Recursive Search"]
    
    FilterTextBox --> TextChanged
    TextChanged --> FilterTree
    DeepFilter -.->|Enables| FilterTree
    
    MatchLogic["Node.Text.Contains(filter)<br/>Case-insensitive"]
    HideNode["Node.Remove() from Parent"]
    ShowNode["Re-add Node to Parent"]
    
    FilterTree --> MatchLogic
    MatchLogic -->|No Match| HideNode
    MatchLogic -->|Match| ShowNode
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1645-1734]()

The deep filtering option, when enabled, recursively searches child nodes and shows parent nodes if any descendant matches.

### Search by Object Group

The `SearchObjectTextBox` in the main toolbar allows searching for objects by group (class name):

```mermaid
graph LR
    SearchObjectTextBox["SearchObjectTextBox<br/>Group Filter"]
    SearchByObjectGroupButton["SearchByObjectGroupButton<br/>Execute"]
    
    DoSearchObjectByGroup["DoSearchObjectByGroup Method"]
    
    SearchByObjectGroupButton --> DoSearchObjectByGroup
    SearchObjectTextBox -.->|Text Value| DoSearchObjectByGroup
    
    FilterExports["Filter _UnrealPackage.Exports<br/>By ClassName"]
    PopulateTree["Populate TreeView_Exports"]
    SwitchTab["Switch to TabPage_Exports"]
    
    DoSearchObjectByGroup --> FilterExports
    FilterExports --> PopulateTree
    PopulateTree --> SwitchTab
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1568-1643]()

The method filters the package's export table by matching the `ClassName` against the search term, then displays results in the Exports sub-tab.

## Main Toolbar Components

The `ToolStrip_Main` at the top of the navigation panel provides package-level actions:

| Component | Purpose | Handler Method |
|-----------|---------|----------------|
| `SearchByObjectGroupButton` | Trigger object group search | Button click executes search |
| `SearchObjectTextBox` | Input for object group name | Text used by search |
| `_Tools_StripDropDownButton` | Dropdown menu for tools | Contains sub-items |
| `exportDecompiledClassesToolStripMenuItem` | Export all classes | `_OnExportClassesClick` |
| `exportScriptClassesToolStripMenuItem` | Export scripts only | `_OnExportScriptsClick` |
| `findNextToolStripMenuItem` | Find next in document | Keyboard shortcut: F3 |
| `findInDocumentToolStripMenuItem` | Search document | Keyboard shortcut: Ctrl+F |
| `findInClassesToolStripMenuItem` | Search classes | Keyboard shortcut: Ctrl+Shift+F |
| `viewBufferToolStripMenuItem` | Open hex viewer | Keyboard shortcut: Ctrl+B |
| `ReloadButton` | Reload package | Closes and reopens file |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:90-101](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:43-52]()

Keyboard shortcuts are loaded from the resource file and stored in private fields (`_FindNextShortcutKeys`, etc.) during component initialization.

## Node Context Menu System

All tree views support right-click context menus built dynamically based on the selected node's object type:

```mermaid
graph TD
    NodeMouseClick["TreeNodeMouseClick Event"]
    CheckButton["Check MouseButtons.Right"]
    ShowNodeContextMenuStrip["ShowNodeContextMenuStrip Method"]
    
    NodeMouseClick --> CheckButton
    CheckButton -->|Right Click| ShowNodeContextMenuStrip
    
    BuildItemNodes["BuildItemNodes Method"]
    ContextMenuStrip["Create ContextMenuStrip"]
    
    ShowNodeContextMenuStrip --> ContextMenuStrip
    ShowNodeContextMenuStrip --> BuildItemNodes
    
    CheckInterfaces["Check Object Interfaces"]
    AddViewObject["View Object (IUnrealDecompilable)"]
    AddViewOuter["View Outer (obj.Outer != null)"]
    AddViewSuper["View Parent (UStruct.Super != null)"]
    AddViewTokens["View Tokens (ByteCodeManager != null)"]
    AddViewBuffer["View Buffer (IBuffered interface)"]
    
    BuildItemNodes --> CheckInterfaces
    CheckInterfaces --> AddViewObject
    CheckInterfaces --> AddViewOuter
    CheckInterfaces --> AddViewSuper
    CheckInterfaces --> AddViewTokens
    CheckInterfaces --> AddViewBuffer
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1102-1122](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1124-1233]()

The `BuildItemNodes` method dynamically adds menu items based on:

- **IUnrealDecompilable**: Adds "View Object" to display decompiled code
- **obj.Outer**: Adds "View Outer" to navigate to containing object
- **UStruct.Super**: Adds "View Parent" for class inheritance navigation
- **UStruct.ByteCodeManager**: Adds "View Tokens", "View Disassembled Tokens", "View Replication"
- **UStruct.ScriptText/ProcessedText/CppText**: Adds options to view raw script text
- **IBuffered**: Adds "View Buffer in Hex" to open hex viewer
- **IUnrealViewable**: Adds options to open in UModel viewer (if configured)

## UI State Persistence

The Package Explorer saves UI state per-file using the `_State` object:

**Persisted State:**

- `SearchObjectValue`: Last search term in SearchObjectTextBox
- Splitter distance: `Settings.Default.PackageExplorer_SplitterDistance`

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:85](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:512-519](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1782-1785]()

The state is loaded from `Program.Options.GetState(FileName)` during initialization and updated via `_State.Update()` whenever values change.

## Visual Styling

All UI components use consistent theming:

- **TreeViews**: Windows Explorer theme applied via `SetWindowTheme` ([UE Explorer/UI/Tabs/UC_PackageExplorer.cs:87-91]())
- **Background Colors**: White (`Color.White`) for main areas, light gray (`Color.FromArgb(247, 247, 247)`) for inputs
- **Grid Lines**: Light gray (`Color.FromArgb(237, 237, 237)`)
- **Icons**: Shared `VSIcons` ImageList with 45 icons for different object types

The icon system uses string keys like "UClass", "UFunction", "UProperty" that map to object types via the `GetImageName()` extension method on UObject.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:183-232]()

---

# Page: Decompilation System

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Setup/Setup.vdproj](Setup/Setup.vdproj)
- [UE Explorer/Native Tables/NativesTableList_SuddenAttack2.NTL](UE Explorer/Native Tables/NativesTableList_SuddenAttack2.NTL)
- [UE Explorer/UEExplorer.csproj](UE Explorer/UEExplorer.csproj)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.resx)

</details>



The Decompilation System transforms compiled bytecode within Unreal Engine packages into human-readable UnrealScript source code. This system operates on UObject derivatives (primarily UClass and UFunction) that implement the decompilation interface, coordinating bytecode token parsing, native function resolution, and formatted text output.

**Related pages:** For information about package loading and initialization, see [Package Loading and Initialization](#4.1). For UI components that display decompiled output, see [User Interface Components](#4.2). For exporting decompiled content to disk, see [Export Features](#4.5).

## Architecture Overview

The decompilation system consists of four primary layers that transform binary data into source code:

```mermaid
graph TB
    subgraph "Input Layer"
        UFunction["UFunction<br/>Compiled bytecode<br/>+ metadata"]
        NTLFile["NTL File<br/>Native function<br/>mappings"]
    end
    
    subgraph "UELib Decompilation Engine"
        IUnrealDecompilable["IUnrealDecompilable<br/>Interface contract"]
        TokenReader["Token Reader<br/>Parse bytecode stream"]
        NativeMapper["Native Mapper<br/>Resolve function indices"]
        Decompiler["Decompiler<br/>Generate UnrealScript"]
    end
    
    subgraph "Template System"
        Templates["Decompilation Templates<br/>struct.tokens.txt<br/>struct.tokens-disassembled.txt"]
    end
    
    subgraph "Output Layer"
        TextEditor["AvalonEdit TextEditor<br/>Display source code"]
        ExportHelper["ExportHelpers<br/>Write to .uc files"]
    end
    
    UFunction --> IUnrealDecompilable
    NTLFile --> NativeMapper
    IUnrealDecompilable --> TokenReader
    TokenReader --> NativeMapper
    NativeMapper --> Decompiler
    Templates --> Decompiler
    Decompiler --> TextEditor
    Decompiler --> ExportHelper
```

**Decompilation System Architecture**

The system is implemented primarily in **Eliot.UELib** (the parsing library) with UE Explorer providing the user interface and orchestration. When a user selects a class in the Package Explorer, the following occurs:

1. The selected `UClass` or `UFunction` object is checked for the `IUnrealDecompilable` interface
2. If decompilable, UELib's token reader parses the bytecode stream
3. Native function indices are resolved using the loaded NTL (Native Table List) file
4. The decompiler generates UnrealScript text with proper formatting
5. Output is displayed in the AvalonEdit TextEditor control

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1-200](), Diagram 4 from architecture overview

## Decompilable Interface Contract

Objects that can be decompiled implement the `IUnrealDecompilable` interface from UELib. This interface defines the contract for generating UnrealScript source code from binary data.

```mermaid
classDiagram
    class IUnrealDecompilable {
        <<interface>>
        +Decompile() string
    }
    
    class UObject {
        +Name string
        +Outer UObject
        +Package UnrealPackage
    }
    
    class UStruct {
        +Children UField
        +ScriptText string
        +ByteCode byte[]
    }
    
    class UFunction {
        +FunctionFlags uint
        +OperatorPrecedence byte
        +Parameters UProperty[]
    }
    
    class UClass {
        +ClassFlags uint
        +Super UClass
        +States UState[]
        +DefaultProperties UDefaultProperty[]
    }
    
    class UState {
        +StateFlags uint
        +Functions UFunction[]
    }
    
    UObject <|-- UStruct
    UStruct <|-- UFunction
    UStruct <|-- UClass
    UStruct <|-- UState
    IUnrealDecompilable <|.. UFunction
    IUnrealDecompilable <|.. UClass
    IUnrealDecompilable <|.. UState
```

**Decompilable Object Hierarchy**

When a user selects a class node in the Package Explorer tree, the system invokes the `Decompile()` method on the underlying `UClass` object. For functions, the system decompiles each `UFunction` within the class and aggregates the output.

| Object Type | Decompilation Output | Typical Size |
|-------------|---------------------|--------------|
| `UClass` | Full class definition including properties, functions, states, defaultproperties | 100-10,000+ lines |
| `UFunction` | Function signature and bytecode-to-source body | 5-500 lines |
| `UState` | State definition with state functions and labels | 20-1,000 lines |
| `UStruct` | Struct definition with fields and optional StructCPPText | 5-100 lines |

Sources: Architecture Diagram 1, [CHANGELOG.md:275-293]() (mentions IUnrealDecompilable interface)

## Native Table Integration

Native functions are implemented in C++ rather than UnrealScript, but are callable from script. The bytecode stores only numeric indices for these functions, requiring an external mapping to produce readable output.

### NTL File Format

Native Table List (`.NTL`) files provide the mapping from numeric indices to function names. These files are game-specific and stored in the `Native Tables/` directory.

```mermaid
graph LR
    subgraph "Package Loading"
        LoadPackage["LoadPackage()<br/>UC_PackageExplorer.cs:172-268"]
        NTLPath["Native Tables/<br/>NTLPath + .NTL"]
        NTLPackage["NativesTablePackage<br/>Deserialize()"]
    end
    
    subgraph "Usage During Decompilation"
        TokenStream["Bytecode Token Stream<br/>e.g. 0x1C 0x0100"]
        NativeCall["Native Function Call Token<br/>Index=256"]
        Lookup["NTLPackage.Resolve()<br/>Index → Name"]
        Output["UnrealScript Output<br/>SomeNativeFunction()"]
    end
    
    LoadPackage --> NTLPath
    NTLPath --> NTLPackage
    NTLPackage -.-> Lookup
    TokenStream --> NativeCall
    NativeCall --> Lookup
    Lookup --> Output
```

**Native Table Resolution Flow**

The NTL loading process occurs during package initialization:

```
[UC_PackageExplorer.cs:256-263]
string ntlPath = Path.Combine(Application.StartupPath, "Native Tables",
    Program.Options.NTLPath + NativesTablePackage.Extension);
if (File.Exists(ntlPath))
{
    using var ntlFileStream = File.Open(ntlPath, FileMode.Open, FileAccess.Read, FileShare.Read);
    _UnrealPackage.NTLPackage = new NativesTablePackage();
    _UnrealPackage.NTLPackage.Deserialize(ntlFileStream);
}
```

Available NTL files in the repository:

| NTL File | Target Game/Engine | Native Function Count |
|----------|-------------------|----------------------|
| `NativesTableList_UT.NTL` | Unreal Tournament | ~400 |
| `NativesTableList_UT2004.NTL` | Unreal Tournament 2004 | ~500 |
| `NativesTableList_UT3.NTL` | Unreal Tournament 3 | ~600 |
| `NativesTableList_UDK-2011-08.NTL` | UDK (2011) | ~650 |
| `NativesTableList_UDK-2012-05.NTL` | UDK (2012) | ~670 |
| `NativesTableList_SuddenAttack2.NTL` | Sudden Attack 2 | Custom set |

Without the correct NTL file, native functions appear as numeric indices (e.g., `Native_256()`) rather than meaningful names.

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:256-263](), [UE Explorer/UEExplorer.csproj:168-209](), [UE Explorer/Native Tables/NativesTableList_SuddenAttack2.NTL:1-9]()

## Token Processing Pipeline

UnrealScript bytecode consists of a sequence of tokens representing operations, variables, and control flow. The decompiler reads this token stream and reconstructs high-level language constructs.

### Bytecode Token Structure

Each token has:
- **Opcode byte** (0x00-0xFF) identifying the operation
- **Operand bytes** containing parameters (variable indices, offsets, constants)
- **Storage size** (bytes in the package file)
- **Memory size** (bytes when loaded in the Unreal VM)

```mermaid
flowchart TD
    ByteStream["Bytecode Stream<br/>Raw bytes from UFunction.ByteCode"]
    
    ReadToken["Read Token Opcode<br/>e.g., 0x1C = EX_Context"]
    ReadOperands["Read Operands<br/>Based on token type"]
    
    CreateToken["Create Token Object<br/>e.g., ContextToken"]
    
    Decision{Token Type?}
    
    SimpleExpr["Simple Expression<br/>LocalVariable, Constant"]
    ComplexExpr["Complex Expression<br/>FunctionCall, ArrayElement"]
    ControlFlow["Control Flow<br/>Jump, Return, Switch"]
    
    Recurse["Recursively Process<br/>Nested expressions"]
    
    EmitCode["Emit UnrealScript<br/>Format with precedence"]
    
    ByteStream --> ReadToken
    ReadToken --> ReadOperands
    ReadOperands --> CreateToken
    CreateToken --> Decision
    
    Decision -->|Expression| SimpleExpr
    Decision -->|Call/Access| ComplexExpr
    Decision -->|Branch/Loop| ControlFlow
    
    ComplexExpr --> Recurse
    ControlFlow --> Recurse
    
    SimpleExpr --> EmitCode
    Recurse --> EmitCode
```

**Token Processing Flow**

### Token Categories

The decompiler handles several categories of tokens:

**Expression Tokens** evaluate to a value:
- `LocalVariable` - reads a local variable
- `InstanceVariable` - reads an instance property
- `IntConst`, `FloatConst`, `StringConst` - literal values
- `VectorConst`, `RotatorConst` - structured constants

**Operation Tokens** perform computations:
- Binary operators: `Add`, `Subtract`, `Multiply`, `Divide`
- Comparison: `LessThan`, `GreaterThan`, `Equal`, `NotEqual`
- Logical: `And`, `Or`, `Not`
- Bitwise: `BitwiseAnd`, `BitwiseOr`, `BitwiseXor`

**Control Flow Tokens** alter execution:
- `Jump` - unconditional branch (target offset)
- `JumpIfNot` - conditional branch (condition expression + target offset)
- `Return` - function return (optional return value expression)
- `Switch` - switch statement (switch expression + case offset map)
- `Case` - case label within switch

**Context Tokens** modify evaluation scope:
- `Context` - evaluates expression in context of an object (`A.B` where A is context)
- `SkipCast` - type cast operation

**Call Tokens** invoke functions:
- `VirtualFunction` - call to UnrealScript function
- `NativeFunction` - call to native (C++) function
- `FinalFunction` - call to final/static function (optimized)
- `GlobalFunction` - call to global function

Sources: Architecture Diagram 4, [CHANGELOG.md:364-370]() (token processing details)

## Decompilation Output Modes

The system provides multiple views of the decompilation process, accessible through the View menu and context actions:

```mermaid
graph TD
    UserSelection["User Selects Class/Function"]
    
    StandardView["Standard View<br/>Full UnrealScript source"]
    TokensView["Tokens View<br/>:Tokens suffix"]
    DisassembledView["Disassembled Tokens View<br/>:Tokens-Disassembled suffix"]
    ReplicationView["Replication View<br/>:Replication suffix"]
    
    StandardDecomp["IUnrealDecompilable.Decompile()<br/>Generate formatted code"]
    TokenTemplate["Apply Template<br/>struct.tokens.txt"]
    DisasmTemplate["Apply Template<br/>struct.tokens-disassembled.txt"]
    ReplicationBlock["Extract Replication Block<br/>Show replicated properties"]
    
    Display["TextEditorPanel.TextEditor<br/>Display in AvalonEdit"]
    
    UserSelection --> StandardView
    UserSelection --> TokensView
    UserSelection --> DisassembledView
    UserSelection --> ReplicationView
    
    StandardView --> StandardDecomp
    TokensView --> TokenTemplate
    DisassembledView --> DisasmTemplate
    ReplicationView --> ReplicationBlock
    
    StandardDecomp --> Display
    TokenTemplate --> Display
    DisasmTemplate --> Display
    ReplicationBlock --> Display
```

**Output Mode Selection Flow**

### View Modes

| View Mode | Trigger | Output Format | Use Case |
|-----------|---------|---------------|----------|
| **Standard** | Select class/function | Complete UnrealScript source with comments | Primary code reading and understanding |
| **Tokens** | Append `:Tokens` to search | Token-by-token breakdown with offsets | Debugging decompiler issues |
| **Tokens-Disassembled** | Append `:Tokens-Disassembled` or menu item | Assembly-like token listing | Low-level bytecode analysis |
| **Replication** | Append `:Replication` to search | Only replication statements | Network programming analysis |

### Standard Decompilation Output

Standard decompilation produces complete UnrealScript source:

```
class ExampleWeapon extends Weapon;

var() int Damage;
var() float FireRate;

replication
{
    reliable if (Role == ROLE_Authority)
        Damage, FireRate;
}

function Fire()
{
    local Vector HitLocation;
    local Actor HitActor;
    
    HitActor = Trace(HitLocation, , , , true);
    if (HitActor != None)
    {
        HitActor.TakeDamage(Damage, Instigator, HitLocation, , );
    }
}

defaultproperties
{
    Damage=50
    FireRate=0.5
}
```

### Tokens View Output

The tokens view shows the structure with memory/storage information, using the template at [Config/Templates/struct.tokens.txt]():

```
[000] EX_VirtualFunction (Memory:13, Storage:13)
    Function: Fire
    Parameters: (none)
    
    [001] EX_LocalVariable (Memory:1, Storage:1)
        Variable: HitLocation
    
    [002] EX_NativeFunction (Memory:15, Storage:15)
        Function: Trace (Index: 274)
        Parameters:
            [003] EX_LocalVariable: HitLocation
            [004] EX_Nothing
            ...
```

### Disassembled Tokens View

The disassembled view provides an assembly-like representation using [Config/Templates/struct.tokens-disassembled.txt]():

```
0x0000:  1C        EX_Context
0x0001:  00 19     InstanceVariable(0x0019)
0x0003:  16        EX_EndOfScript
0x0004:  04 00     Return
0x0006:  39        EX_Jump
0x0007:  2A 00     Target(0x002A)
```

This format shows:
- **Byte offset** in the bytecode stream
- **Hex bytes** of the token and operands
- **Token name** and decoded operands

Sources: [CHANGELOG.md:332-368]() (view tokens features), [UE Explorer/UEExplorer.csproj:219-224]() (template files), [CHANGELOG.md:364]() (token view details)

## Text Generation and Formatting

The final stage converts the parsed token tree into formatted UnrealScript text, handling indentation, precedence, and code style conventions.

### Formatting Rules

The decompiler applies several formatting rules:

**Indentation:**
- Base indentation from user settings (Options tab, customizable)
- Each nested block adds one indentation level
- Default uses tabs, configurable to spaces

**Operator Precedence:**
- Parentheses added when precedence rules require them
- Example: `(4 + 5) * 4` vs `4 + 5 * 4`
- Function operators have precedence values in `UFunction.OperatorPrecedence`

**Comment Generation:**
- Informational comments added for context
- Native function C++ names: `// Native function: UObject::execSomething`
- Archetype references: `// Archetype: PackageName.ClassName'ObjectName'`
- Decompiler version: `// Decompiled with UE Explorer`
- Copyright notice if META_DECOMPILER_VAR_COPYRIGHT exists

**String Escaping:**
- Escape sequences for `\r`, `\n`, `\t`, `\\`, `\"`
- Prior to fixes, escape characters were not displayed correctly

**DefaultProperties Formatting:**
- Structured hierarchically with subobjects
- Arrays formatted with indexed elements
- Nested properties properly indented

### Output Integration Points

Decompiled text flows to multiple destinations:

```mermaid
graph LR
    Decompiler["Decompiler.Decompile()<br/>Returns string"]
    
    TextEditor["TextEditorPanel.TextEditor<br/>AvalonEdit display"]
    Clipboard["Clipboard.SetText()<br/>Copy operation"]
    ExportFile["ExportHelpers.ExportClass()<br/>Write to .uc file"]
    
    SyntaxHL["UnrealScript.xshd<br/>Syntax highlighting"]
    Folding["FoldingManager<br/>Code folding"]
    
    Decompiler --> TextEditor
    Decompiler --> Clipboard
    Decompiler --> ExportFile
    
    SyntaxHL --> TextEditor
    Folding --> TextEditor
```

**Output Integration Points**

The TextEditor setup occurs during Package Explorer initialization:

```
[UC_PackageExplorer.cs:63-77]
var foldingManager = ICSharpCode.AvalonEdit.Folding.FoldingManager.Install(
    TextEditorPanel.TextEditor.TextArea);
var foldingStrategy = new ICSharpCode.AvalonEdit.Folding.XmlFoldingStrategy();
foldingStrategy.UpdateFoldings(foldingManager, TextEditorPanel.TextEditor.Document);

var langPath = Path.Combine(Application.StartupPath, "Config", "UnrealScript.xshd");
if (File.Exists(langPath))
{
    using (var stream = new System.Xml.XmlTextReader(langPath))
    {
        TextEditorPanel.TextEditor.SyntaxHighlighting = 
            ICSharpCode.AvalonEdit.Highlighting.Xshd.HighlightingLoader.Load(
                stream, ICSharpCode.AvalonEdit.Highlighting.HighlightingManager.Instance);
    }
}
```

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:63-77](), [CHANGELOG.md:426-430]() (formatting improvements), [CHANGELOG.md:204-210]() (decompilation output changes)

## Error Handling and Degraded Modes

When decompilation encounters errors, the system employs fallback strategies to provide partial output rather than complete failure:

**Token Deserialization Errors:**
- If a token cannot be parsed, marked with `/* ERROR: ... */` comment
- Remaining tokens continue processing when possible
- Object state flagged with `ObjectState.Errorlized`

**Missing Native Functions:**
- Without NTL file: `Native_<index>()` placeholder
- With incorrect NTL: wrong function name (silent error)
- User must select correct NTL in Options

**Incomplete Support:**
- Unsupported token types: `/* UNSUPPORTED TOKEN: <name> */`
- Custom property types: decompile as raw hex if structure unknown
- Game-specific extensions may not decompile fully

**Visual Indicators:**
- Error nodes appear in red in the class tree view
- Node tooltips show error messages
- ToolTip: `"Node deserialization failed: <exception message>"`

```
[UC_PackageExplorer.cs:646-649, 800-803]
if (obj.DeserializationState.HasFlag(UObject.ObjectState.Errorlized))
{
    node.ForeColor = Color.Red;
}
```

When critical errors prevent decompilation entirely, the user can:
1. View the object's buffer in Hex Viewer (Ctrl+H)
2. Inspect the raw tables (Exports/Imports tabs)
3. Check package metadata for version/build information

Sources: [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:646-657](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:800-803](), [CHANGELOG.md:34-38]() (decompilation fixes)

---

# Page: Search and Navigation

# Search and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.resx)

</details>



This document describes the search and navigation features within the Package Explorer component. These features allow users to locate objects, classes, and text content within loaded Unreal packages, and navigate through viewing history.

For information about the Package Explorer UI components, see [User Interface Components](#4.2). For decompilation features, see [Decompilation System](#4.3).

---

## Overview of Search Capabilities

The Package Explorer provides multiple search mechanisms tailored to different user needs:

| Search Type | Scope | Input Location | Shortcut Key |
|------------|-------|----------------|--------------|
| **Search by Object Group** | All package objects | Toolbar (left panel) | None |
| **Find in Document** | Current text display | Toolbar (right panel) | Ctrl+F |
| **Find in Classes** | Classes tree nodes | Menu item | Ctrl+Shift+F |
| **Find Next** | Current document | Menu item | F3 |
| **Filter Classes** | Classes tree | TextBox above tree | None |
| **Filter Content** | Content tree | TextBox above tree | None |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:38-53](), [UE Explorer/UI/Tabs/UC_PackageExplorer.resx:246-256]()

---

## Search by Object Group

### Purpose and Functionality

The Search by Object Group feature searches for objects by their class type (group) across the entire package. This is the primary method for locating specific object types within a loaded package.

```mermaid
flowchart TB
    SearchObjectTextBox["SearchObjectTextBox<br/>(ToolStripTextBox)"]
    SearchByObjectGroupButton["SearchByObjectGroupButton<br/>(ToolStripButton)"]
    DoSearchObjectByGroup["DoSearchObjectByGroup()<br/>Line 1322"]
    
    SearchObjectTextBox -->|User enters text| DoSearchObjectByGroup
    SearchByObjectGroupButton -->|Click triggers| DoSearchObjectByGroup
    
    DoSearchObjectByGroup --> GetGroupList["GetGroupList()<br/>Extract unique class names"]
    GetGroupList --> Dialog["SearchDialog Form<br/>Shows matching groups"]
    
    Dialog --> UserSelection{User selects group}
    UserSelection -->|Select group| SwitchToGroup["DoSwitchToGroup()<br/>Line 1286"]
    UserSelection -->|Cancel| End[End]
    
    SwitchToGroup --> LoadTablesTab["Switch to Tables tab"]
    LoadTablesTab --> LoadExportsTab["Switch to Exports sub-tab"]
    LoadExportsTab --> PopulateTree["CreateExportsList()<br/>Populate exports tree"]
    PopulateTree --> FilterNodes["Filter nodes by group"]
    FilterNodes --> SelectNode["Select first matching node"]
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1322-1384](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1286-1320]()

### Implementation Details

The search is implemented through several key methods:

**DoSearchObjectByGroup(string filter)** [UC_PackageExplorer.cs:1322-1384]()
- Collects all unique object groups (class names) from exports
- Filters groups based on input string
- Displays matches in `SearchDialog` for user selection
- Calls `DoSwitchToGroup()` with selected group name

**DoSwitchToGroup(string group)** [UC_PackageExplorer.cs:1286-1320]()
- Switches to the Tables tab and Exports sub-tab
- Lazily creates the exports tree if not yet populated
- Iterates through tree nodes to find matching group
- Expands and selects the first matching node

**GetGroupList(IEnumerable<UExportTableItem> exports)** [UC_PackageExplorer.cs:1355-1367]()
- Iterates through export table items
- Extracts `ClassName` property from each export
- Returns list of unique class names (groups)

The search text is persisted in `XMLSettings.State` [UC_PackageExplorer.cs:512-519]():
```csharp
SearchObjectTextBox.Text = _State.SearchObjectValue;
SearchObjectTextBox.TextChanged += (e, sender) =>
{
    _State.SearchObjectValue = SearchObjectTextBox.Text;
    _State.Update();
};
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1322-1384](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1286-1320](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:512-519]()

---

## Find in Classes

### Dialog-Based Class Search

The Find in Classes feature opens a specialized dialog that searches for classes by name pattern and allows filtering by various criteria.

```mermaid
flowchart LR
    findInClassesToolStripMenuItem["findInClassesToolStripMenuItem<br/>Menu Item"]
    DoFindInClassesDialog["DoFindInClassesDialog()<br/>Line 1386"]
    FindDialog["ClassFindDialog<br/>Shows search interface"]
    
    findInClassesToolStripMenuItem -->|Click| DoFindInClassesDialog
    DoFindInClassesDialog --> FindDialog
    
    FindDialog --> SearchCriteria["User specifies:<br/>- Class name pattern<br/>- Case sensitivity<br/>- Search scope"]
    SearchCriteria --> IterateClasses["Iterate _ClassesList"]
    IterateClasses --> MatchingNodes["Collect matching nodes"]
    MatchingNodes --> SelectFirst["Select first match<br/>in TreeView_Classes"]
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1386-1448]()

### Implementation

The `DoFindInClassesDialog()` method [UC_PackageExplorer.cs:1386-1448]() performs the following:

1. **Initialization**: Creates `ClassFindDialog` and sets callback for results
2. **Dialog Display**: Shows modal dialog with search options
3. **Search Execution**: When user clicks "Find":
   - Iterates through `_ClassesList` (List<UClass>)
   - Compares class names against search pattern
   - Applies filters (case sensitivity, abstract classes, etc.)
4. **Result Handling**: 
   - Collects matching `ObjectNode` instances
   - Selects first match in `TreeView_Classes`
   - Expands parent nodes to make selection visible

The search results are processed through `ClassFindDialog.OnFindRequested` callback, which provides:
- Search text pattern
- Case sensitivity option
- Whether to include abstract classes
- Match mode (contains, starts with, exact)

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1386-1448]()

---

## Find in Document

### Text Search Within Decompiled Output

Find in Document searches for text within the currently displayed decompiled UnrealScript code or other text content shown in the `TextEditorPanel`.

```mermaid
flowchart TB
    SearchBox["SearchBox<br/>(ToolStripTextBox)"]
    FindButton["FindButton<br/>(ToolStripButton)"]
    findInDocumentToolStripMenuItem["findInDocumentToolStripMenuItem<br/>(Menu Item)"]
    
    SearchBox -->|Text input| DoFindDocument
    FindButton -->|Click trigger| DoFindDocument
    findInDocumentToolStripMenuItem -->|Ctrl+F| DoFindDocument
    
    DoFindDocument["DoFindDocument()<br/>Line 1450"]
    DoFindDocument --> GetSearchText["Get text from SearchBox"]
    GetSearchText --> CheckEmpty{Text empty?}
    CheckEmpty -->|Yes| ShowError["Show 'enter text' error"]
    CheckEmpty -->|No| PerformSearch
    
    PerformSearch["SearchPanel.SearchPattern<br/>= SearchBox.Text"]
    PerformSearch --> OpenPanel["SearchPanel.Open()"]
    OpenPanel --> HighlightFirst["Highlight first match<br/>in TextEditor"]
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1450-1472]()

### Integration with AvalonEdit

The search functionality integrates with the AvalonEdit WPF text editor component through the `TextEditorPanel.SearchPanel` property:

**DoFindDocument()** [UC_PackageExplorer.cs:1450-1472]()
```csharp
private void DoFindDocument()
{
    if (string.IsNullOrEmpty(SearchBox.Text))
    {
        MessageBox.Show(Resources.FIND_ENTERTEXT);
        return;
    }
    
    TextEditorPanel.SearchPanel.SearchPattern = SearchBox.Text;
    TextEditorPanel.SearchPanel.Open();
}
```

The `SearchPanel` is a built-in AvalonEdit component that provides:
- Incremental search highlighting
- Next/Previous navigation within results
- Case-sensitive and regex search options
- Visual indicators for current match

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1450-1472]()

---

## Find Next

The Find Next feature continues searching forward in the document from the current position, finding the next occurrence of the search pattern.

**DoFindNext()** [UC_PackageExplorer.cs:1474-1487]()
```csharp
private void DoFindNext()
{
    if (TextEditorPanel.SearchPanel.IsClosed)
    {
        DoFindDocument();
    }
    else
    {
        TextEditorPanel.SearchPanel.FindNext();
    }
}
```

- If search panel is closed, opens it by calling `DoFindDocument()`
- If search panel is open, advances to next match via `FindNext()`
- Triggered by F3 shortcut key [UC_PackageExplorer.cs:49]()
- Also accessible via menu item `findNextToolStripMenuItem`

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1474-1487](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:49]()

---

## Context Menu Search Options

### Right-Click Search Integration

The text editor context menu provides quick access to multiple search operations based on the current text selection.

```mermaid
flowchart TB
    TextSelection["User selects text in editor"]
    RightClick["Right-click triggers<br/>ContextMenuOpening"]
    ContextMenu_ContextMenuOpening["ContextMenu_ContextMenuOpening<br/>Line 104"]
    
    TextSelection --> RightClick
    RightClick --> ContextMenu_ContextMenuOpening
    
    ContextMenu_ContextMenuOpening --> CheckSelection{Selection<br/>empty?}
    CheckSelection -->|Yes| HideItems["Hide all search items"]
    CheckSelection -->|No| CheckNewline
    
    CheckNewline{Contains<br/>newline?}
    CheckNewline -->|Yes| HideWiki["Hide searchWiki item"]
    CheckNewline -->|No| ShowAll["Show all search items"]
    
    ShowAll --> searchWiki["searchWiki:<br/>Search in Unreal Wiki"]
    ShowAll --> searchDocument["searchDocument:<br/>Find in Document"]
    ShowAll --> searchPackage["searchPackage:<br/>Find in Classes"]
    ShowAll --> searchObject["searchObject:<br/>Search as Object"]
    
    searchWiki -->|Click| SearchWiki_Click["SearchWiki_Click<br/>Line 130"]
    searchDocument -->|Click| SearchDocument_Click["SearchDocument_Click<br/>Line 135"]
    searchPackage -->|Click| SearchClasses_Click["SearchClasses_Click<br/>Line 141"]
    searchObject -->|Click| SearchObject_Click["SearchObject_Click<br/>Line 147"]
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:104-151]()

### Context Menu Items

The context menu items are WPF `MenuItem` controls within the `TextEditorPanel`:

**searchWiki** [UC_PackageExplorer.cs:79, 130-133]()
- Opens browser to Unreal Wiki search with selected text
- URL format: `Resources.URL_UnrealWikiSearch` with selected text as parameter
- Hidden if selection contains newlines (multi-line selections)

**searchDocument** [UC_PackageExplorer.cs:80, 135-139]()
- Sets `SearchBox.Text` to selected text
- Triggers `FindButton.PerformClick()` to execute document search

**searchPackage** [UC_PackageExplorer.cs:81, 141-145]()
- Sets `SearchBox.Text` to selected text  
- Triggers `findInClassesToolStripMenuItem.PerformClick()` to open Find in Classes dialog

**searchObject** [UC_PackageExplorer.cs:82, 147-150]()
- Calls `DoSearchObjectByGroup(GetSelection())` directly
- Searches for objects matching selected text as group name

All menu items retrieve the selection via `GetSelection()` [UC_PackageExplorer.cs:99-102]():
```csharp
string GetSelection()
{
    return TextEditorPanel.TextEditor.TextArea.Selection.GetText();
}
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:79-151]()

---

## Tree View Filtering

### Real-Time Filter for Classes and Content

Both the Classes and Content tree views provide real-time filtering through text boxes positioned above each tree.

```mermaid
flowchart TB
    subgraph "Classes Tree Filtering"
        classesFilterTextBox["classesFilterTextBox<br/>Line 543"]
        classesFilterTextBox_TextChanged["classesFilterTextBox_TextChanged<br/>Line 1557"]
        TreeView_Classes["TreeView_Classes"]
        
        classesFilterTextBox -->|TextChanged event| classesFilterTextBox_TextChanged
        classesFilterTextBox_TextChanged --> FilterClassesNodes["Filter nodes by name"]
        FilterClassesNodes --> UpdateClassesVisibility["Show/hide nodes"]
        UpdateClassesVisibility --> TreeView_Classes
    end
    
    subgraph "Content Tree Filtering"
        contentFilterTextBox["contentFilterTextBox<br/>Line 558"]
        contentFilterTextBox_TextChanged["contentFilterTextBox_TextChanged<br/>Line 1606"]
        TreeView_Content["TreeView_Content"]
        
        contentFilterTextBox -->|TextChanged event| contentFilterTextBox_TextChanged
        contentFilterTextBox_TextChanged --> FilterContentNodes["Filter nodes by name"]
        FilterContentNodes --> UpdateContentVisibility["Show/hide nodes"]
        UpdateContentVisibility --> TreeView_Content
    end
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1557-1653]()

### Classes Filter Implementation

**classesFilterTextBox_TextChanged** [UC_PackageExplorer.cs:1557-1604]()

The filter operates in two modes based on `checkBoxDeepFiltering` state:

**Standard Mode** (Deep Filtering OFF):
- Iterates only through root nodes of `TreeView_Classes`
- Compares filter text against node text (case-insensitive)
- Shows/hides entire branches based on root node match
- Fast performance for large trees

**Deep Filtering Mode** (Deep Filtering ON):
- Recursively traverses entire tree structure
- Checks every child node at all levels
- Shows branch if any descendant matches filter
- More thorough but slower for large hierarchies

Both modes call helper method `FilterNode(TreeNode node, string filter, bool deepFiltering)` [UC_PackageExplorer.cs:1655-1699]():
```csharp
private bool FilterNode(TreeNode node, string filter, bool deepFiltering)
{
    if (node.Text.IndexOf(filter, StringComparison.OrdinalIgnoreCase) >= 0)
    {
        node.BackColor = Color.Yellow; // Highlight matching nodes
        return true;
    }
    
    if (deepFiltering)
    {
        // Check children recursively
        bool hasMatchingChild = false;
        foreach (TreeNode child in node.Nodes)
        {
            if (FilterNode(child, filter, true))
                hasMatchingChild = true;
        }
        return hasMatchingChild;
    }
    
    return false;
}
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1557-1699]()

### Content Filter Implementation

**contentFilterTextBox_TextChanged** [UC_PackageExplorer.cs:1606-1653]()

Similar to classes filtering, but operates on `TreeView_Content`:
- Always performs shallow filtering (root nodes only)
- Uses `IndexOf` for case-insensitive substring matching
- Does not highlight matches (only shows/hides)
- Optimized for content tree which is typically less hierarchical

The content tree represents export objects organized by outer hierarchy, so filtering by name helps locate specific assets, textures, sounds, or other content objects within the package.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1606-1653]()

---

## Navigation History

### Forward and Backward Navigation

The Package Explorer maintains a navigation history allowing users to move backward and forward through previously viewed objects, similar to a web browser.

```mermaid
flowchart LR
    subgraph "History State"
        _HistoryList["_HistoryList<br/>List&lt;TreeNode&gt;<br/>Line 1489"]
        _CurrentHistoryIndex["_CurrentHistoryIndex<br/>int<br/>Line 1490"]
    end
    
    subgraph "Navigation Controls"
        PrevButton["PrevButton<br/>(ToolStripDropDownButton)"]
        NextButton["NextButton<br/>(ToolStripButton)"]
    end
    
    subgraph "History Operations"
        AddHistory["AddHistory(TreeNode)<br/>Line 1499"]
        PrevButton_Click["PrevButton_ButtonClick<br/>Line 1513"]
        NextButton_Click["NextButton_Click<br/>Line 1527"]
    end
    
    PrevButton -->|Click| PrevButton_Click
    NextButton -->|Click| NextButton_Click
    
    PrevButton_Click --> DecrementIndex["_CurrentHistoryIndex--"]
    NextButton_Click --> IncrementIndex["_CurrentHistoryIndex++"]
    
    DecrementIndex --> LoadNode["Load node from history"]
    IncrementIndex --> LoadNode
    
    AddHistory --> UpdateList["Add to _HistoryList"]
    UpdateList --> UpdateButtons["Enable/disable buttons"]
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1489-1555]()

### History Management

The navigation history is maintained through several components:

**State Variables** [UC_PackageExplorer.cs:1489-1490]()
```csharp
private List<TreeNode> _HistoryList = new List<TreeNode>();
private int _CurrentHistoryIndex = -1;
```

**AddHistory(TreeNode node)** [UC_PackageExplorer.cs:1499-1511]()
- Adds node to history when user selects a new object
- Truncates forward history if navigating from middle of list
- Increments `_CurrentHistoryIndex`
- Updates button enabled states

**PrevButton_ButtonClick** [UC_PackageExplorer.cs:1513-1525]()
- Decrements `_CurrentHistoryIndex`
- Retrieves node from `_HistoryList[_CurrentHistoryIndex]`
- Selects node in appropriate tree view
- Updates button states (disables Prev if at start)

**NextButton_Click** [UC_PackageExplorer.cs:1527-1539]()
- Increments `_CurrentHistoryIndex`
- Retrieves node from `_HistoryList[_CurrentHistoryIndex]`
- Selects node in appropriate tree view
- Updates button states (disables Next if at end)

**UpdateNavigationButtons()** [UC_PackageExplorer.cs:1541-1555]()
- Called after each navigation operation
- Enables PrevButton if `_CurrentHistoryIndex > 0`
- Enables NextButton if `_CurrentHistoryIndex < _HistoryList.Count - 1`
- Sets tooltips showing previous/next object names

### Integration with Tree Views

History is recorded when user selects nodes in:
- `TreeView_Classes` (Classes tab)
- `TreeView_Content` (Content tab)
- `TreeView_Exports` (Tables > Exports tab)

Selection event handlers call `AddHistory()` with the selected node, enabling users to retrace their exploration path through the package structure.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1489-1555]()

---

## Recent Items Dropdown

The `recentToolStripDropDownButton` provides quick access to recently viewed objects within the current package session.

**Implementation** [UC_PackageExplorer.cs:1557-1588]()
- Dropdown menu populated with recent selections
- Limited to last N items (typically 10-20)
- Each menu item shows object name
- Clicking item navigates to that object
- List cleared when package is reloaded

Unlike navigation history which maintains position index for forward/back traversal, the recent items list provides direct access to frequently viewed objects without requiring sequential navigation.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1557-1588]()

---

## Keyboard Shortcuts Summary

| Shortcut | Action | Method | Menu Item |
|----------|--------|--------|-----------|
| **Ctrl+F** | Find in Document | DoFindDocument() | findInDocumentToolStripMenuItem |
| **F3** | Find Next | DoFindNext() | findNextToolStripMenuItem |
| **Ctrl+Shift+F** | Find in Classes | DoFindInClassesDialog() | findInClassesToolStripMenuItem |
| **Ctrl+B** | View Buffer | (opens HexViewer) | viewBufferToolStripMenuItem |

Shortcuts are loaded from resources at initialization [UC_PackageExplorer.cs:43-52]():
```csharp
var resources = new ComponentResourceManager(typeof(UC_PackageExplorer));
_FindNextShortcutKeys = (Keys)resources.GetObject("findNextToolStripMenuItem.ShortcutKeys");
_ViewBufferShortcutKeys = (Keys)resources.GetObject("viewBufferToolStripMenuItem.ShortcutKeys");
_FindInClassesShortcutKeys = (Keys)resources.GetObject("findInClassesToolStripMenuItem.ShortcutKeys");
_FindInDocumentShortcutKeys = (Keys)resources.GetObject("findInDocumentToolStripMenuItem.ShortcutKeys");
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:43-52](), [UE Explorer/UI/Tabs/UC_PackageExplorer.resx:246-256]()

---

# Page: Export Features

# Export Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/ExportHelpers.cs](UE Explorer/ExportHelpers.cs)
- [UE Explorer/Properties/UserHistory.Designer.cs](UE Explorer/Properties/UserHistory.Designer.cs)
- [UE Explorer/UI/Nodes/TableNodes.cs](UE Explorer/UI/Nodes/TableNodes.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.resx)

</details>



This document describes the export functionality in UE Explorer, which allows users to save decompiled UnrealScript classes and raw script bytecode to disk. The export system provides both single-file and batch export operations, generating `.uc` (UnrealScript) and `.upkg` (package flags) files in an organized directory structure.

For information about the decompilation process that generates the exported code, see [Decompilation System](#4.3). For details about the Package Explorer UI that hosts export commands, see [User Interface Components](#4.2).

## Overview

The export system consists of three primary components:

1. **UI Integration**: Export commands in `UC_PackageExplorer` that trigger export operations
2. **Export Logic**: Static helper methods in `ExportHelpers` that manage file creation and directory structure
3. **Decompilation Pipeline**: Integration with UELib's `IUnrealDecompilable` interface to generate source code

```mermaid
flowchart TD
    subgraph "UC_PackageExplorer UI"
        ExportMenu["Export Menu\n(Exporting dropdown)"]
        ExportButton["Export Button\n(ToolStripButton1)"]
        ExportDecompiled["Export &Classes\nmenuitem"]
        ExportScripts["Export &Scripts\nmenuitem"]
    end
    
    subgraph "Event Handlers"
        OnExportClasses["_OnExportClassesClick"]
        OnExportScripts["_OnExportScriptsClick"]
        DoExport["DoExportPackageClasses"]
        ToolStripButton1Click["ToolStripButton1_Click"]
    end
    
    subgraph "ExportHelpers"
        InitDir["InitializeExportDirectory"]
        ExportClasses["ExportPackageClasses"]
        CreateUPKG["CreateUPKGFile"]
    end
    
    subgraph "UELib"
        Decompile["UClass.Decompile()"]
        ScriptText["UClass.ScriptText.Decompile()"]
    end
    
    subgraph "File System"
        ClassDir["Exported/{PackageName}/Classes/"]
        UCFiles[".uc files"]
        UPKGFile[".upkg file"]
    end
    
    ExportDecompiled --> OnExportClasses
    ExportScripts --> OnExportScripts
    ExportButton --> ToolStripButton1Click
    
    OnExportClasses --> DoExport
    OnExportScripts --> DoExport
    
    DoExport --> ExportClasses
    ToolStripButton1Click --> UCFiles
    
    ExportClasses --> InitDir
    ExportClasses --> Decompile
    ExportClasses --> ScriptText
    ExportClasses --> CreateUPKG
    
    InitDir --> ClassDir
    CreateUPKG --> UPKGFile
    Decompile --> UCFiles
    ScriptText --> UCFiles
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:423-960](), [UE Explorer/ExportHelpers.cs:1-87]()

## Export Menu Commands

The Package Explorer provides two batch export commands accessible via the "Exporting" dropdown menu in the Tools section:

| Menu Item | Shortcut | Function | Code Reference |
|-----------|----------|----------|----------------|
| Export &Classes | None | Exports all classes with full decompilation including properties, functions, and states | [UC_PackageExplorer.cs:507]() |
| Export &Scripts | None | Exports only script bytecode (functions) without class structure | [UC_PackageExplorer.cs:508]() |

Both commands are disabled when the package contains no classes. The menu items are enabled during UI initialization in `InitializeUI()` when `_ClassesList` is populated.

```mermaid
graph LR
    subgraph "Menu Registration"
        InitUI["InitializeUI()"]
        ValidateTabs["ValidateTabs()"]
    end
    
    subgraph "Menu Items"
        ExportDecompiled["exportDecompiledClassesToolStripMenuItem"]
        ExportScripts["exportScriptClassesToolStripMenuItem"]
    end
    
    subgraph "Enable Logic"
        CheckClasses{"_ClassesList\n!= null &&\nCount > 0?"}
    end
    
    InitUI --> ValidateTabs
    ValidateTabs --> CheckClasses
    CheckClasses -->|Yes| ExportDecompiled
    CheckClasses -->|Yes| ExportScripts
    CheckClasses -->|No| Disabled["Menu items\ndisabled"]
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:504-548]()

## Export Directory Structure

All exports are written to a standardized directory structure under the application data directory:

```
{AppData}/UE Explorer/Exported/
└── {PackageName}/
    ├── Classes/
    │   ├── ClassName1.uc
    │   ├── ClassName2.uc
    │   └── ...
    └── {PackageName}.upkg
```

The directory structure is created by `ExportHelpers.InitializeExportDirectory()`:

| Constant/Path | Value | Purpose |
|---------------|-------|---------|
| `ExportedDir` | `"Exported"` | Root export directory name |
| `ClassesDir` | `"Classes"` | Subdirectory for class files |
| `PackageExportPath` | `{AppData}/Exported` | Base path for all exports |
| Package export path | `{PackageExportPath}/{PackageName}` | Per-package directory |
| Classes path | `{PackageExportPath}/{PackageName}/Classes` | Directory containing `.uc` files |

If the export directory already exists, all existing files in the directory are deleted before export begins to ensure a clean export.

**Sources:** [UE Explorer/ExportHelpers.cs:14-33]()

## Single File Export

Users can export the currently displayed class or object using the Export button on the content toolbar. This triggers `ToolStripButton1_Click`:

```mermaid
sequenceDiagram
    participant User
    participant ExportButton as "ToolStripButton1"
    participant SaveDialog as "SaveFileDialog"
    participant FileSystem as "File.WriteAllText"
    participant TextEditor as "TextEditorPanel.TextEditor"
    
    User->>ExportButton: Click export button
    ExportButton->>SaveDialog: ShowDialog()
    activate SaveDialog
    Note over SaveDialog: DefaultExt: "uc"<br/>FileName: {ObjectName}.uc
    SaveDialog-->>ExportButton: DialogResult.OK
    deactivate SaveDialog
    ExportButton->>TextEditor: Get .Text property
    TextEditor-->>ExportButton: Current decompiled text
    ExportButton->>FileSystem: WriteAllText(path, text)
    FileSystem-->>User: File saved
```

The export operation:
1. Opens a `SaveFileDialog` with default extension `.uc`
2. Pre-fills the filename with the current object name from `Label_ObjectName.Text`
3. Writes the current content of `TextEditorPanel.TextEditor.Text` directly to the selected file
4. No decompilation occurs - the displayed text is exported as-is

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:423-438]()

## Batch Export Workflow

Batch export is initiated through the `DoExportPackageClasses()` method, which delegates to the extension method `UnrealPackage.ExportPackageClasses()` defined in `ExportHelpers`:

```mermaid
flowchart TD
    Start["User clicks\nExport Classes/Scripts"] --> Handler["Event handler\n_OnExportClassesClick\nor _OnExportScriptsClick"]
    Handler --> DoExport["DoExportPackageClasses\n(exportScripts = true/false)"]
    DoExport --> ExportPackageClasses["ExportHelpers.\nExportPackageClasses"]
    
    subgraph "ExportPackageClasses Process"
        LoadConfig["Program.LoadConfig()"]
        InitDir["InitializeExportDirectory()"]
        LoadNTL["Load Native Table\n(NTLPackage)"]
        IterateClasses["Iterate package.Objects\nwhere o is UClass"]
        
        subgraph "Per-Class Processing"
            CheckScriptText{"exportScripts &&\nScriptText != null?"}
            DecompileScript["ScriptText.Decompile()"]
            DecompileFull["UClass.Decompile()"]
            WriteFile["File.WriteAllText\n({ClassName}.uc)"]
        end
        
        CreateUPKG["CreateUPKGFile()"]
    end
    
    Result["Show dialog:\nExported to path"]
    OpenFolder{"User clicks Yes?"}
    Process["Process.Start\n(exportPath)"]
    
    ExportPackageClasses --> LoadConfig
    LoadConfig --> InitDir
    InitDir --> LoadNTL
    LoadNTL --> IterateClasses
    IterateClasses --> CheckScriptText
    CheckScriptText -->|Yes| DecompileScript
    CheckScriptText -->|No| DecompileFull
    DecompileScript --> WriteFile
    DecompileFull --> WriteFile
    WriteFile --> IterateClasses
    IterateClasses -->|Done| CreateUPKG
    CreateUPKG --> Result
    Result --> OpenFolder
    OpenFolder -->|Yes| Process
    OpenFolder -->|No| End["End"]
    Process --> End
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:934-960](), [UE Explorer/ExportHelpers.cs:50-84]()

### Export Process Steps

The `ExportPackageClasses()` method performs the following operations in order:

1. **Configuration Loading**: Calls `Program.LoadConfig()` to ensure settings are current
2. **Directory Initialization**: Creates export directory structure via `InitializeExportDirectory()`
3. **Native Table Loading**: Loads the appropriate `.NTL` file based on `Program.Options.NTLPath` for native function resolution
4. **Class Iteration**: Iterates all objects in `package.Objects` where `o is UClass && o.ExportTable != null`
5. **Decompilation**: For each class:
   - If `exportScripts == true` and `uClass.ScriptText != null`: calls `ScriptText.Decompile()`
   - Otherwise: calls `uClass.Decompile()` for full class decompilation
6. **File Writing**: Writes decompiled text to `{ClassesPath}/{ClassName}.uc` using `UnrealEncoding.ANSI`
7. **Flag File Creation**: Calls `CreateUPKGFile()` to write package flags
8. **User Notification**: Displays success message with option to open export folder

**Sources:** [UE Explorer/ExportHelpers.cs:50-84]()

### Error Handling

Export operations include basic error handling at the per-class level:

```csharp
// From ExportHelpers.cs:76-80
catch( Exception e )
{
    Console.WriteLine( "Couldn't decompile object " + uClass + "\r\n" + e );
}
```

Errors during individual class decompilation are logged to console but do not halt the batch export process. The export continues with the next class.

**Sources:** [UE Explorer/ExportHelpers.cs:76-80]()

## Package Flags File Format

The `.upkg` file contains package-level flags in INI format, created by `CreateUPKGFile()`:

```ini
[Flags]
AllowDownload=True
ClientOptional=False
ServerSideOnly=False
```

The file is generated from `PackageSummary.PackageFlags` and includes three specific flags:

| Flag | Type | Description |
|------|------|-------------|
| `AllowDownload` | `PackageFlag` | Whether clients can download this package from server |
| `ClientOptional` | `PackageFlag` | Whether package is optional for clients |
| `ServerSideOnly` | `PackageFlag` | Whether package exists only on server |

The file is written to `{exportPath}/{PackageName}.upkg` where `exportPath` is the package's export directory.

**Sources:** [UE Explorer/ExportHelpers.cs:35-48]()

## Integration with Decompilation System

The export system relies on UELib's decompilation interfaces. Classes must implement `IUnrealDecompilable` to be exportable:

```mermaid
classDiagram
    class IUnrealDecompilable {
        <<interface>>
        +Decompile() string
    }
    
    class UClass {
        +Decompile() string
        +ScriptText UTextBuffer
    }
    
    class UTextBuffer {
        +Decompile() string
    }
    
    class UTableNode {
        <<abstract>>
        +Object IUnrealDecompilable
        +Decompile() string
    }
    
    class UExportNode {
        +Table UExportTableItem
        +Decompile() string
    }
    
    class ExportHelpers {
        <<static>>
        +ExportPackageClasses(UnrealPackage, bool) string
        +InitializeExportDirectory(UnrealPackage) string
        +CreateUPKGFile(UnrealPackage, string) void
    }
    
    IUnrealDecompilable <|.. UClass : implements
    UClass *-- UTextBuffer : contains
    UTableNode <|-- UExportNode : extends
    UTableNode --> IUnrealDecompilable : uses
    ExportHelpers --> UClass : calls Decompile()
```

**Sources:** [UE Explorer/UI/Nodes/TableNodes.cs:9-20](), [UE Explorer/ExportHelpers.cs:63-81]()

### Decompilation Modes

The export system supports two decompilation modes:

1. **Full Decompilation** (`exportScripts = false`):
   - Calls `UClass.Decompile()`
   - Generates complete class declaration including:
     - Class modifiers and extends clause
     - All properties (variables)
     - All functions with implementations
     - All states
     - Default properties block

2. **Script-Only Decompilation** (`exportScripts = true`):
   - Calls `UClass.ScriptText.Decompile()` if available
   - Generates only executable code:
     - Function implementations
     - State code
   - Excludes class structure and property declarations
   - Falls back to full decompilation if `ScriptText` is null

**Sources:** [UE Explorer/ExportHelpers.cs:67-69]()

## Native Table Integration

Before decompilation, the export process ensures the appropriate Native Table List (`.NTL`) file is loaded. This is critical for correct decompilation of native function calls:

```mermaid
sequenceDiagram
    participant Export as "ExportPackageClasses"
    participant Config as "Program.Options"
    participant FileSystem as "File.Open"
    participant Package as "UnrealPackage"
    participant NTL as "NativesTablePackage"
    
    Export->>Config: Get NTLPath
    Config-->>Export: Path string
    Export->>FileSystem: Open "{NTLPath}.NTL"
    FileSystem-->>Export: Stream
    Export->>NTL: new NativesTablePackage()
    Export->>NTL: Deserialize(stream)
    NTL-->>Export: NTL loaded
    Export->>Package: Set NTLPackage property
    Note over Package: NTL now available<br/>for decompilation
```

The NTL file is loaded from `Native Tables/{NTLPath}.NTL` where `NTLPath` comes from user settings. Without the correct NTL file, native function calls will decompile incorrectly with wrong function names.

**Sources:** [UE Explorer/ExportHelpers.cs:55-61]()

## Export Output Encoding

All exported `.uc` files use ANSI encoding (`UnrealEncoding.ANSI`) to maintain compatibility with Unreal Engine's native file format expectations. This encoding is specified in the `File.WriteAllText()` call:

```csharp
File.WriteAllText(
    Path.Combine( exportPath, uClass.Name ) + UnrealExtensions.UnrealCodeExt,
    exportContent,
    UnrealEncoding.ANSI  // ANSI encoding for compatibility
);
```

**Sources:** [UE Explorer/ExportHelpers.cs:71-75]()

## File Cleanup Behavior

The `InitializeExportDirectory()` method includes cleanup logic that deletes all existing files in the package export directory before creating new exports:

```csharp
if( Directory.Exists( exportPath ) )
{
    var files = Directory.GetFiles( exportPath );
    foreach( var file in files )
    {
        File.Delete( exportPath + file );
    }
}
```

This ensures:
- No orphaned files from previous exports
- Clean export directory for each operation
- However, subdirectories (like `Classes/`) are preserved
- Only files in the root package directory are deleted

**Sources:** [UE Explorer/ExportHelpers.cs:22-29]()

---

# Page: Hex Viewer System

# Hex Viewer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Forms/HexViewerControl.Designer.cs](UE Explorer/UI/Forms/HexViewerControl.Designer.cs)
- [UE Explorer/UI/Forms/HexViewerControl.cs](UE Explorer/UI/Forms/HexViewerControl.cs)
- [UE Explorer/UI/Forms/HexViewerControl.nl.resx](UE Explorer/UI/Forms/HexViewerControl.nl.resx)
- [UE Explorer/UI/Forms/HexViewerControl.resx](UE Explorer/UI/Forms/HexViewerControl.resx)
- [UE Explorer/UI/Forms/HexViewerFAQ.Designer.cs](UE Explorer/UI/Forms/HexViewerFAQ.Designer.cs)
- [UE Explorer/UI/Forms/HexViewerFAQ.nl.resx](UE Explorer/UI/Forms/HexViewerFAQ.nl.resx)
- [UE Explorer/UI/Forms/HexViewerFAQ.resx](UE Explorer/UI/Forms/HexViewerFAQ.resx)
- [UE Explorer/UI/Forms/HexViewerForm.Designer.cs](UE Explorer/UI/Forms/HexViewerForm.Designer.cs)
- [UE Explorer/UI/Forms/HexViewerForm.cs](UE Explorer/UI/Forms/HexViewerForm.cs)
- [UE Explorer/UI/Forms/HexViewerForm.nl.resx](UE Explorer/UI/Forms/HexViewerForm.nl.resx)
- [UE Explorer/UI/Forms/HexViewerForm.resx](UE Explorer/UI/Forms/HexViewerForm.resx)
- [UE Explorer/UI/Forms/HexViewerPanel.cs](UE Explorer/UI/Forms/HexViewerPanel.cs)

</details>



**Purpose**: This document describes the binary data inspection and editing subsystem of UE Explorer. The Hex Viewer System provides low-level visualization of package bytes with structural overlays, cell editing capabilities, and integration with external hex editors.

For information about the Package Explorer system which uses the hex viewer, see [Package Explorer](#4). For metadata and structure overlays, see [Metadata and Structure Overlays](#5.3).

---

## Overview

The Hex Viewer System consists of three primary components that work together to display and manipulate binary data from Unreal Engine packages:

```mermaid
graph TB
    subgraph "Dialog Layer"
        HexViewerForm["HexViewerForm<br/>(Dialog Window)"]
    end
    
    subgraph "Control Layer"
        HexViewerControl["HexViewerControl<br/>(UserControl)"]
        HexMetaInfo["HexMetaInfo<br/>(Pattern System)"]
        SelectionGrid["SelectionDataGridView<br/>(Data Interpretation)"]
    end
    
    subgraph "Rendering Layer"
        HexViewerPanel["HexViewerPanel<br/>(Custom Panel)"]
    end
    
    subgraph "Data Sources"
        IBuffered["IBuffered Target<br/>(UObject, UnrealPackage)"]
        Buffer["byte[] Buffer"]
        XMLPatterns["XML Pattern Configs"]
    end
    
    HexViewerForm --> HexViewerControl
    HexViewerControl --> HexViewerPanel
    HexViewerControl --> HexMetaInfo
    HexViewerControl --> SelectionGrid
    
    IBuffered --> Buffer
    Buffer --> HexViewerControl
    XMLPatterns --> HexMetaInfo
    
    HexMetaInfo --> HexViewerPanel
```

**Sources**: [UI/Forms/HexViewerForm.cs:1-385](), [UI/Forms/HexViewerControl.cs:1-243](), [UI/Forms/HexViewerPanel.cs:1-18]()

---

## Component Architecture

### HexViewerForm

`HexViewerForm` is the dialog window that hosts the hex viewer and provides menu-based operations. It manages the window lifecycle, settings persistence, and integration with external tools.

| Responsibility | Implementation |
|---|---|
| Window Management | Restores size/position from `Settings.Default.HexViewerState` |
| Menu System | File, Edit, View, Help menus with keyboard shortcuts |
| Status Bar | Displays buffer position, size, and selection range |
| External Integration | Launches ImHex or Hex Workshop with target buffer selected |
| Buffer Operations | Export/Import binary files, reload package/buffer |

**Key Methods**:
- `HexViewerForm(IBuffered target, string filePath)` - Constructor accepting any object implementing `IBuffered` interface
- `ReplaceBuffer()` - Writes modified buffer back to package file at target's offset
- `ReloadObject()` / `ReloadPackage()` - Re-deserializes data after modifications

**Sources**: [UI/Forms/HexViewerForm.cs:12-385]()

---

### HexViewerControl

`HexViewerControl` is the core UserControl that renders hexadecimal and ASCII representations of binary data with structural overlays. It uses a split-panel layout with hex view on the left and data interpretation on the right.

```mermaid
graph LR
    subgraph "HexViewerControl Layout"
        SplitContainer["SplitContainer"]
        
        subgraph "Panel1 - Hex View"
            HexViewPanel["HexViewerPanel<br/>(Custom Paint)"]
            VScrollBar["VScrollBar"]
        end
        
        subgraph "Panel2 - Data Inspector"
            SelectionDataGridView["SelectionDataGridView<br/>(Type Interpretations)"]
        end
    end
    
    SplitContainer --> HexViewPanel
    SplitContainer --> VScrollBar
    SplitContainer --> SelectionDataGridView
```

**Core Properties**:

| Property | Type | Description |
|---|---|---|
| `Buffer` | `byte[]` | In-memory copy of target's binary data |
| `Target` | `IBuffered` | Source object (UObject, UnrealPackage, etc.) |
| `PatternRegions` | `List<BytesMetaInfo>` | Metadata overlays for byte regions |
| `CanEdit` | `bool` | Whether cell editing is enabled |
| `DrawByte` / `DrawASCII` | `bool` | Toggle hex/ASCII column visibility |

**Sources**: [UI/Forms/HexViewerControl.cs:28-243](), [UI/Forms/HexViewerControl.Designer.cs:29-335]()

---

### HexViewerPanel

`HexViewerPanel` is a custom panel class with optimized rendering settings for the hex display. It enables double-buffering and user paint mode for flicker-free rendering.

```csharp
// HexViewerPanel constructor settings
SetStyle(
    ControlStyles.UserPaint |
    ControlStyles.AllPaintingInWmPaint |
    ControlStyles.OptimizedDoubleBuffer |
    ControlStyles.ResizeRedraw | 
    ControlStyles.Selectable,
    true);
```

**Sources**: [UI/Forms/HexViewerPanel.cs:5-18]()

---

## Data Model

### Buffer and Target Relationship

The hex viewer operates on a copy of the target's buffer to allow non-destructive editing:

```mermaid
graph TB
    IBuffered["IBuffered Target<br/>(Package Object)"]
    OriginalBuffer["Original Buffer<br/>(In Package File)"]
    CopyBuffer["Buffer Copy<br/>(byte[])"]
    CellStates["Dictionary&lt;int, CellState&gt;<br/>(Modification Tracking)"]
    
    IBuffered -- "GetBuffer() /<br/>CopyBuffer()" --> OriginalBuffer
    OriginalBuffer -- "Array.Copy()" --> CopyBuffer
    CopyBuffer -- "User Edits" --> CellStates
    
    CellStates -- "ReplaceBuffer()" --> OriginalBuffer
```

**Interface**: `IBuffered` defines the contract for objects that can be inspected:
- `GetBufferId()` - Returns display name
- `GetBufferSize()` - Returns byte length
- `GetBufferPosition()` - Returns file offset
- `CopyBuffer()` - Returns byte array copy

**Sources**: [UI/Forms/HexViewerControl.cs:30-31](), [UI/Forms/HexViewerControl.cs:555-574]()

---

### Cell State Tracking

Modified cells are tracked using the `CellState` class to preserve original values and enable undo:

```mermaid
classDiagram
    class CellState {
        +bool IsModified
        +byte OriginalValue
    }
    
    class HexViewerControl {
        -Dictionary~int, CellState~ _CellStates
        -SetCellValue(int cellIndex, byte cellValue)
        -RestoreCellValue(int cellIndex)
        -GetCellState(int cellIndex)
    }
    
    HexViewerControl --> CellState : tracks modifications
```

**Modification Flow**:
1. User double-clicks cell to enter edit mode
2. `SetCellValue()` stores original value in `_CellStates` dictionary
3. Modified cells render with `CellModifiedFont` (italic bold)
4. `RestoreCellValue()` reverts to original using stored state

**Sources**: [UI/Forms/HexViewerControl.cs:59-63](), [UI/Forms/HexViewerControl.cs:576-610]()

---

## Metadata and Pattern System

### HexMetaInfo Structure

The `HexMetaInfo` class provides a pattern system for annotating byte regions with semantic meaning. Patterns define colored overlays that indicate data types and structures.

```mermaid
classDiagram
    class HexMetaInfo {
        +List~BytesMetaInfo~ MetaInfoList
    }
    
    class BytesMetaInfo {
        +int Offset
        +int Size
        +int HoverSize
        +string Type
        +string Name
        +Color Color
        +IUnrealDecompilable Tag
    }
    
    HexMetaInfo "1" --> "*" BytesMetaInfo
```

**Pattern Types**:

| Type | Source | Color Assignment | Description |
|---|---|---|---|
| User-Defined | XML Config Files | Fixed per type | Manually defined structures |
| Generated (Fields) | `IBinaryData.BinaryMetaData` | Hash-based | Auto-generated from field metadata |
| Generated (Tokens) | `UStruct.ByteCodeManager` | Hash-based | UnrealScript bytecode tokens |
| Exception | `UObject.ThrownException` | Red | Deserialization error regions |

**Sources**: [UI/Forms/HexViewerControl.cs:33-57](), [UI/Forms/HexViewerControl.cs:654-725]()

---

### Pattern Configuration

Patterns can be loaded from and saved to XML configuration files stored in the user's AppData directory:

**Configuration Path**: `Application.UserAppDataPath/DataStructures/{PackageName}/{ObjectName}.xml`

**XML Structure**:
```xml
<HexMetaInfo>
  <BytesMetaInfo>
    <Position>0</Position>
    <Type>int</Type>
    <Name>FieldName</Name>
  </BytesMetaInfo>
</HexMetaInfo>
```

**Type-to-Color Mapping**:

```mermaid
graph LR
    char --> Peru
    byte --> DarkBlue
    code --> Blue
    short --> MediumBlue
    int --> DodgerBlue
    float --> SlateBlue
    long --> Purple
    name --> Green
    object --> DarkTurquoise
    index --> MediumOrchid
```

**Sources**: [UI/Forms/HexViewerControl.cs:462-553](), [UI/Forms/HexViewerControl.cs:736-744]()

---

### Automatic Pattern Generation

When a target is loaded, patterns are automatically generated from multiple sources:

```mermaid
flowchart TD
    SetHexData["SetHexData(IBuffered target)"] --> InitMeta["InitializeMetaInfoFields()"]
    
    InitMeta --> CheckUObject{Target is UObject?}
    CheckUObject -->|Yes| LoadRecord["Load with UObjectRecordStream"]
    LoadRecord --> CheckException{Exception Thrown?}
    CheckException -->|Yes| AddExceptionPattern["Add Red Exception Pattern"]
    
    InitMeta --> CheckBinaryData{Target is IBinaryData?}
    CheckBinaryData -->|Yes| IterateFields["Iterate BinaryMetaData.Fields"]
    IterateFields --> AddFieldPattern["Add Generated Field Patterns<br/>(Hash-based colors)"]
    
    InitMeta --> CheckStruct{Target is UStruct?}
    CheckStruct -->|Yes| DeserializeTokens["ByteCodeManager.Deserialize()"]
    DeserializeTokens --> AddTokenPattern["Add Token Patterns<br/>(One per token)"]
```

**Pattern Priority**: Generated patterns with `Type = "Generated"` are excluded when saving to XML to avoid cluttering user-defined patterns.

**Sources**: [UI/Forms/HexViewerControl.cs:654-725]()

---

## Rendering Pipeline

### Paint Event Flow

The hex view is rendered in `HexLinePanel_Paint()` event handler, which executes on every frame or when invalidated:

```mermaid
flowchart TD
    Paint["HexLinePanel_Paint()"] --> DrawHeader["Draw Column Headers<br/>(Offset, 0-F, ASCII)"]
    DrawHeader --> CalcVisible["Calculate Visible Lines<br/>(Based on scroll position)"]
    
    CalcVisible --> LoopLines["For each visible line"]
    LoopLines --> DrawAddress["Draw Address Offset<br/>(8-digit hex)"]
    DrawAddress --> DrawHighlight["Draw Selection/Hover Lines"]
    
    DrawHighlight --> LoopCells["For each cell in line (16 bytes)"]
    LoopCells --> DrawPatterns["Draw Pattern Overlays<br/>(Colored rectangles)"]
    DrawPatterns --> DrawBorders["Draw Hover Borders<br/>(If hovering pattern)"]
    DrawBorders --> DrawCell["Draw Hex Value<br/>(With appropriate font/color)"]
    
    DrawCell --> CheckActive{Is Active Cell?}
    CheckActive -->|Yes| DrawCaret["Draw Edit Caret<br/>(Blinking cursor)"]
    CheckActive -->|No| NextCell["Next Cell"]
    
    NextCell --> MoreCells{More Cells?}
    MoreCells -->|Yes| LoopCells
    MoreCells -->|No| DrawASCII["Draw ASCII Column<br/>(If enabled)"]
    
    DrawASCII --> MoreLines{More Lines?}
    MoreLines -->|Yes| LoopLines
    MoreLines -->|No| Done["Paint Complete"]
```

**Visual Elements**:

| Element | Rendering Details |
|---|---|
| Address Column | 8-digit uppercase hex, alternating even/odd colors |
| Hex Cells | 16 per line, 2-character hex values, groups of 4 colored differently |
| ASCII Column | Printable ASCII chars, non-printable shown as dots |
| Pattern Overlays | Semi-transparent colored rectangles (Alpha=60) |
| Selection | Blue highlight, can span multiple lines |
| Hover | Light blue border around hovered byte |
| Active Cell | Darker background with blinking caret for nibble editing |
| Modified Cells | Italic bold font |

**Sources**: [UI/Forms/HexViewerControl.cs:774-1078]()

---

### Cell Coordinate System

The hex viewer uses a linear index system where each byte has a unique index:

```
Offset   0  1  2  3  4  5  6  7  8  9  A  B  C  D  E  F
00000000 [0][1][2][3][4][5][6][7][8][9][10][11][12][13][14][15]
00000010 [16][17][18]...
```

**Coordinate Conversion**:
- **Cell to Screen**: `GetCellDrawPosition(cellIndex)` → `(x, y)` pixel position
- **Screen to Cell**: `GetCellIndex(mouseX, mouseY)` → cell index or -1
- **Cell to Offset**: `cellIndex` maps directly to buffer index
- **Offset to Line**: `line = cellIndex / 16`

**Sources**: [UI/Forms/HexViewerControl.cs:1171-1211](), [UI/Forms/HexViewerControl.cs:1249-1315]()

---

## User Interaction

### Selection System

The selection system uses reactive extensions (System.Reactive) to handle mouse-based selection:

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> MouseDown : Left Click on Cell
    MouseDown --> Dragging : Mouse Move
    MouseDown --> SingleSelect : Mouse Up (no drag)
    
    Dragging --> Dragging : Mouse Move<br/>(Update end point)
    Dragging --> RangeSelected : Mouse Up
    
    SingleSelect --> Idle
    RangeSelected --> Idle
    
    Idle --> ExtendSelect : Shift + Click
    ExtendSelect --> Idle
```

**Selection Implementation**:
```csharp
// Mouse down starts selection
mouseDownObservable
    .Where(e => e.Button == MouseButtons.Left && GetCellIndex(e.X, e.Y) != -1)
    .Select(startEvent => {
        // Set initial selection range
        Selection = new Range(startIndex, stopIndex);
        
        // Subscribe to mouse move until mouse up
        return mouseMoveObservable
            .Do(moveEvent => {
                // Update selection end point
                int stopIndex = GetCellIndex(moveEvent.X, moveEvent.Y);
                Selection = new Range(startIndex, stopIndex);
            })
            .TakeUntil(mouseUpObservable);
    })
    .Switch()
    .Subscribe();
```

**Shift-Selection**: Holding Shift while clicking extends selection from last clicked cell.

**Sources**: [UI/Forms/HexViewerControl.cs:321-455]()

---

### Cell Editing

Cell editing is activated by double-clicking a cell when `CanEdit` is true. The editor operates in nibble mode, allowing hex digit entry:

```mermaid
sequenceDiagram
    participant User
    participant HexViewerControl
    participant CellState
    participant Buffer
    
    User->>HexViewerControl: Double-click cell
    HexViewerControl->>HexViewerControl: SetActiveCell(cellIndex)
    HexViewerControl->>HexViewerControl: Start caret timer
    
    User->>HexViewerControl: Press hex key (0-F)
    HexViewerControl->>HexViewerControl: Set active nibble value
    HexViewerControl->>HexViewerControl: Advance to next nibble
    
    alt Both nibbles entered
        HexViewerControl->>CellState: Store original value
        HexViewerControl->>Buffer: Write new byte value
        HexViewerControl->>HexViewerControl: Move to next cell
    end
    
    User->>HexViewerControl: Escape key
    HexViewerControl->>CellState: Restore original value
    HexViewerControl->>Buffer: Revert changes
```

**Edit Mode Features**:
- **Nibble Navigation**: Each hex byte has 2 nibbles (high/low), cursor advances through them
- **Visual Feedback**: Active nibble highlighted in black, blinking caret indicates edit mode
- **Keyboard Shortcuts**: 
  - `0-9`, `A-F`: Enter hex digit
  - `Escape`: Cancel edit and restore original
  - `Arrow Keys`: Navigate between cells
  - `Tab`: Advance to next cell

**Sources**: [UI/Forms/HexViewerControl.cs:1341-1562](), [UI/Forms/HexViewerControl.cs:1759-1829]()

---

### Context Menu Operations

The context menu provides operations on selected cells and pattern regions:

| Menu Item | Shortcut | Operation |
|---|---|---|
| Edit Cell | Double-click | Activate cell editing mode |
| Edit Struct Value | - | Edit entire pattern region value |
| Copy Cell → Hex Value | - | Copy byte as hex string |
| Copy Cell → Hex Offset | - | Copy cell offset as hex |
| Copy Cell → Decimal Value | - | Copy byte as decimal |
| Copy Cell → Struct Name | - | Copy pattern name |
| Copy Cell → Struct Value | - | Copy interpreted pattern value |
| Restore | Ctrl+X | Revert modified cell to original |
| Copy | Ctrl+C | Copy selection as hex bytes |
| Paste | Ctrl+V | Paste hex bytes into selection |
| Apply Struct | - | Define new pattern at selection |
| Remove Struct | - | Delete pattern at cursor |

**Sources**: [UI/Forms/HexViewerControl.cs:1613-1757](), [UI/Forms/HexViewerControl.Designer.cs:89-230]()

---

## Data Interpretation Panel

The right panel displays the selected byte(s) interpreted as various primitive types:

```mermaid
graph TB
    Selection["User Selects Byte(s)"] --> Update["UpdateSelectionView()"]
    
    Update --> Parsers["Parse with Each Type"]
    
    Parsers --> Char["UnrealPrimitiveParser&lt;char&gt;"]
    Parsers --> Byte["UnrealPrimitiveParser&lt;byte&gt;"]
    Parsers --> Short["UnrealPrimitiveParser&lt;short&gt;"]
    Parsers --> Int["UnrealPrimitiveParser&lt;int&gt;"]
    Parsers --> Float["UnrealPrimitiveParser&lt;float&gt;"]
    Parsers --> Object["UnrealObjectParser"]
    Parsers --> Name["UnrealNameParser"]
    Parsers --> Index["UnrealIndexParser"]
    Parsers --> Struct["HexPatternParser"]
    
    Char --> Grid["SelectionDataGridView"]
    Byte --> Grid
    Short --> Grid
    Int --> Grid
    Float --> Grid
    Object --> Grid
    Name --> Grid
    Index --> Grid
    Struct --> Grid
```

**Parser Types**:

| Type | Parser | Description |
|---|---|---|
| Char | `UnrealPrimitiveParser<char>` | Single ASCII character |
| Byte | `UnrealPrimitiveParser<byte>` | 8-bit unsigned integer |
| Short | `UnrealPrimitiveParser<short>` | 16-bit signed integer |
| UShort | `UnrealPrimitiveParser<ushort>` | 16-bit unsigned integer |
| Int | `UnrealPrimitiveParser<int>` | 32-bit signed integer |
| UInt | `UnrealPrimitiveParser<uint>` | 32-bit unsigned integer |
| Long | `UnrealPrimitiveParser<long>` | 64-bit signed integer |
| ULong | `UnrealPrimitiveParser<ulong>` | 64-bit unsigned integer |
| Float | `UnrealPrimitiveParser<float>` | 32-bit floating point |
| Object | `UnrealObjectParser` | Unreal object reference (index into Export/Import table) |
| Name | `UnrealNameParser` | Unreal name reference (index into Name table) |
| Index | `UnrealIndexParser` | Packed index (variable-length encoded) |
| Struct | `HexPatternParser` | User-defined structure |

**Unreal-Specific Parsers**: `UnrealObjectParser`, `UnrealNameParser`, and `UnrealIndexParser` resolve indices to actual names from the package's tables.

**Sources**: [UI/Forms/HexViewerControl.cs:136-241](), [UI/Forms/HexViewerControl.cs:1854-1913]()

---

## External Editor Integration

The hex viewer can launch external hex editor applications with the current buffer region pre-selected:

### ImHex Integration

```mermaid
sequenceDiagram
    participant User
    participant HexViewerForm
    participant Settings
    participant ImHex
    
    User->>HexViewerForm: File → Open In → ImHex
    HexViewerForm->>Settings: Check ImHexAppPath
    
    alt Path not set
        HexViewerForm->>User: Show file dialog
        User->>HexViewerForm: Select imhex.exe
        HexViewerForm->>Settings: Save ImHexAppPath
    end
    
    HexViewerForm->>ImHex: Launch with arguments:<br/>--open "file.upk"<br/>--select 0xSTART 0xEND
```

**Command Line Format**:
```
imhex.exe --open "C:\Path\To\Package.upk" --select 0x{start:X} 0x{end:X}
```

**Sources**: [UI/Forms/HexViewerForm.cs:344-383]()

---

### Hex Workshop Integration

```mermaid
sequenceDiagram
    participant User
    participant HexViewerForm
    participant Settings
    participant HexWorkshop
    
    User->>HexViewerForm: File → Open In → Hex Workshop
    HexViewerForm->>Settings: Check HEXWorkshopAppPath
    
    alt Path not set
        HexViewerForm->>User: Show file dialog
        User->>HexViewerForm: Select HWorks32.exe
        HexViewerForm->>Settings: Save HEXWorkshopAppPath
    end
    
    HexViewerForm->>HexWorkshop: Launch with arguments:<br/>"file.upk" /GOTO:pos /SELECT:size
```

**Command Line Format**:
```
HWorks32.exe "C:\Path\To\Package.upk" /GOTO:{position} /SELECT:{size}
```

**Sources**: [UI/Forms/HexViewerForm.cs:303-342]()

---

## File Operations

### Export Buffer

Exports the current buffer (with or without modifications) to a binary file:

```mermaid
flowchart LR
    User["User: Export Binary"] --> Dialog["SaveFileDialog"]
    Dialog --> Write["File.WriteAllBytes()"]
    Write --> Done["Binary File Created"]
```

**Sources**: [UI/Forms/HexViewerForm.cs:172-179]()

---

### Import Buffer

Imports bytes from a binary file, replacing the current buffer:

```mermaid
flowchart TD
    User["User: Import Binary"] --> Dialog["OpenFileDialog"]
    Dialog --> Read["File.ReadAllBytes()"]
    Read --> CheckSize{Size == Buffer.Length?}
    
    CheckSize -->|No| Error["Show Error:<br/>CANNOT_IMPORT_BINARY_NOTEQUAL_LENGTH"]
    CheckSize -->|Yes| Replace["Replace Buffer"]
    
    Replace --> Confirm["Confirm Save?"]
    Confirm -->|Yes| Save["ReplaceBuffer()<br/>Write to package file"]
    Confirm -->|No| DisplayOnly["Display in viewer only"]
    
    Save --> Reload["ReloadObject()<br/>Re-deserialize"]
```

**Validation**: Import requires exact size match to prevent corrupting package structure.

**Sources**: [UI/Forms/HexViewerForm.cs:181-214]()

---

### Save Modifications

Writes the modified buffer back to the original package file at the target's offset:

```mermaid
sequenceDiagram
    participant User
    participant HexViewerForm
    participant FileSystem
    participant Package
    
    User->>HexViewerForm: Edit → Save (Ctrl+S)
    HexViewerForm->>HexViewerForm: ReplaceBuffer()
    HexViewerForm->>FileSystem: Open package file (FileMode.Open, FileAccess.Write)
    FileSystem->>HexViewerForm: FileStream
    
    HexViewerForm->>FileStream: Seek(target.GetBufferPosition())
    HexViewerForm->>FileStream: Write(buffer, 0, length)
    HexViewerForm->>FileStream: Flush()
    FileStream->>Package: Bytes written to disk
    
    HexViewerForm->>User: SaveItem.Enabled = false
```

**Safety**: Modifications are written directly to the package file. No backup is created automatically.

**Sources**: [UI/Forms/HexViewerForm.cs:216-222](), [UI/Forms/HexViewerForm.cs:267-286]()

---

## Scrolling and Viewport

The hex view uses a vertical scrollbar to navigate large buffers:

| Property | Calculation |
|---|---|
| Total Lines | `Math.Ceiling(Buffer.Length / 16.0) + 2` |
| Visible Lines | `Math.Ceiling(HexViewPanel.Height / CellHeight)` |
| Scrollable Lines | `totalLines - (totalLines % visibleLines)` |
| Current Offset | `16 * HexViewScrollBar.Value` |

**Scrolling Behavior**:
- Mouse wheel scrolls by 3 lines
- Page Up/Down scrolls by visible line count
- Auto-scroll when selecting with mouse outside viewport

**Sources**: [UI/Forms/HexViewerControl.cs:633-643](), [UI/Forms/HexViewerControl.cs:1562-1611]()

---

## Configuration Persistence

### Window State

The hex viewer form persists its window state across sessions:

| Setting | Storage |
|---|---|
| Window Size | `Settings.Default.HexViewerSize` |
| Window Location | `Settings.Default.HexViewerLocation` |
| Window State | `Settings.Default.HexViewerState` (Normal/Maximized) |
| Splitter Distance | `Settings.Default.HexViewer_SplitterDistance` |
| View ASCII | `Settings.Default.HexViewer_ViewASCII` |
| View Byte | `Settings.Default.HexViewer_ViewByte` |

**Restoration**: Settings are loaded in the constructor and saved in `FormClosing` event.

**Sources**: [UI/Forms/HexViewerForm.cs:16-27](), [UI/Forms/HexViewerForm.cs:70-87]()

---

### Pattern Persistence

User-defined patterns are saved to XML files in the application data directory:

**Directory Structure**:
```
%AppData%\UE Explorer\
└── DataStructures\
    └── {PackageNameWithoutExtension}\
        └── {ObjectIdentifier}.xml
```

**Workflow**:
1. Load patterns from XML if file exists: `LoadConfig()`
2. Apply patterns during rendering
3. User adds/removes patterns via context menu
4. Save patterns back to XML: `SaveConfig()`

**Generated Pattern Exclusion**: Patterns with `Type = "Generated"` are filtered out before saving to keep XML files clean.

**Sources**: [UI/Forms/HexViewerControl.cs:462-474](), [UI/Forms/HexViewerControl.cs:539-553](), [UI/Forms/HexViewerControl.cs:736-744]()

---

## Key Classes and Interfaces

### IBuffered Interface

Defines the contract for objects that expose binary data:

```csharp
public interface IBuffered
{
    string GetBufferId();          // Display name
    int GetBufferSize();           // Total byte length
    int GetBufferPosition();       // File offset
    byte[] CopyBuffer();           // Create byte array copy
}
```

**Implementations**:
- `UnrealPackage` - Entire package file
- `UObject` - Individual object's serialized data
- `UStruct` - Struct with bytecode

**Sources**: Interface definition in UELib (referenced in [UI/Forms/HexViewerControl.cs:31]())

---

### HexMetaInfo and BytesMetaInfo

Pattern definition classes for structural overlays:

```csharp
public sealed class HexMetaInfo
{
    public List<BytesMetaInfo> MetaInfoList = [];
    
    public sealed class BytesMetaInfo
    {
        [XmlElement("Position")] public int Offset;
        [XmlIgnore] public int Size;
        [XmlIgnore] public int HoverSize;
        public string Type;
        public string Name;
        [XmlIgnore] public Color Color;
        [XmlIgnore] public IUnrealDecompilable? Tag;
    }
}
```

**XmlIgnore Attributes**: `Size`, `Color`, and `Tag` are runtime-only properties, not persisted to XML.

**Sources**: [UI/Forms/HexViewerControl.cs:33-57]()

---

## Event Model

The HexViewerControl exposes events for external integration:

```mermaid
graph LR
    HexViewerControl --> OffsetChangedEvent["OffsetChangedEvent<br/>(int selectedOffset, int selectionLength)"]
    HexViewerControl --> BufferModifiedEvent["BufferModifiedEvent<br/>()"]
    HexViewerControl --> TargetChangedEvent["TargetChangedEvent<br/>(HexViewerControl, IBuffered)"]
    
    OffsetChangedEvent --> StatusBar["Update status bar position/selection"]
    BufferModifiedEvent --> SaveButton["Enable Save button"]
    TargetChangedEvent --> TitleBar["Update window title"]
```

**Event Handlers in HexViewerForm**:
- `OffsetChangedEvent` → Updates status bar with hex position and selection range
- `BufferModifiedEvent` → Enables "Permanently Save Modifications" menu item
- `TargetChangedEvent` → Updates window title with target name and size

**Sources**: [UI/Forms/HexViewerForm.cs:38-63](), [UI/Forms/HexViewerControl.cs:1858-1871]()

---

## Keyboard Navigation

The hex viewer implements custom keyboard handling using a Windows message filter:

```mermaid
stateDiagram-v2
    [*] --> Filter : HexViewerControl.Load
    Filter --> PreFilter : Key pressed
    
    PreFilter --> IsArrowKey{Is Arrow Key?}
    IsArrowKey -->|No| PassThrough : Return false
    IsArrowKey -->|Yes| IsSelecting{IsSelecting()?}
    
    IsSelecting -->|No| PassThrough
    IsSelecting -->|Yes| HandleKey : Return true
    
    HandleKey --> UpdateSelection : HexViewPanel_KeyDown()
    UpdateSelection --> [*]
    PassThrough --> [*]
```

**Navigation Keys**:

| Key | Normal Mode | Edit Mode |
|---|---|---|
| Arrow Left | Move selection left | Move to previous nibble/cell |
| Arrow Right | Move selection right | Move to next nibble/cell |
| Arrow Up | Move selection up 16 bytes | Move up 16 bytes |
| Arrow Down | Move selection down 16 bytes | Move down 16 bytes |
| Escape | Clear selection | Exit edit mode, restore value |
| Enter | - | Commit edit, move to next cell |

**Shift Modifier**: Extends selection instead of moving it.

**Sources**: [UI/Forms/HexViewerControl.cs:266-290](), [UI/Forms/HexViewerControl.cs:1341-1562]()

---

# Page: Hex Viewer Control

# Hex Viewer Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Forms/HexViewerControl.Designer.cs](UE Explorer/UI/Forms/HexViewerControl.Designer.cs)
- [UE Explorer/UI/Forms/HexViewerControl.cs](UE Explorer/UI/Forms/HexViewerControl.cs)
- [UE Explorer/UI/Forms/HexViewerControl.nl.resx](UE Explorer/UI/Forms/HexViewerControl.nl.resx)
- [UE Explorer/UI/Forms/HexViewerControl.resx](UE Explorer/UI/Forms/HexViewerControl.resx)
- [UE Explorer/UI/Forms/HexViewerPanel.cs](UE Explorer/UI/Forms/HexViewerPanel.cs)

</details>



## Purpose and Scope

The `HexViewerControl` is a custom Windows Forms control that provides low-level binary data inspection capabilities. It displays byte data in both hexadecimal and ASCII formats, supports selection, editing, and overlays structural metadata patterns onto the raw bytes. This page documents the control's architecture, rendering pipeline, selection system, and editing features.

For information about the forms and dialogs that host this control, see [Hex Viewer Dialog and Forms](#5.2). For detailed information about the metadata and pattern overlay system, see [Metadata and Structure Overlays](#5.3).

## Core Architecture

### Component Structure

```mermaid
graph TB
    HexViewerControl["HexViewerControl<br/>(UserControl)"]
    HexViewPanel["HexViewPanel<br/>(Custom Panel)"]
    HexViewScrollBar["HexViewScrollBar<br/>(VScrollBar)"]
    SelectionDataGridView["SelectionDataGridView<br/>(DataGridView)"]
    Context_Structure["Context_Structure<br/>(ContextMenuStrip)"]
    
    HexViewerControl --> HexViewPanel
    HexViewerControl --> HexViewScrollBar
    HexViewerControl --> SelectionDataGridView
    HexViewerControl --> Context_Structure
    
    Buffer["Buffer<br/>(byte[])"]
    Target["Target<br/>(IBuffered)"]
    Patterns["_Patterns<br/>(HexMetaInfo)"]
    CellStates["_CellStates<br/>(Dictionary)"]
    
    HexViewerControl --> Buffer
    HexViewerControl --> Target
    HexViewerControl --> Patterns
    HexViewerControl --> CellStates
    
    HexViewPanel -.->|"Paint Event"| RenderingPipeline["Rendering Pipeline"]
    HexViewPanel -.->|"Mouse Events"| MouseHandler["Reactive Mouse Handler"]
    HexViewPanel -.->|"Key Events"| KeyHandler["Keyboard Handler"]
```

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:28-103](), [UE Explorer/UI/Forms/HexViewerControl.Designer.cs:29-335]()

### Key Classes and Data Structures

| Class/Type | Purpose |
|------------|---------|
| `HexViewerControl` | Main control that orchestrates all hex viewing functionality |
| `HexViewerPanel` | Custom panel with optimized painting flags for flicker-free rendering |
| `HexMetaInfo` | Container for byte region metadata and pattern definitions |
| `HexMetaInfo.BytesMetaInfo` | Individual metadata entry defining offset, size, type, color, and name |
| `CellState` | Tracks modifications to individual bytes (original value, modification flag) |
| `HexMessageFilter` | Intercepts Windows messages to handle keyboard navigation |

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:28-66](), [UE Explorer/UI/Forms/HexViewerPanel.cs:5-17]()

### Core Properties

```mermaid
classDiagram
    class HexViewerControl {
        +byte[] Buffer
        +IBuffered Target
        +List~BytesMetaInfo~ PatternRegions
        +bool DrawASCII
        +bool DrawByte
        +bool CanEdit
        -Dictionary~int,CellState~ _CellStates
        -HexMetaInfo _Patterns
        +SetHexData(IBuffered)
        +Reload()
        +UpdateView()
    }
    
    class HexMetaInfo {
        +List~BytesMetaInfo~ MetaInfoList
    }
    
    class BytesMetaInfo {
        +int Offset
        +int Size
        +int HoverSize
        +string Type
        +string Name
        +Color Color
        +IUnrealDecompilable Tag
    }
    
    class CellState {
        +bool IsModified
        +byte OriginalValue
    }
    
    HexViewerControl --> HexMetaInfo
    HexMetaInfo --> BytesMetaInfo
    HexViewerControl --> CellState
```

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:30-103]()

## Display System

### Layout Structure

The control uses a split container layout with three primary regions:

1. **Address Column**: Shows byte offsets in hexadecimal (left-most, 8 characters)
2. **Hex Column**: Displays 16 bytes per row in hexadecimal format (middle, optional)
3. **ASCII Column**: Shows ASCII representation of bytes (right, optional)
4. **Data Info Panel**: Right-side panel showing parsed values at selection (separate splitter panel)

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.Designer.cs:32-87](), [UE Explorer/UI/Forms/HexViewerControl.cs:67-103]()

### View Configuration

| Property | Type | Purpose |
|----------|------|---------|
| `CellCount` | const int (16) | Number of bytes displayed per row |
| `CellPadding` | const float (6) | Padding around each cell |
| `CellWidth` | float | Calculated width of each hex cell |
| `CellHeight` | float | Height based on font size |
| `ColumnWidth` | float | Total width of hex/ASCII columns |
| `ColumnMargin` | const float (8) | Spacing between columns |
| `NibbleWidth` | float | Width of half a byte character (for caret) |

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:67-77]()

### Rendering Pipeline

```mermaid
flowchart TD
    PaintEvent["HexLinePanel_Paint Event"]
    DrawAddressHeader["Draw Address Header<br/>'Offset' label + underline"]
    DrawColumnHeaders["Draw Column Headers<br/>Hex indices (00-0F)<br/>ASCII label"]
    CalculateVisible["Calculate Visible Lines<br/>Based on scroll position<br/>and panel height"]
    
    LineLoop["For Each Visible Line"]
    DrawAddress["Draw Line Address<br/>(offset in hex)"]
    DrawUnderline["Draw Selection/Hover<br/>Underline Indicator"]
    
    CellLoop["For Each Cell in Line (0-15)"]
    CheckPatterns["Check Pattern Overlays<br/>Match cell to BytesMetaInfo"]
    DrawPattern["Draw Pattern Background<br/>Colored rectangle"]
    DrawBorder["Draw Hover Border<br/>If hovered over pattern"]
    DrawHexValue["Draw Hex Value<br/>2 characters per byte"]
    DrawASCIIValue["Draw ASCII Value<br/>If printable"]
    
    PaintEvent --> DrawAddressHeader
    DrawAddressHeader --> DrawColumnHeaders
    DrawColumnHeaders --> CalculateVisible
    CalculateVisible --> LineLoop
    
    LineLoop --> DrawAddress
    DrawAddress --> DrawUnderline
    DrawUnderline --> CellLoop
    
    CellLoop --> CheckPatterns
    CheckPatterns --> DrawPattern
    DrawPattern --> DrawBorder
    DrawBorder --> DrawHexValue
    DrawHexValue --> DrawASCIIValue
    
    DrawASCIIValue -->|Next Cell| CellLoop
    CellLoop -->|Line Complete| LineLoop
```

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:774-1048]()

### Cell Rendering Details

The `HexLinePanel_Paint` method performs several rendering passes per cell:

1. **Pattern Overlay Pass** [UE Explorer/UI/Forms/HexViewerControl.cs:922-956](): Iterates through `_Patterns.MetaInfoList` to find matching regions, draws colored backgrounds with alpha blending
2. **Hover Border Pass** [UE Explorer/UI/Forms/HexViewerControl.cs:941-954](): Draws borders around hovered pattern regions
3. **Text Rendering Pass** [UE Explorer/UI/Forms/HexViewerControl.cs:957-1021](): Draws hex values using `HexTable` lookup, applies modified font for edited cells
4. **Active Cell Pass** [UE Explorer/UI/Forms/HexViewerControl.cs:973-1018](): Renders edit caret with blinking animation for active cell

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:774-1048]()

### Color Scheme

```mermaid
graph LR
    EvenBrush["_EvenBrush<br/>RGB(80,80,80)<br/>Even columns"]
    OddBrush["_OddBrush<br/>RGB(150,150,150)<br/>Odd columns"]
    SelectedBrush["_SelectedBrush<br/>RGB(0,0,255)<br/>Selected cells"]
    HoveredBrush["_HoveredBrush<br/>RGBA(0,136,255,136)<br/>Hovered cells"]
    OffsetBrush["_OffsetBrush<br/>RGB(160,160,160)<br/>Address column"]
    BorderBrush["_BorderBrush<br/>RGB(237,237,237)<br/>Borders"]
    ActiveNibbleBrush["_ActiveNibbleBrush<br/>RGB(34,130,130)<br/>Edit caret"]
```

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:748-770]()

## Selection System

### Mouse-Based Selection with Reactive Extensions

The control uses **System.Reactive** (Rx.NET) for sophisticated mouse input handling:

```mermaid
flowchart TD
    MouseDown["MouseDown Observable<br/>Left button + valid cell"]
    CheckShift["Check Shift Key<br/>Extend selection?"]
    SetInitial["Set Initial Selection<br/>Single cell"]
    ExtendSelection["Extend from<br/>Existing Selection"]
    
    MouseMove["MouseMove Observable<br/>While dragging"]
    UpdateSelection["Update Selection Range<br/>startIndex to stopIndex"]
    AutoScroll["Auto-scroll if<br/>Near edge"]
    
    MouseUp["MouseUp Observable<br/>Release left button"]
    FinalizeSelection["Finalize Selection<br/>Update _DirectionalOffset"]
    RestoreCursor["Restore Cursor Clip<br/>Release capture"]
    
    MouseDown --> CheckShift
    CheckShift -->|Shift Held| ExtendSelection
    CheckShift -->|No Shift| SetInitial
    
    ExtendSelection --> MouseMove
    SetInitial --> MouseMove
    
    MouseMove --> UpdateSelection
    UpdateSelection --> AutoScroll
    AutoScroll -->|Continue| MouseMove
    
    MouseMove -->|TakeUntil| MouseUp
    MouseUp --> FinalizeSelection
    FinalizeSelection --> RestoreCursor
```

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:321-455]()

### Selection Implementation Details

The selection system uses a complex Reactive Extensions pipeline:

1. **MouseDown Handler** [UE Explorer/UI/Forms/HexViewerControl.cs:346-389](): 
   - Captures mouse, clips cursor to panel bounds
   - Handles Shift+Click for range extension
   - Initializes `Selection` Range object
   - Stores `_DirectionalOffset` for keyboard navigation

2. **MouseMove Handler** [UE Explorer/UI/Forms/HexViewerControl.cs:390-433]():
   - Auto-scrolls when mouse near top/bottom edge
   - Continuously updates selection range
   - Supports backward selection (swaps start/end)

3. **MouseUp Handler** [UE Explorer/UI/Forms/HexViewerControl.cs:434-449]():
   - Updates directional offset for keyboard navigation
   - Releases cursor clip and panel capture

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:321-451]()

### Keyboard Navigation

```mermaid
graph TB
    KeyFilter["HexMessageFilter<br/>PreFilterMessage"]
    ArrowKeys["Arrow Keys<br/>Left/Right/Up/Down"]
    ShiftCheck["Shift Key Check<br/>Extend or Move?"]
    
    UpdateSelection["Update Selection<br/>Based on direction"]
    ScrollIntoView["Auto-scroll<br/>If needed"]
    Redraw["UpdateView()"]
    
    KeyFilter --> ArrowKeys
    ArrowKeys --> ShiftCheck
    ShiftCheck -->|Shift| UpdateSelection
    ShiftCheck -->|No Shift| UpdateSelection
    UpdateSelection --> ScrollIntoView
    ScrollIntoView --> Redraw
```

The `HexMessageFilter` class [UE Explorer/UI/Forms/HexViewerControl.cs:266-290]() intercepts Windows messages (WM_KEYDOWN = 0x0100) to handle arrow key navigation. The `HexViewPanel_KeyDown` method [UE Explorer/UI/Forms/HexViewerControl.cs:1050-1143]() processes these keys, updating the selection and scrolling as needed.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:266-290](), [UE Explorer/UI/Forms/HexViewerControl.cs:1050-1143]()

## Cell Editing System

### Editing State Management

```mermaid
stateDiagram-v2
    [*] --> NoSelection: Initial state
    NoSelection --> CellSelected: Mouse click / Key nav
    CellSelected --> EditMode: Enter/Space/Typing
    EditMode --> NibbleEdit: First nibble typed
    NibbleEdit --> ByteComplete: Second nibble typed
    ByteComplete --> EditMode: Next cell auto-advance
    EditMode --> CellSelected: Escape / Click away
    CellSelected --> NoSelection: Deselect
    
    note right of EditMode
        _ActiveOffset set
        Caret blinking
        Nibble entry mode
    end note
    
    note right of ByteComplete
        Cell marked modified
        Added to _CellStates
    end note
```

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:1145-1309]()

### Active Cell and Caret

| Property | Type | Purpose |
|----------|------|---------|
| `_ActiveOffset` | int | Index of currently editing cell (-1 if none) |
| `_ActiveNibbleIndex` | int | Which nibble being edited (0 or 1) |
| `_ActiveNibbleValue` | byte | Value of nibble being entered |
| `_CaretTick` | bool | Toggles caret visibility for blinking effect |
| `caretTimer` | Timer | 1-second interval timer for caret blink |

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:1311-1320]()

### Cell Modification Tracking

The `CellState` class tracks modifications:

```csharp
private sealed class CellState
{
    public bool IsModified;
    public byte OriginalValue;
}
```

Modified cells are stored in `_CellStates` dictionary [UE Explorer/UI/Forms/HexViewerControl.cs:65]() with the cell index as key. Modified cells are rendered with `CellModifiedFont` (italic + bold) [UE Explorer/UI/Forms/HexViewerControl.cs:248-249](), [UE Explorer/UI/Forms/HexViewerControl.cs:960-963]().

**Methods:**
- `SetCellValue()` [UE Explorer/UI/Forms/HexViewerControl.cs:576-588](): Updates buffer and records modification
- `RestoreCellValue()` [UE Explorer/UI/Forms/HexViewerControl.cs:590-599](): Reverts cell to original value
- `GetCellState()` [UE Explorer/UI/Forms/HexViewerControl.cs:606-610](): Retrieves modification state

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:59-66](), [UE Explorer/UI/Forms/HexViewerControl.cs:576-610]()

### Edit Input Handling

The `HexViewPanel_KeyUp` method [UE Explorer/UI/Forms/HexViewerControl.cs:1145-1309]() processes keyboard input for editing:

1. **Enter/Space**: Activates edit mode on selected cell
2. **Hex Characters (0-9, A-F)**: Enters nibble values
3. **Escape**: Cancels edit mode
4. **Backspace**: Deletes current nibble entry
5. **Delete**: Clears cell value to 0x00
6. **Auto-advance**: Moves to next cell after completing byte entry

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:1145-1309]()

## Pattern Overlay System

The pattern overlay system allows structural metadata to be visualized over the raw bytes. This is covered in detail in [Metadata and Structure Overlays](#5.3). Key integration points in `HexViewerControl`:

### HexMetaInfo Structure

The `HexMetaInfo` class [UE Explorer/UI/Forms/HexViewerControl.cs:33-53]() contains a list of `BytesMetaInfo` entries, each defining:
- `Offset`: Starting byte position
- `Size`: Number of bytes covered
- `HoverSize`: Extended size shown on hover (for bytecode tokens)
- `Type`: Type name (e.g., "int", "float", "code")
- `Name`: Display name for the region
- `Color`: Background color for visualization
- `Tag`: Reference to source object (UObject field, bytecode token, etc.)

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:33-53]()

### Pattern Generation

The `InitializeMetaInfoFields()` method [UE Explorer/UI/Forms/HexViewerControl.cs:654-725]() automatically generates patterns from three sources:

1. **UObject Exception Regions** [UE Explorer/UI/Forms/HexViewerControl.cs:657-674](): Highlights deserialization errors in red
2. **IBinaryData Fields** [UE Explorer/UI/Forms/HexViewerControl.cs:676-696](): Shows structured fields from `BinaryMetaData`
3. **UStruct Bytecode Tokens** [UE Explorer/UI/Forms/HexViewerControl.cs:698-725](): Displays UnrealScript bytecode tokens with hover expansion

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:654-725]()

### Pattern Persistence

Patterns can be saved and loaded from XML configuration files [UE Explorer/UI/Forms/HexViewerControl.cs:462-553](). User-defined patterns are persisted, while "Generated" patterns are recreated on load.

**Configuration path format:**
```
{UserAppDataPath}/DataStructures/{PackageFileName}/{BufferId}.xml
```

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:462-553](), [UE Explorer/UI/Forms/HexViewerControl.cs:737-744]()

## Data Type Parsers

The `SelectionDataGridView` displays interpreted values at the current selection using parser objects:

```mermaid
graph TB
    Selection["Current Selection<br/>(byte offset)"]
    ParserSystem["Parser System<br/>(Tag property in DataGridView cells)"]
    
    UnrealPrimitiveParser["UnrealPrimitiveParser&lt;T&gt;<br/>char, byte, short, ushort<br/>int, uint, long, ulong, float"]
    UnrealObjectParser["UnrealObjectParser<br/>Object reference index"]
    UnrealNameParser["UnrealNameParser<br/>Name table index"]
    UnrealIndexParser["UnrealIndexParser<br/>Compact index"]
    HexPatternParser["HexPatternParser<br/>Struct value"]
    
    Selection --> ParserSystem
    ParserSystem --> UnrealPrimitiveParser
    ParserSystem --> UnrealObjectParser
    ParserSystem --> UnrealNameParser
    ParserSystem --> UnrealIndexParser
    ParserSystem --> HexPatternParser
```

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:136-241]()

Each parser implements a common interface for reading bytes from the buffer and formatting them for display. The parsers are instantiated in the control constructor and attached to `DataGridView` rows.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:1321-1570]()

## Context Menu Operations

The right-click context menu provides operations on cells and patterns:

| Menu Item | Shortcut | Function |
|-----------|----------|----------|
| Restore | Ctrl+X | Revert modified cells to original values |
| Copy | Ctrl+C | Copy selection to clipboard (hex format) |
| Paste | Ctrl+V | Paste hex values from clipboard |
| Edit Cell | - | Enter edit mode for selected cell |
| Edit Struct Value | - | Edit entire pattern value |
| Copy Cell | - | Submenu with multiple copy formats |
| Apply Struct | - | Apply pattern definition at selection |
| Remove Struct | - | Delete pattern definition |

### Copy Formats

The "Copy Cell" submenu offers multiple formats [UE Explorer/UI/Forms/HexViewerControl.cs:1572-1717]():
- Hex Value: Byte value in hexadecimal
- Hex Offset: Position in hexadecimal
- Decimal Value: Byte value in decimal
- Decimal Offset: Position in decimal
- Struct Name: Pattern name at position
- Struct Value: Parsed pattern value
- Struct Hex Size: Pattern size in hex
- Struct Decimal Size: Pattern size in decimal

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:1719-1814](), [UE Explorer/UI/Forms/HexViewerControl.cs:1572-1717]()

## Configuration and Lifecycle

### Initialization

```mermaid
sequenceDiagram
    participant Client
    participant HexViewerControl
    participant UpdateScaling
    participant SetHexData
    participant InitializeMetaInfoFields
    
    Client->>HexViewerControl: Constructor
    HexViewerControl->>UpdateScaling: Calculate cell dimensions
    UpdateScaling-->>HexViewerControl: Metrics ready
    
    Client->>SetHexData: SetHexData(IBuffered)
    SetHexData->>SetHexData: Copy buffer from target
    SetHexData->>SetHexData: UpdateScrollBar()
    SetHexData->>SetHexData: LoadConfig() if exists
    SetHexData->>InitializeMetaInfoFields: Generate patterns
    InitializeMetaInfoFields->>InitializeMetaInfoFields: Check UObject exceptions
    InitializeMetaInfoFields->>InitializeMetaInfoFields: Process IBinaryData fields
    InitializeMetaInfoFields->>InitializeMetaInfoFields: Process UStruct bytecode
    SetHexData->>SetHexData: UpdateView()
```

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:110-242](), [UE Explorer/UI/Forms/HexViewerControl.cs:555-574]()

### Cleanup

The control disposes resources in `OnHandleDestroyed` [UE Explorer/UI/Forms/HexViewerControl.cs:292-319]():
- Removes message filter
- Disposes mouse input subscription
- Disposes all brush and pen objects
- Unsubscribes from form events

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:292-319]()

### Scaling and Font Management

The `UpdateScaling()` method [UE Explorer/UI/Forms/HexViewerControl.cs:244-262]() recalculates layout metrics when the font changes:
- Cell dimensions based on `HexViewPanel.Font`
- Creates modified font (italic + bold) for edited cells
- Calculates nibble width for caret rendering
- Updates active nibble pen thickness

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:244-262]()

---

# Page: Hex Viewer Dialog and Forms

# Hex Viewer Dialog and Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Eliot.Extensions.NativesTableListGenerator/UC_NativeGenerator.resx](Eliot.Extensions.NativesTableListGenerator/UC_NativeGenerator.resx)
- [UE Explorer/UI/Forms/HexViewerFAQ.Designer.cs](UE Explorer/UI/Forms/HexViewerFAQ.Designer.cs)
- [UE Explorer/UI/Forms/HexViewerFAQ.nl.resx](UE Explorer/UI/Forms/HexViewerFAQ.nl.resx)
- [UE Explorer/UI/Forms/HexViewerFAQ.resx](UE Explorer/UI/Forms/HexViewerFAQ.resx)
- [UE Explorer/UI/Forms/HexViewerForm.Designer.cs](UE Explorer/UI/Forms/HexViewerForm.Designer.cs)
- [UE Explorer/UI/Forms/HexViewerForm.cs](UE Explorer/UI/Forms/HexViewerForm.cs)
- [UE Explorer/UI/Forms/HexViewerForm.nl.resx](UE Explorer/UI/Forms/HexViewerForm.nl.resx)
- [UE Explorer/UI/Forms/HexViewerForm.resx](UE Explorer/UI/Forms/HexViewerForm.resx)

</details>



This page documents the dialog windows and forms that host the Hex Viewer system, specifically focusing on `HexViewerForm` and its associated UI components. The form provides the user-facing interface for inspecting and editing binary data from Unreal Engine packages.

For information about the low-level hex rendering control that powers the display, see [Hex Viewer Control](#5.1). For details about metadata overlays and structure visualization, see [Metadata and Structure Overlays](#5.3).

## Purpose and Overview

`HexViewerForm` is a modal Windows Forms dialog that wraps `HexViewerControl` and provides a complete binary editing interface. The form enables users to:

- View raw binary data from package objects in hexadecimal and ASCII formats
- Edit buffer contents and save modifications back to disk
- Export and import binary files
- Copy data in multiple formats to the clipboard
- Reload objects or entire packages after modifications
- Open the current file in external hex editors with automatic positioning

The form is instantiated from the Package Explorer when users request to view an object's raw buffer, typically through a context menu action on class objects, functions, or other exportable items.

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:1-385]()

## Form Architecture and Components

```mermaid
graph TB
    HexViewerForm["HexViewerForm<br/>(Main Dialog Window)"]
    
    subgraph "UI Controls"
        HexPanel["HexPanel<br/>(HexViewerControl)"]
        MenuStrip["menuStrip1<br/>(Menu Bar)"]
        StatusStrip["statusStrip1<br/>(Status Bar)"]
        FAQControl["FAQControl<br/>(HexViewerFAQ)"]
    end
    
    subgraph "Menu Structure"
        FileMenu["File Menu"]
        EditMenu["Edit Menu"]
        ViewMenu["View Menu"]
        HelpMenu["Help Menu"]
    end
    
    subgraph "Status Bar Elements"
        SizeLabel["SizeLabel<br/>(Buffer Size)"]
        PositionLabel["positionToolStripStatusLabel<br/>(Position Range)"]
        SelectionLabel["selectionToolStripStatusLabel<br/>(Selection Info)"]
    end
    
    subgraph "External Integration"
        HexWorkshop["Hex Workshop Integration"]
        ImHex["ImHex Integration"]
        ProgramForm["ProgramForm<br/>(Package Reloading)"]
    end
    
    HexViewerForm --> HexPanel
    HexViewerForm --> MenuStrip
    HexViewerForm --> StatusStrip
    HexViewerForm --> FAQControl
    
    MenuStrip --> FileMenu
    MenuStrip --> EditMenu
    MenuStrip --> ViewMenu
    MenuStrip --> HelpMenu
    
    StatusStrip --> SizeLabel
    StatusStrip --> PositionLabel
    StatusStrip --> SelectionLabel
    
    FileMenu --> HexWorkshop
    FileMenu --> ImHex
    EditMenu --> ProgramForm
```

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.Designer.cs:29-302]()

### Component Relationships

| Component | Type | Purpose |
|-----------|------|---------|
| `HexPanel` | `HexViewerControl` | Core hex display and editing control |
| `menuStrip1` | `MenuStrip` | Main menu bar with File/Edit/View/Help |
| `statusStrip1` | `StatusStrip` | Displays buffer size, position, and selection |
| `FAQControl` | `HexViewerFAQ` | Toggle-able help panel |
| `panel1` | `Panel` | Container for all controls |

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.Designer.cs:306-336]()

## Initialization and Lifecycle

### Constructor and Window State

The form is initialized with two constructors: a private parameterless constructor that sets up UI defaults, and a public constructor that accepts the data source:

```mermaid
flowchart TD
    Create["HexViewerForm Constructor<br/>(IBuffered target, string filePath)"]
    BaseInit["Private Constructor<br/>InitializeComponent()"]
    LoadSettings["Load Window Settings<br/>(Size, Location, State)"]
    LoadViewSettings["Load View Settings<br/>(ViewASCII, ViewByte)"]
    
    SetupEvents["Setup Event Handlers"]
    SetTarget["HexPanel.SetHexData(target)"]
    
    OffsetEvent["OffsetChangedEvent<br/>→ Update Status Bar"]
    ModifiedEvent["BufferModifiedEvent<br/>→ Enable Save Button"]
    TargetEvent["TargetChangedEvent<br/>→ Update Window Title"]
    
    Create --> BaseInit
    BaseInit --> LoadSettings
    LoadSettings --> LoadViewSettings
    LoadViewSettings --> SetupEvents
    
    SetupEvents --> OffsetEvent
    SetupEvents --> ModifiedEvent
    SetupEvents --> TargetEvent
    
    SetupEvents --> SetTarget
```

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:16-64]()

#### Window State Persistence

The form persists its window state using the Settings system:

| Setting | Property | Purpose |
|---------|----------|---------|
| `Settings.Default.HexViewerState` | `FormWindowState` | Window state (normal/maximized/minimized) |
| `Settings.Default.HexViewerSize` | `Size` | Window dimensions |
| `Settings.Default.HexViewerLocation` | `Point` | Window position on screen |
| `Settings.Default.HexViewer_ViewASCII` | `bool` | ASCII column visibility |
| `Settings.Default.HexViewer_ViewByte` | `bool` | Byte column visibility |

On form closing, state is saved back to settings:

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:22-27](), [UE Explorer/UI/Forms/HexViewerForm.cs:70-87]()

### Event Registration

The form registers three key event handlers with `HexPanel`:

1. **OffsetChangedEvent**: Updates status bar with current position and selection range
2. **BufferModifiedEvent**: Enables the Save menu item when buffer is modified
3. **TargetChangedEvent**: Updates window title with buffer ID and size label; controls edit menu availability

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:38-61]()

## Menu System

### File Menu Operations

The File menu provides integration with external hex editors:

```mermaid
graph LR
    FileMenu["File Menu"]
    OpenIn["Open In Submenu"]
    HexWorkshop["Hex Workshop"]
    ImHex["ImHex"]
    
    CheckPath["Check Application Path"]
    PromptUser["Prompt User for Path"]
    SaveConfig["Save Path to Program.Options"]
    LaunchApp["Launch External Editor<br/>with File + Offset + Size"]
    
    FileMenu --> OpenIn
    OpenIn --> HexWorkshop
    OpenIn --> ImHex
    
    HexWorkshop --> CheckPath
    ImHex --> CheckPath
    
    CheckPath -->|Not Found| PromptUser
    PromptUser --> SaveConfig
    CheckPath -->|Found| LaunchApp
    SaveConfig --> LaunchApp
```

#### Hex Workshop Integration

Command-line format: `HWorks32.exe "{filePath}" /GOTO:{pos} /SELECT:{size}`

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:303-342]()

#### ImHex Integration

Command-line format: `imhex.exe --open "{filePath}" --select 0x{pos:X} 0x{pos + size - 1:X}`

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:344-383]()

### Edit Menu Operations

The Edit menu provides buffer manipulation capabilities:

| Menu Item | Shortcut | Function | Condition |
|-----------|----------|----------|-----------|
| Permanently Save Modifications | `Ctrl+S` | `SaveModificationsToolStripMenuItem_Click` | Enabled when buffer modified |
| Export Binary File | `Ctrl+E` | `ExportBinaryFileToolStripMenuItem_Click` | Always enabled |
| Import Binary File | `Ctrl+I` | `ImportBinaryFileToolStripMenuItem_Click` | Always enabled |
| Dump Bytes | - | `CopyToolStripMenuItem_Click` | Always enabled |
| Dump Hex | - | `CopyAsViewToolStripMenuItem_Click` | Always enabled |
| Copy Address | - | `CopyAddressToolStripMenuItem_Click` | Always enabled |
| Copy Size | - | `CopySizeInHexToolStripMenuItem_Click` | Always enabled |
| Reload Buffer | `Ctrl+D` | `RedeserializeObjectOnlyUseAtOwnRiskToolStripMenuItem_Click` | Always enabled |
| Reload Package | `Ctrl+R` | `ReloadPackageToolStripMenuItem_Click` | Always enabled |

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.Designer.cs:132-146]()

#### Edit Menu Availability

The Edit menu is disabled for `UnrealPackage` targets to prevent corruption:

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:58-60]()

### View Menu Operations

| Menu Item | CheckOnClick | Function |
|-----------|--------------|----------|
| Show Byte | Yes | Toggle `HexPanel.DrawByte` |
| Show ASCII | Yes | Toggle `HexPanel.DrawASCII` |

Both settings persist to `Settings.Default` when changed.

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:89-101](), [UE Explorer/UI/Forms/HexViewerForm.Designer.cs:225-249]()

### Help Menu

Toggles visibility of the `FAQControl` panel:

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:288-291]()

## Buffer Manipulation Features

### Export Binary File

Exports the entire buffer to a file chosen by the user:

```mermaid
flowchart LR
    Export["Export Binary File"]
    ShowDialog["SaveFileDialog<br/>(FileName = BufferId)"]
    WriteFile["File.WriteAllBytes(path, buffer)"]
    
    Export --> ShowDialog
    ShowDialog -->|OK| WriteFile
```

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:172-179]()

### Import Binary File

Imports a binary file into the buffer with validation:

```mermaid
flowchart TD
    Import["Import Binary File"]
    ShowDialog["OpenFileDialog<br/>(FileName = BufferId)"]
    ReadFile["File.ReadAllBytes(path)"]
    ValidateLength["Validate buffer.Length == original.Length"]
    UpdateBuffer["HexPanel.Buffer = buffer<br/>HexPanel.Refresh()"]
    PromptSave["MessageBox: Save to file?"]
    SaveBuffer["ReplaceBuffer(target, buffer)"]
    ReloadObj["ReloadObject()"]
    
    Import --> ShowDialog
    ShowDialog -->|OK| ReadFile
    ReadFile --> ValidateLength
    ValidateLength -->|Length Mismatch| ShowError["Show Error Message"]
    ValidateLength -->|Valid| UpdateBuffer
    UpdateBuffer --> PromptSave
    PromptSave -->|Yes| SaveBuffer
    SaveBuffer --> ReloadObj
```

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:181-214]()

### Save Modifications

Permanently writes buffer modifications back to the package file on disk:

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:216-222]()

### Buffer Replacement Implementation

The `ReplaceBuffer` method writes modified bytes directly to the package file:

```mermaid
flowchart TD
    ReplaceBuffer["ReplaceBuffer(IBuffered target, byte[] newBuffer)"]
    OpenFile["FileStream.Open(packageFilePath, Write)"]
    Seek["Seek to target.GetBufferPosition()"]
    Write["Write newBuffer bytes"]
    Flush["Flush stream"]
    Success["Return true"]
    
    ReplaceBuffer --> OpenFile
    OpenFile --> Seek
    Seek --> Write
    Write --> Flush
    Flush --> Success
    
    OpenFile -->|IOException| ShowError["MessageBox.Show(error)"]
    ShowError --> Fail["Return false"]
```

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:267-286]()

## Clipboard Operations

### Copy Bytes (Dump Bytes)

Copies raw bytes as hex string with spaces: `"01 23 45 67 89 AB CD EF"`

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:103-106]()

### Copy as View (Dump Hex)

Copies a formatted hex dump view with offset, hex, and ASCII columns:

```
Offset    0  1  2  3  4  5  6  7  8  9  A  B  C  D  E  F   0 1 2 3 4 5 6 7 8 9 A B C D E F

00000000  01 23 45 67 89 AB CD EF 01 23 45 67 89 AB CD EF  .#Eg.....#Eg....
00000010  01 23 45 67 89 AB CD EF 01 23 45 67 89 AB CD EF  .#Eg.....#Eg....
```

The formatting constants are defined at [UE Explorer/UI/Forms/HexViewerForm.cs:110-117]() and the generation logic spans [UE Explorer/UI/Forms/HexViewerForm.cs:119-169]().

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:108-170]()

### Copy Address

Copies the buffer's file position in hexadecimal format: `"0x00001234"`

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:293-296]()

### Copy Size

Copies the buffer's size in hexadecimal format: `"0x00000100"`

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:298-301]()

## Reload Operations

### Reload Object (Reload Buffer)

Re-deserializes the current UObject by calling its `Load()` method, then refreshes the hex viewer:

```mermaid
flowchart TD
    ReloadBuffer["Reload Buffer Menu Item"]
    CheckType["Check if target is UObject"]
    CallLoad["obj.Load()"]
    Refresh["HexPanel.Reload()"]
    UpdateBuffer["ReplaceBuffer<br/>(sync with file)"]
    
    ReloadBuffer --> CheckType
    CheckType -->|Yes| CallLoad
    CallLoad --> Refresh
    Refresh --> UpdateBuffer
    
    CallLoad -->|Exception| ShowError["MessageBox.Show(error)"]
```

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:229-252]()

### Reload Package

Closes the current package tab and reopens it, closing the hex viewer in the process:

```mermaid
flowchart LR
    ReloadPackage["Reload Package Menu Item"]
    GetTab["Get tab from ProgramForm.Tabs"]
    CloseTab["ProgramForm.Tabs.CloseTab()"]
    LoadFile["ProgramForm.LoadFromFile()"]
    CloseForm["Close HexViewerForm"]
    
    ReloadPackage --> GetTab
    GetTab --> CloseTab
    CloseTab --> LoadFile
    LoadFile --> CloseForm
```

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:254-265]()

## Status Bar Information Display

The status bar displays three pieces of information in real-time:

### Buffer Size Display

Shows the total size of the buffer in hexadecimal format. Updated when target changes via `TargetChangedEvent`:

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:56]()

### Position Range Display

Shows the buffer's position range in the file as `"0x{start:X}:{end:X}"`. This represents where the buffer is located within the package file. Updated on `OffsetChangedEvent`:

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:40-41]()

### Selection Information Display

Shows the current selection range and length when bytes are selected:
- Format: `"0x{offset:X}:{end:X} (0x{length:X} | {length})"`
- Hidden when no selection is active (`selectedOffset == -1`)

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:43-44]()

## FAQ System

The `HexViewerFAQ` control provides embedded help documentation:

### HexViewerFAQ Component

A `UserControl` containing a read-only `TextBox` that displays FAQ content:

**Topics Covered:**
1. How to modify cells (double-click to activate editing)
2. Explanation of metadata types (Name, Object, Index, Struct)
3. How to save modifications
4. How to reload objects/packages

The FAQ is localized and supports both English and Dutch translations.

**Sources:** [UE Explorer/UI/Forms/HexViewerFAQ.Designer.cs:1-68](), [UE Explorer/UI/Forms/HexViewerFAQ.resx:138-160](), [UE Explorer/UI/Forms/HexViewerFAQ.nl.resx:121-142]()

## Integration with Main Application

### ProgramForm Integration

The form maintains a reference to the parent `ProgramForm` through the `Owner` property. This enables:

1. **Package Reloading**: Accessing the tabs collection to close and reopen package tabs
2. **File Path Management**: Storing the `_FilePath` field for file operations

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:257-263]()

### Settings Integration

Window state and view preferences are persisted through the `Settings.Default` singleton:

| Setting Key | Type | Usage |
|-------------|------|-------|
| `HexViewerState` | `FormWindowState` | Window state persistence |
| `HexViewerSize` | `Size` | Window dimensions |
| `HexViewerLocation` | `Point` | Screen position |
| `HexViewer_ViewASCII` | `bool` | ASCII column visibility |
| `HexViewer_ViewByte` | `bool` | Byte column visibility |

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:22-27](), [UE Explorer/UI/Forms/HexViewerForm.cs:72-86]()

### Program.Options Integration

External hex editor paths are stored in `Program.Options`:

- `Program.Options.HEXWorkshopAppPath` - Path to Hex Workshop executable
- `Program.Options.ImHexAppPath` - Path to ImHex executable

These are persisted via `Program.SaveConfig()` when the user sets them.

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:325-326](), [UE Explorer/UI/Forms/HexViewerForm.cs:366-367]()

## Error Handling

The form includes error handling for several operations:

| Operation | Exception Type | Handling |
|-----------|---------------|----------|
| Import Binary File | Length mismatch | Display message, abort import |
| Buffer Replacement | `IOException` | Display formatted error message |
| Object Reload | Generic `Exception` | Display formatted error message |
| External Editor Launch | App not found | Prompt for executable path |

**Sources:** [UE Explorer/UI/Forms/HexViewerForm.cs:191-194](), [UE Explorer/UI/Forms/HexViewerForm.cs:280-283](), [UE Explorer/UI/Forms/HexViewerForm.cs:247-251]()

---

# Page: Metadata and Structure Overlays

# Metadata and Structure Overlays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Forms/HexViewerControl.Designer.cs](UE Explorer/UI/Forms/HexViewerControl.Designer.cs)
- [UE Explorer/UI/Forms/HexViewerControl.cs](UE Explorer/UI/Forms/HexViewerControl.cs)
- [UE Explorer/UI/Forms/HexViewerControl.nl.resx](UE Explorer/UI/Forms/HexViewerControl.nl.resx)
- [UE Explorer/UI/Forms/HexViewerControl.resx](UE Explorer/UI/Forms/HexViewerControl.resx)
- [UE Explorer/UI/Forms/HexViewerPanel.cs](UE Explorer/UI/Forms/HexViewerPanel.cs)

</details>



## Purpose and Scope

This document describes the metadata and structure overlay system used by the Hex Viewer to annotate binary data with semantic information. The overlay system visually highlights byte regions with color-coded backgrounds and provides contextual information about data types, field names, and structure boundaries.

For information about the hex viewer's rendering and user interface components, see [5.1](#5.1). For information about dialog interactions and external hex editor integration, see [5.2](#5.2).

---

## Overview

The metadata overlay system transforms the hex viewer from a simple byte display into a structured data inspector. It provides three key capabilities:

1. **Visual Annotation**: Byte regions are color-coded based on their data type (int, float, name, object, etc.)
2. **Semantic Labeling**: Each region can be labeled with a field name and type description
3. **Interactive Inspection**: Users can hover over bytes to see their structural context and copy structured values

The system supports both **manual pattern definitions** (persisted in XML files) and **automatic pattern generation** (from UELib metadata like binary fields and bytecode tokens).

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:1-744]()

---

## Core Data Structures

### HexMetaInfo Class Hierarchy

```mermaid
classDiagram
    class HexMetaInfo {
        +List~BytesMetaInfo~ MetaInfoList
    }
    
    class BytesMetaInfo {
        +int Offset
        +int Size
        +int HoverSize
        +string Type
        +string Name
        +Color Color
        +IUnrealDecompilable Tag
    }
    
    HexMetaInfo "1" *-- "0..*" BytesMetaInfo : contains
    
    class HexViewerControl {
        -HexMetaInfo _Patterns
        +List~BytesMetaInfo~ PatternRegions
        +SetHexData(IBuffered)
        +InitializeMetaInfoFields()
        +GetCellStruct(int)
    }
    
    HexViewerControl "1" --> "1" HexMetaInfo : uses
```

The `HexMetaInfo` class serves as a container for all overlay patterns. Each pattern is represented by a `BytesMetaInfo` instance that defines:

| Property | Type | Purpose | Persisted |
|----------|------|---------|-----------|
| `Offset` | int | Absolute byte position in buffer | Yes |
| `Size` | int | Default size of the region in bytes | No* |
| `HoverSize` | int | Extended size shown on hover (for tokens) | No |
| `Type` | string | Type identifier (e.g., "int", "name", "Generated") | Yes |
| `Name` | string | Field or structure name | Yes |
| `Color` | Color | Background color for rendering | No* |
| `Tag` | IUnrealDecompilable | Associated UELib object reference | No |

\* Size and Color for user-defined types are derived from the Type string via `InitStructure()`.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:33-53](), [UE Explorer/UI/Forms/HexViewerControl.cs:55-57]()

---

## Pattern Generation Sources

### Source Type Overview

```mermaid
flowchart TB
    subgraph "Manual Sources"
        XML["XML Configuration File<br/>~/.../DataStructures/{pkg}/{obj}.xml"]
        UserDefine["User 'Apply Struct' Action<br/>Context Menu"]
    end
    
    subgraph "Automatic Sources"
        BinaryMeta["IBinaryData.BinaryMetaData<br/>UELib Field Tracking"]
        ByteCode["UStruct.ByteCodeManager<br/>Deserialized Tokens"]
        Exception["UObject.ThrownException<br/>Parse Error Region"]
    end
    
    subgraph "Processing"
        LoadConfig["LoadConfig()<br/>Deserialize from XML"]
        InitStructure["InitStructure()<br/>Map Type → Size + Color"]
        InitMetaFields["InitializeMetaInfoFields()<br/>Generate Auto Patterns"]
    end
    
    subgraph "Runtime Storage"
        PatternList["_Patterns.MetaInfoList<br/>List&lt;BytesMetaInfo&gt;"]
    end
    
    XML --> LoadConfig
    LoadConfig --> InitStructure
    InitStructure --> PatternList
    
    UserDefine --> PatternList
    
    BinaryMeta --> InitMetaFields
    ByteCode --> InitMetaFields
    Exception --> InitMetaFields
    InitMetaFields --> PatternList
    
    PatternList --> Render["HexLinePanel_Paint()<br/>Visual Rendering"]
```

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:462-474](), [UE Explorer/UI/Forms/HexViewerControl.cs:654-725]()

---

### XML Configuration Files

Manual patterns are persisted to per-object XML files. The path is constructed as:

```
{UserAppDataPath}/DataStructures/{PackageName}/{ObjectName}.xml
```

The XML schema serializes `HexMetaInfo` with only user-defined patterns (Type != "Generated"):

```xml
<HexMetaInfo>
  <MetaInfoList>
    <BytesMetaInfo>
      <Position>16</Position>
      <Type>int</Type>
      <Name>MyCustomField</Name>
    </BytesMetaInfo>
  </MetaInfoList>
</HexMetaInfo>
```

The `LoadConfig()` method deserializes this XML and calls `InitStructure()` to populate Size and Color based on the Type string.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:462-474](), [UE Explorer/UI/Forms/HexViewerControl.cs:537-553](), [UE Explorer/UI/Forms/HexViewerControl.cs:740-744]()

---

### Type-to-Structure Mapping

The `InitStructure()` method maps type strings to byte sizes and colors:

| Type String | Size (bytes) | Color | Purpose |
|-------------|--------------|-------|---------|
| "char" | 1 | Peru | Single character |
| "byte" | 1 | DarkBlue | Unsigned 8-bit |
| "code" | 1 | Blue | Bytecode instruction |
| "short" | 2 | MediumBlue | Signed 16-bit |
| "int" | 4 | DodgerBlue | Signed 32-bit |
| "float" | 4 | SlateBlue | IEEE 754 float |
| "long" | 8 | Purple | Signed 64-bit |
| "name" | 4 | Green | Unreal name index |
| "object" | 4 | DarkTurquoise | Unreal object reference* |
| "index" | 4 | MediumOrchid | Unreal compact index* |

\* These types have dynamic sizes in practice but default to 4 bytes.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:476-537]()

---

### Auto-Generated Patterns

#### From IBinaryData.BinaryMetaData

When a `UObject` implements `IBinaryData`, its `BinaryMetaData.Fields` collection provides field-level metadata. The `InitializeMetaInfoFields()` method creates patterns from these:

```csharp
foreach (var binaryField in binaryTarget.BinaryMetaData.Fields)
{
    int colorHash = binaryField.Field.GetHashCode() 
                    ^ (int)binaryField.Size 
                    ^ (binaryField.Value?.GetType().GetHashCode() ?? 1);
    _Patterns.MetaInfoList.Add(
        new HexMetaInfo.BytesMetaInfo
        {
            Offset = (int)binaryField.Offset,
            Size = (int)binaryField.Size,
            Type = "Generated",
            Color = NormalizeArgbToColor(colorHash),
            Name = binaryField.Field,
            Tag = binaryField
        }
    );
}
```

Each field gets a semi-transparent color derived from hashing its name, size, and value type. This ensures consistent colors for identical field names across objects.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:676-696](), [UE Explorer/UI/Forms/HexViewerControl.cs:727-735]()

---

#### From UStruct Bytecode Tokens

For `UStruct` objects with bytecode (functions/states), tokens from `ByteCodeManager.DeserializedTokens` are visualized:

```csharp
unStruct.ByteCodeManager.Deserialize();
foreach (var token in unStruct.ByteCodeManager.DeserializedTokens)
{
    _Patterns.MetaInfoList.Add(
        new HexMetaInfo.BytesMetaInfo
        {
            Offset = token.StoragePosition + (int)unStruct.ScriptOffset,
            Size = 1,  // Token opcode is 1 byte
            HoverSize = token.StorageSize,  // Full instruction size
            Type = "Generated",
            Color = NormalizeArgbToColor(token.GetHashCode()),
            Name = token.GetType().Name,
            Tag = token
        }
    );
}
```

Bytecode patterns have special behavior:
- **Size = 1**: Only the opcode byte is highlighted by default
- **HoverSize**: When hovering, the full instruction (including operands) is highlighted
- **Name**: Token class name (e.g., "EX_LocalVariable", "EX_Return")

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:698-724]()

---

#### From Exception Regions

If a `UObject` fails to deserialize (`ThrownException != null`), the error region is highlighted in red:

```csharp
if (uObject.ThrownException != null)
{
    _Patterns.MetaInfoList.Add(
        new HexMetaInfo.BytesMetaInfo
        {
            Offset = (int)uObject.ExceptionPosition,
            Size = (int)(uObject.ExportTable.SerialSize - uObject.ExceptionPosition),
            Type = uObject.ThrownException.GetType().Name,
            Color = Color.Red,
            Name = uObject.ThrownException.GetType().Name
        }
    );
}
```

This visually marks the point where parsing failed, making it easier to diagnose format issues.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:657-673]()

---

## Visual Rendering

### Pattern Rendering in Paint Handler

The `HexLinePanel_Paint()` method iterates through all visible bytes and applies pattern overlays:

```mermaid
flowchart LR
    ForEachByte["For each visible byte"] --> FindPatterns["Find overlapping patterns<br/>in _Patterns.MetaInfoList"]
    FindPatterns --> CheckHover{"Is hovered<br/>pattern?"}
    CheckHover -->|Yes| UseHoverSize["Use HoverSize<br/>(for tokens)"]
    CheckHover -->|No| UseNormalSize["Use Size"]
    UseHoverSize --> DrawRect["Draw semi-transparent<br/>colored rectangle"]
    UseNormalSize --> DrawRect
    DrawRect --> DrawBorder{"Is byte<br/>hovered?"}
    DrawBorder -->|Yes| DrawBorderLines["Draw border lines<br/>(top, bottom, left, right)"]
    DrawBorder -->|No| NextByte["Next byte"]
    DrawBorderLines --> NextByte
```

Key rendering behaviors:

1. **Overlapping Patterns**: Multiple patterns can cover the same byte. All are rendered, with later patterns drawing on top.
2. **Hover Highlighting**: When hovering a bytecode token, its full instruction size is shown by checking `hoveredMetaItem == pattern`.
3. **Border Drawing**: The hovered pattern region gets a black border to clearly delineate boundaries.
4. **Token Visual**: Bytecode tokens render at half-height (50% of cell height) to distinguish them from data fields.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:900-956]()

---

### Color Normalization

The `NormalizeArgbToColor()` method creates semi-transparent colors from hash codes:

```csharp
private Color NormalizeArgbToColor(int argb)
{
    const float min = 68f;
    const float max = 255 - min;
    var r = (int)(((argb >> 16) & byte.MaxValue) / 255f * max + min);
    var g = (int)(((argb >> 8) & byte.MaxValue) / 255f * max + min);
    var b = (int)((argb & byte.MaxValue) / 255f * max + min);
    return Color.FromArgb(60, r, g, b);  // Alpha = 60 for transparency
}
```

This ensures:
- All colors have 60/255 alpha for subtle backgrounds
- RGB channels are clamped to [68, 255] for readability
- Same hash produces same color consistently

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:727-735]()

---

## User Interactions

### Context Menu Operations

The context menu (`Context_Structure`) provides pattern-related operations:

```mermaid
flowchart TB
    RightClick["Right-click on cell"] --> Menu["Context Menu Opens"]
    Menu --> CheckStruct{"Cell in<br/>pattern region?"}
    
    CheckStruct -->|Yes| StructOps["Enable 'Struct' operations"]
    CheckStruct -->|No| CellOps["Only 'Cell' operations"]
    
    StructOps --> StructActions["• Edit Struct Value<br/>• Copy Struct Name<br/>• Copy Struct Value<br/>• Copy Struct Size<br/>• Remove Struct"]
    CellOps --> CellActions["• Edit Cell<br/>• Copy Cell<br/>• Copy Hex Value<br/>• Copy Hex Offset<br/>• Copy Decimal Value<br/>• Copy Decimal Offset"]
    
    CellActions --> ApplyStruct["• Apply Struct<br/>(Define new pattern)"]
```

Menu items are conditionally enabled based on whether a pattern exists at the clicked position. Items tagged with "Struct" in the designer require a pattern at the current offset.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.Designer.cs:91-99](), [UE Explorer/UI/Forms/HexViewerControl.cs:1348-1365]()

---

### Pattern Lookup

The `GetCellStruct()` method finds the pattern containing a given byte offset:

```csharp
private HexMetaInfo.BytesMetaInfo? GetCellStruct(int cellIndex)
{
    if (cellIndex == -1) return null;
    
    var cellStruct = _Patterns.MetaInfoList.Find(pattern =>
        cellIndex >= pattern.Offset && 
        cellIndex <= pattern.Offset + pattern.Size);
    
    return cellStruct;
}
```

This is used extensively for:
- Enabling/disabling context menu items
- Tooltip display (showing field name and value)
- Copy operations (copying structured data)
- Hover highlighting

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:612-623]()

---

### Applying Custom Structures

Users can manually define patterns via the "Apply Struct" context menu:

1. **User Input**: A dialog prompts for Type, Name, and Size
2. **Pattern Creation**: A new `BytesMetaInfo` is added at the selected offset
3. **Color Assignment**: `InitStructure()` assigns color based on the Type string
4. **Persistence**: The pattern is saved to the XML configuration file

Manual patterns coexist with auto-generated ones, with "Generated" patterns excluded from XML serialization.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:1527-1577]()

---

## Pattern Lifecycle

### Complete Flow Diagram

```mermaid
flowchart TB
    subgraph "Initialization"
        SetData["SetHexData(IBuffered)<br/>Called when buffer loaded"]
        CheckXML{"XML config<br/>exists?"}
        LoadXML["LoadConfig()<br/>Deserialize manual patterns"]
        InitMeta["InitializeMetaInfoFields()<br/>Generate auto patterns"]
    end
    
    subgraph "Runtime State"
        PatternList["_Patterns.MetaInfoList<br/>Active patterns"]
    end
    
    subgraph "User Actions"
        ApplyStruct["Apply Struct<br/>defineStructToolStripMenuItem_Click"]
        RemoveStruct["Remove Struct<br/>removeStructToolStripMenuItem_Click"]
        Reload["Reload()<br/>Clear and regenerate"]
    end
    
    subgraph "Persistence"
        SaveXML["SaveConfig()<br/>Serialize to XML<br/>(excludes 'Generated')"]
    end
    
    SetData --> CheckXML
    CheckXML -->|Yes| LoadXML
    CheckXML -->|No| InitMeta
    LoadXML --> InitMeta
    InitMeta --> PatternList
    
    ApplyStruct --> PatternList
    PatternList --> SaveXML
    
    RemoveStruct --> PatternList
    PatternList --> SaveXML
    
    Reload --> InitMeta
```

### Reload Mechanism

The `Reload()` method clears all patterns and regenerates auto patterns:

```csharp
public void Reload()
{
    _Patterns.MetaInfoList.Clear();
    InitializeMetaInfoFields();
}
```

This is useful when:
- Reloading an object after UELib updates
- Switching between different deserialization modes
- Debugging pattern generation issues

Manual patterns from XML are **not** restored by `Reload()` - only auto-generated patterns are recreated.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:648-652](), [UE Explorer/UI/Forms/HexViewerControl.cs:654-725]()

---

## Integration with SelectionDataGridView

The right panel (`SelectionDataGridView`) displays structured interpretations of selected bytes. When patterns are present, additional rows show:

- **Struct**: The pattern parsed as its defined type (uses `HexPatternParser`)

The parser system references patterns to interpret multi-byte values according to their type definitions. This provides a bridge between the visual overlay and data interpretation.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:233-241](), [UE Explorer/UI/Forms/HexViewerControl.cs:1788-1885]()

---

## Summary

The metadata and structure overlay system transforms the hex viewer into a semantic data inspector through:

1. **Dual Source Model**: Manual XML-persisted patterns + auto-generated UELib patterns
2. **Visual Annotation**: Color-coded byte regions with type-specific colors
3. **Interactive Feedback**: Hover highlighting and contextual menus
4. **Structured Export**: Copy operations that understand data types
5. **Token Visualization**: Special handling for bytecode with hover expansion

This system is essential for understanding complex binary structures in Unreal packages, especially when debugging deserialization issues or reverse-engineering unknown object types.

**Sources:** [UE Explorer/UI/Forms/HexViewerControl.cs:1-2050]()

---

# Page: Script Editor

# Script Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Tabs/TextEditorPanel.xaml](UE Explorer/UI/Tabs/TextEditorPanel.xaml)
- [UE Explorer/UI/Tabs/TextEditorPanel.xaml.cs](UE Explorer/UI/Tabs/TextEditorPanel.xaml.cs)
- [UE Explorer/UI/Tabs/UC_UClassFile.cs](UE Explorer/UI/Tabs/UC_UClassFile.cs)

</details>



## Purpose and Scope

The Script Editor provides functionality for viewing and editing UnrealScript source files (`.uc` and `.uci` extensions) within UE Explorer. This component implements a standalone text editor tab that leverages the AvalonEdit WPF library for rich text editing capabilities including syntax highlighting, line numbering, and search functionality.

For information about viewing decompiled UnrealScript from binary packages, see [Decompilation System](#4.3). For information about the general tab management system, see [Tab Management](#8).

---

## Component Architecture

The Script Editor consists of three primary components that bridge Windows Forms and WPF technologies:

```mermaid
graph TB
    subgraph "Windows Forms Layer"
        UC_UClassFile["UC_UClassFile<br/>(UserControl_Tab)"]
        TableLayoutPanel["TableLayoutPanel<br/>_EditorLayout"]
        ElementHost["ElementHost<br/>_WpfHost"]
    end
    
    subgraph "WPF Layer"
        TextEditorPanel["TextEditorPanel<br/>(UserControl)"]
        AvalonTextEditor["AvalonEdit.TextEditor<br/>Third-party component"]
        SearchPanel["SearchPanel<br/>Built-in search UI"]
    end
    
    subgraph "Configuration"
        XSHDFile["UnrealScript.xshd<br/>Syntax definition"]
        SyntaxHighlighting["IHighlightingDefinition<br/>Loaded syntax rules"]
    end
    
    UC_UClassFile --> TableLayoutPanel
    TableLayoutPanel --> ElementHost
    ElementHost --> TextEditorPanel
    TextEditorPanel --> AvalonTextEditor
    SearchPanel --> AvalonTextEditor
    
    XSHDFile --> SyntaxHighlighting
    SyntaxHighlighting --> AvalonTextEditor
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:9-24](), [UE Explorer/UI/Tabs/TextEditorPanel.xaml:1-29](), [UE Explorer/UI/Tabs/TextEditorPanel.xaml.cs:9-18]()

### Component Responsibilities

| Component | Type | Responsibility |
|-----------|------|----------------|
| `UC_UClassFile` | Windows Forms UserControl | Top-level container, inherits from `UserControl_Tab` to integrate with tab system |
| `ElementHost` | WinForms-WPF Bridge | Hosts WPF content (`_WpfHost`) within Windows Forms layout |
| `TableLayoutPanel` | Layout Manager | Manages editor layout (`_EditorLayout`) with docking |
| `TextEditorPanel` | WPF UserControl | Wrapper for AvalonEdit control with context menu |
| `TextEditor` | AvalonEdit Component | Provides actual text editing, syntax highlighting, line numbers |
| `SearchPanel` | AvalonEdit Feature | Built-in search functionality registered to text editor |

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:11-16](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:51-94]()

---

## Initialization and File Loading

The Script Editor follows a two-phase initialization process to load files and configure syntax highlighting:

```mermaid
sequenceDiagram
    participant Tab as TabsCollection
    participant UC as UC_UClassFile
    participant Host as ElementHost
    participant Panel as TextEditorPanel
    participant Editor as TextEditor
    participant FS as File System
    
    Tab->>UC: Constructor()
    UC->>UC: InitializeComponent()
    UC->>Host: Create _WpfHost
    UC->>Panel: Create _MyTextEditor1
    Host->>Panel: Set as Child
    
    Tab->>UC: Load event
    UC->>FS: Check UnrealScript.xshd exists
    FS-->>UC: File path
    UC->>Editor: Load syntax highlighting
    Editor->>Editor: Apply XSHD definition
    
    Tab->>UC: PostInitialize()
    UC->>Editor: Set IsReadOnly = false
    UC->>Editor: Load(FileName)
    Editor->>FS: Read file content
    FS-->>Editor: File text
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:21-49]()

### Initialization Phases

#### Phase 1: Control Construction [UC_UClassFile.cs:51-94]()

The `InitializeComponent()` method creates the Windows Forms hierarchy:
- Creates `ElementHost` instance (`_WpfHost`) with docking set to `Fill`
- Instantiates `TextEditorPanel` (`_MyTextEditor1`) and assigns it as the `ElementHost.Child`
- Configures `TableLayoutPanel` layout with 2 rows (2.91% header space, 97.09% editor space)

#### Phase 2: Load Event [UC_UClassFile.cs:26-43]()

During the `UC_UClassFile_Load` event handler:
1. Constructs path to syntax definition: `Application.StartupPath/Config/UnrealScript.xshd`
2. Validates file existence
3. Loads XSHD syntax definition using `HighlightingLoader.Load()` with `XmlTextReader`
4. Assigns loaded `IHighlightingDefinition` to `TextEditor.SyntaxHighlighting` property
5. Exception handling displays error dialog on malformed XSHD files

#### Phase 3: Post-Initialization [UC_UClassFile.cs:45-49]()

The `PostInitialize()` method finalizes setup:
- Sets `TextEditor.IsReadOnly = false` to enable editing (default is read-only)
- Calls `TextEditor.Load(FileName)` to load file contents from disk

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:26-49]()

---

## Syntax Highlighting System

Syntax highlighting is provided through AvalonEdit's extensible highlighting framework using XSHD (eXtensible Syntax Highlighting Definition) XML files.

```mermaid
graph LR
    subgraph "Configuration File"
        XSHD["UnrealScript.xshd<br/>XML definition"]
    end
    
    subgraph "AvalonEdit Framework"
        Loader["HighlightingLoader.Load()"]
        Manager["HighlightingManager.Instance"]
        Definition["IHighlightingDefinition<br/>Syntax rules object"]
    end
    
    subgraph "Text Editor"
        Editor["TextEditor component"]
        Renderer["Syntax colorization"]
    end
    
    XSHD --> Loader
    Manager --> Loader
    Loader --> Definition
    Definition --> Editor
    Editor --> Renderer
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:28-42]()

### XSHD File Loading Process

The syntax highlighting loading sequence [UC_UClassFile.cs:28-42]():

1. **Path Construction**: `Path.Combine(Application.StartupPath, "Config", "UnrealScript.xshd")`
2. **Existence Check**: `File.Exists(langPath)` validates file availability
3. **XML Parsing**: Creates `XmlTextReader` to parse XSHD file
4. **Highlighting Loading**: `HighlightingLoader.Load()` converts XML to `IHighlightingDefinition`
5. **Assignment**: Sets `_MyTextEditor1.TextEditor.SyntaxHighlighting` property
6. **Error Handling**: Try-catch block shows `ExceptionDialog` for loading failures

### TextEditor Visual Configuration

The TextEditor component is configured through XAML attributes [TextEditorPanel.xaml:10-18]():

| Property | Value | Purpose |
|----------|-------|---------|
| `ShowLineNumbers` | `True` | Displays line numbers in left margin |
| `IsReadOnly` | `True` | Default read-only mode (changed to false in PostInitialize) |
| `FontFamily` | `"Consolas"` | Monospace font for code |
| `FontSize` | `"10pt"` | Fixed font size |
| `Background` | `SystemColors.InfoBrushKey` | System theme background color |
| `Foreground` | `SystemColors.InfoTextBrushKey` | System theme text color |
| `Padding` | `"4,4,4,4"` | Inner padding around text area |

**Sources:** [UE Explorer/UI/Tabs/TextEditorPanel.xaml:10-18]()

---

## Text Editing Capabilities

The TextEditor provides standard text editing functionality through the AvalonEdit component with programmatic read/write access.

```mermaid
graph TB
    subgraph "Edit Operations"
        Edit["User Types/Edits"]
        Selection["Text Selection"]
        Caret["Caret Movement"]
    end
    
    subgraph "TextEditor Component"
        TextProp["Text Property"]
        CaretOffset["CaretOffset Property"]
        Document["TextArea.Document"]
        Modified["IsModified Flag"]
    end
    
    subgraph "File Operations"
        Load["Load(fileName)"]
        Save["Save(fileName)"]
        FileIO["File System I/O"]
    end
    
    Edit --> TextProp
    Selection --> CaretOffset
    Caret --> CaretOffset
    
    TextProp --> Modified
    Document --> TextProp
    
    Load --> FileIO
    Save --> FileIO
    FileIO --> TextProp
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:45-49](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:96-99]()

### Read/Write Mode Control

The editor's editability is controlled through the `IsReadOnly` property:
- **Default State**: Set to `true` in XAML [TextEditorPanel.xaml:10]()
- **Script Editor Mode**: Changed to `false` in `PostInitialize()` [UC_UClassFile.cs:47]() to allow editing
- **Decompiled Code Mode**: Remains `true` when displaying decompiled UnrealScript (used elsewhere)

### File I/O Operations

#### Loading Files [UC_UClassFile.cs:48]()
- Calls `TextEditor.Load(FileName)` 
- AvalonEdit handles file reading and encoding detection
- Populates `TextEditor.Text` property with file contents

#### Saving Files [UC_UClassFile.cs:96-99]()
- Override of `TabSave()` from `UserControl_Tab` base class
- Calls `TextEditor.Save(FileName)` to persist changes
- Preserves file encoding from original load operation

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:45-49](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:96-99]()

---

## Search and Find Functionality

The Script Editor implements two distinct search mechanisms: AvalonEdit's built-in search panel and a custom find dialog.

```mermaid
graph TB
    subgraph "Built-in Search (AvalonEdit)"
        SearchPanel["SearchPanel.Install()"]
        Commands["RegisterCommands()"]
        CommandBindings["TextEditor.CommandBindings"]
    end
    
    subgraph "Custom Find Dialog"
        TabFind["TabFind() Override"]
        FindDialog["FindDialog Instance"]
        EditorUtil["EditorUtil.FindText()"]
    end
    
    subgraph "Search Operations"
        IndexOf["String.IndexOf()"]
        GetLocation["Document.GetLocation()"]
        ScrollTo["ScrollTo(line, column)"]
        Select["Select(offset, length)"]
        UpdateCaret["CaretOffset Update"]
    end
    
    SearchPanel --> Commands
    Commands --> CommandBindings
    
    TabFind --> FindDialog
    FindDialog --> EditorUtil
    EditorUtil --> IndexOf
    IndexOf --> GetLocation
    GetLocation --> ScrollTo
    GetLocation --> Select
    Select --> UpdateCaret
```

**Sources:** [UE Explorer/UI/Tabs/TextEditorPanel.xaml.cs:15-16](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:101-107](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:112-138]()

### Built-in Search Panel

Initialized in `TextEditorPanel` constructor [TextEditorPanel.xaml.cs:15-16]():
```
var searchPanel = SearchPanel.Install(TextEditor);
searchPanel.RegisterCommands(TextEditor.CommandBindings);
```

This provides AvalonEdit's standard search UI activated by keyboard shortcuts (typically Ctrl+F).

### Custom Find Dialog

The `TabFind()` override [UC_UClassFile.cs:101-107]() provides integration with UE Explorer's unified find system:
- Creates `FindDialog` instance with `_MyTextEditor1` as parameter
- Shows modal dialog via `ShowDialog()`
- Find logic delegates to `EditorUtil.FindText()` static method

### Find Algorithm Implementation

The `EditorUtil.FindText()` method [UC_UClassFile.cs:112-138]() implements case-insensitive search with wrap-around:

#### Search Logic Flow

1. **Initialize**: Get `currentIndex` from `CaretOffset` [UC_UClassFile.cs:116]()
2. **Bounds Check**: Return early if caret is beyond text length [UC_UClassFile.cs:117-118]()
3. **Search Forward**: Use `IndexOf(text, currentIndex, StringComparison.OrdinalIgnoreCase)` [UC_UClassFile.cs:121]()
4. **Wrap Around**: If not found (`textIndex == -1`), reset to index 0 and retry once [UC_UClassFile.cs:122-130]()
5. **No Match**: Return if still not found after wrap-around [UC_UClassFile.cs:125-126]()
6. **Navigate**: Get line/column position via `Document.GetLocation(textIndex)` [UC_UClassFile.cs:132]()
7. **Display**: Call `ScrollTo(line.Line, line.Column)` to bring match into view [UC_UClassFile.cs:134]()
8. **Highlight**: Call `Select(textIndex, text.Length)` to highlight matched text [UC_UClassFile.cs:135]()
9. **Update Caret**: Set `CaretOffset` to end of match for next search [UC_UClassFile.cs:137]()

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:110-139]()

---

## Context Menu Features

The TextEditor includes a context menu with search and navigation options defined in XAML.

```mermaid
graph LR
    subgraph "Context Menu Items"
        Copy["copy<br/>Copy selected text"]
        SearchDoc["searchDocument<br/>Find in current file"]
        SearchPkg["searchPackage<br/>Search in classes"]
        SearchObj["searchObject<br/>Search as object"]
        SearchWiki["searchWiki<br/>Search UnrealWiki"]
    end
    
    subgraph "Menu Item Properties"
        Header["Header attribute<br/>Display text"]
        Name["Name attribute<br/>Code reference"]
    end
    
    Copy --> Header
    SearchDoc --> Header
    SearchPkg --> Header
    SearchObj --> Header
    SearchWiki --> Header
    
    Copy --> Name
    SearchDoc --> Name
    SearchPkg --> Name
    SearchObj --> Name
    SearchWiki --> Name
```

**Sources:** [UE Explorer/UI/Tabs/TextEditorPanel.xaml:19-27]()

### Context Menu Items

Defined in XAML [TextEditorPanel.xaml:19-27]():

| Name | Header Text | Purpose |
|------|-------------|---------|
| `copy` | "Copy" | Copy selected text to clipboard |
| `searchDocument` | "Search in document" | Find text within current file |
| `searchPackage` | "Search in classes" | Search across all classes in package |
| `searchObject` | "Search as object" | Look up selected text as object name |
| `searchWiki` | "Search UnrealWiki" | Open UnrealWiki with selected term |

### Context Menu Structure

The context menu is attached to the TextEditor component [TextEditorPanel.xaml:19-27]():
- Defined as `<avalonedit:TextEditor.ContextMenu>` nested element
- Contains `<ContextMenu Name="contextMenu">` with child `<MenuItem>` elements
- Each menu item specifies both `Header` (display text) and `Name` (programmatic identifier)

**Note**: The menu item handlers are defined in code-behind or event bindings not visible in the provided files. These items provide integration points for broader UE Explorer search functionality.

**Sources:** [UE Explorer/UI/Tabs/TextEditorPanel.xaml:19-27]()

---

## Save Operations

The Script Editor implements tab save functionality through the `UserControl_Tab` base class interface.

```mermaid
sequenceDiagram
    participant User
    participant TabSystem as TabsCollection
    participant UC as UC_UClassFile
    participant Editor as TextEditor
    participant FS as File System
    
    User->>TabSystem: Ctrl+S or File > Save
    TabSystem->>UC: TabSave() override
    UC->>Editor: Save(FileName)
    Editor->>Editor: Check IsModified flag
    Editor->>FS: Write to FileName
    FS-->>Editor: Write complete
    Editor->>Editor: Clear IsModified flag
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:96-99]()

### TabSave Implementation

The `TabSave()` method [UC_UClassFile.cs:96-99]() overrides the virtual method from `UserControl_Tab`:

```
public override void TabSave()
{
    _MyTextEditor1.TextEditor.Save(FileName);
}
```

### Save Behavior

- **File Path**: Uses the `FileName` property set during initialization [UC_UClassFile.cs:11]()
- **AvalonEdit Handling**: Delegates to AvalonEdit's `Save()` method which handles:
  - Encoding preservation from original file
  - Modified flag management
  - Atomic file writing
  - Error handling for I/O exceptions

### Integration with Tab System

The save operation integrates with UE Explorer's tab system:
- Tab system tracks modified state through AvalonEdit's `IsModified` property
- Save triggers can come from menu commands, keyboard shortcuts, or tab close operations
- Modified indicator typically displayed in tab title (implementation in tab system)

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:96-99](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:11]()

---

## Integration with Tab System

The Script Editor participates in UE Explorer's tab management system as a specialized tab type.

```mermaid
graph TB
    subgraph "Tab Base Class"
        UserControlTab["UserControl_Tab<br/>Abstract base"]
        TabSave["TabSave() virtual"]
        TabFind["TabFind() virtual"]
    end
    
    subgraph "Script Editor Implementation"
        UC_UClassFile["UC_UClassFile<br/>: UserControl_Tab"]
        TabSaveImpl["TabSave() override<br/>Saves to FileName"]
        TabFindImpl["TabFind() override<br/>Shows FindDialog"]
    end
    
    subgraph "Tab System Management"
        TabsCollection["TabsCollection<br/>Tab container"]
        ITabComponent["ITabComponent<br/>Tab interface"]
    end
    
    subgraph "Properties"
        FileName["FileName property<br/>File path storage"]
        Constructor["UC_UClassFile()<br/>Initialization"]
        PostInit["PostInitialize()<br/>File loading"]
    end
    
    UserControlTab --> UC_UClassFile
    TabSave --> TabSaveImpl
    TabFind --> TabFindImpl
    
    UC_UClassFile --> TabSaveImpl
    UC_UClassFile --> TabFindImpl
    UC_UClassFile --> FileName
    UC_UClassFile --> Constructor
    UC_UClassFile --> PostInit
    
    TabsCollection --> ITabComponent
    ITabComponent --> UC_UClassFile
```

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:9-24](), [UE Explorer/UI/Tabs/UC_UClassFile.cs:96-107]()

### Tab Lifecycle Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| Constructor | Creates component hierarchy | [UC_UClassFile.cs:21-24]() |
| `Load` event | Configures syntax highlighting | [UC_UClassFile.cs:26-43]() |
| `PostInitialize()` | Loads file into editor | [UC_UClassFile.cs:45-49]() |
| `TabSave()` | Persists changes to disk | [UC_UClassFile.cs:96-99]() |
| `TabFind()` | Opens find dialog | [UC_UClassFile.cs:101-107]() |

### Tab Properties

- **FileName**: String property storing absolute path to loaded file [UC_UClassFile.cs:11]()
- Set by tab creation code before `PostInitialize()` is called
- Used by both `PostInitialize()` and `TabSave()` for file operations

### Tab System Interaction

The Script Editor integrates with the broader tab system (see [Tab Management](#8)) by:
1. Inheriting from `UserControl_Tab` base class [UC_UClassFile.cs:9]()
2. Implementing required virtual methods (`TabSave`, `TabFind`)
3. Participating in tab lifecycle through Load event and PostInitialize
4. Supporting tab-level commands (save, find) through base class interface

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:9-109]()

---

## Summary

The Script Editor (`UC_UClassFile`) provides a specialized tab type for editing UnrealScript source files within UE Explorer. Key architectural characteristics:

- **Technology Bridge**: Uses `ElementHost` to embed WPF-based AvalonEdit within Windows Forms application
- **Syntax Highlighting**: Loads XSHD definition files for UnrealScript syntax colorization
- **Dual Search**: Provides both built-in AvalonEdit search and custom FindDialog integration
- **Tab Integration**: Implements `UserControl_Tab` interface for unified tab management
- **File Operations**: Handles loading and saving through AvalonEdit's built-in file I/O

The component is relatively simple compared to the Package Explorer [Package Explorer](#4), focusing on text editing rather than binary parsing and decompilation. Its primary value is providing a consistent editing experience for external UnrealScript files within the same application used for package inspection.

**Sources:** [UE Explorer/UI/Tabs/UC_UClassFile.cs:1-141](), [UE Explorer/UI/Tabs/TextEditorPanel.xaml:1-29](), [UE Explorer/UI/Tabs/TextEditorPanel.xaml.cs:1-20]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/App.config](UE Explorer/App.config)
- [UE Explorer/Program.cs](UE Explorer/Program.cs)
- [UE Explorer/Properties/Settings.Designer.cs](UE Explorer/Properties/Settings.Designer.cs)
- [UE Explorer/Properties/Settings.settings](UE Explorer/Properties/Settings.settings)
- [UE Explorer/UI/Tabs/UC_Options.Designer.cs](UE Explorer/UI/Tabs/UC_Options.Designer.cs)
- [UE Explorer/UI/Tabs/UC_Options.cs](UE Explorer/UI/Tabs/UC_Options.cs)
- [UE Explorer/UI/Tabs/UC_Options.nl.resx](UE Explorer/UI/Tabs/UC_Options.nl.resx)
- [UE Explorer/UI/Tabs/UC_Options.resx](UE Explorer/UI/Tabs/UC_Options.resx)

</details>



The Configuration System manages all user preferences, application settings, and persistent state in UE Explorer. This system handles three distinct configuration storage mechanisms: XML-serialized user preferences (`UEExplorerConfig.xml`), .NET application settings (`App.config` and `Settings.Default`), and Windows Registry entries for file associations. The system also provides a unified UI through `UC_Options` for editing most user-configurable settings.

For information about resource localization and string management, see [Resource Management and Localization](#10).

## Configuration Architecture

UE Explorer uses a multi-tiered configuration architecture with different scopes and persistence mechanisms:

```mermaid
graph TB
    subgraph "Configuration Sources"
        AppConfig["App.config<br/>Build-time Constants<br/>DPI Settings, Framework Version"]
        XMLSettings["UEExplorerConfig.xml<br/>XMLSettings Class<br/>User Preferences"]
        DotNetSettings["Settings.Default<br/>Auto-generated Properties<br/>Window State, UI Layout"]
        Registry["Windows Registry<br/>File Associations<br/>.upk, .u, .usx, etc."]
    end
    
    subgraph "Program.cs Entry Point"
        LoadConfig["LoadConfig()<br/>Line 165-223"]
        SaveConfig["SaveConfig()<br/>Line 275-285"]
        OptionsInstance["Program.Options<br/>XMLSettings Instance<br/>Line 163"]
    end
    
    subgraph "Runtime Configuration Objects"
        UnrealConfig["UELib.UnrealConfig<br/>Decompiler Settings<br/>Applied from XMLSettings"]
        SettingsDefault["Settings.Default<br/>Window Positions<br/>Splitter Distances"]
    end
    
    subgraph "User Interface"
        UCOptions["UC_Options<br/>Settings Editor Tab<br/>GroupBoxes per Category"]
    end
    
    XMLSettings -->|"Deserialize XML"| LoadConfig
    LoadConfig -->|"Creates Instance"| OptionsInstance
    OptionsInstance -->|"Applies To"| UnrealConfig
    
    AppConfig -.->|"Defines Schema"| DotNetSettings
    DotNetSettings -->|"Direct Access"| SettingsDefault
    
    UCOptions -->|"Reads From"| OptionsInstance
    UCOptions -->|"Reads From"| SettingsDefault
    UCOptions -->|"Modifies"| OptionsInstance
    SaveConfig -->|"Serializes to XML"| XMLSettings
    
    UCOptions -->|"Can Trigger"| Registry
```

**Configuration Source Summary**

| Configuration Source | Storage Location | Scope | Modified By | Format |
|---------------------|------------------|-------|-------------|--------|
| `App.config` | Application directory | Application-wide | Developer (build-time) | XML |
| `UEExplorerConfig.xml` | `%AppData%\...\UEExplorerConfig.xml` | User preferences | `UC_Options`, `Program` | XML Serialization |
| `Settings.Default` | User.config (auto-managed) | UI state | Window forms, controls | .NET Settings |
| Registry | `HKCR\UEExplorer.AnyUnrealFile` | File associations | `UC_Options` | Registry keys |

Sources: [UE Explorer/Program.cs:155-287](), [UE Explorer/App.config:1-69](), [UE Explorer/Properties/Settings.Designer.cs:1-159]()

## XMLSettings Class

The `XMLSettings` class is the primary configuration object, serialized to `UEExplorerConfig.xml`. It is accessed globally through `Program.Options`.

### Configuration Properties

**Decompiler Output Settings**
- `bSuppressComments` (bool): Hide decompilation comments like `// End:0x00`
- `PreBeginBracket` (string): Format string for opening bracket placement (e.g., `%NEWLINE%{0}`)
- `PreEndBracket` (string): Format string for closing bracket placement
- `Indention` (int): Number of spaces per indentation level

**Package Initialization Flags**
- `InitFlags` (UnrealPackage.InitFlags enum): Controls package loading behavior
  - `Deserialize`: Whether to deserialize object properties
  - `Link`: Whether to link (connect) object references
  - `RegisterClasses`: Whether to register class definitions

**Native Table Configuration**
- `NTLPath` (string): Name of the Native Table List file to use (e.g., "UT3")
- Native tables map bytecode function indices to actual function names

**Version Override Settings**
- `bForceVersion` (bool): Enable forced package version
- `Version` (ushort): Package version to simulate (0-65535)
- `bForceLicenseeMode` (bool): Enable forced licensee mode
- `LicenseeMode` (ushort): Licensee mode value to simulate

**Variable Type Definitions**
- `VariableTypes` (List<string>): Array property type mappings in format `"Package.Class.Property:PropertyType"`
  - Example: `"Engine.Actor.Skins:ObjectProperty"`
  - Used to correctly decompile dynamic array contents

**Third-Party Integration**
- `UEModelAppPath` (string): Path to UE Model Viewer executable for mesh/texture viewing

Sources: [UE Explorer/Program.cs:163-287](), [UE Explorer/UI/Tabs/UC_Options.cs:23-122]()

## Configuration Lifecycle

```mermaid
sequenceDiagram
    participant Startup as "Program.Main"
    participant LoadConfig as "Program.LoadConfig()"
    participant XML as "UEExplorerConfig.xml"
    participant Options as "Program.Options"
    participant UELibConfig as "UELib.UnrealConfig"
    participant UCOptions as "UC_Options Tab"
    
    Startup->>LoadConfig: Call at startup
    LoadConfig->>XML: Check File.Exists()
    alt File Exists
        LoadConfig->>XML: XmlSerializer.Deserialize()
        XML-->>LoadConfig: XMLSettings object
    else File Not Found
        LoadConfig->>LoadConfig: new XMLSettings()
        LoadConfig->>XML: SaveConfig() - create default
    end
    
    LoadConfig->>Options: Assign to Program.Options
    LoadConfig->>UELibConfig: Apply settings
    Note over UELibConfig: UnrealConfig.SuppressComments<br/>UnrealConfig.PreBeginBracket<br/>UnrealConfig.Indention
    LoadConfig->>UELibConfig: CopyVariableTypes()
    
    UCOptions->>Options: Read for display
    UCOptions->>UCOptions: User edits settings
    UCOptions->>Options: Button_Save_Click()
    UCOptions->>XML: Program.SaveConfig()
    UCOptions->>UELibConfig: Re-apply settings
```

### Load Sequence

[UE Explorer/Program.cs:165-223]()

1. **Deserialization**: `LoadConfig()` attempts to deserialize `UEExplorerConfig.xml` using `XmlSerializer`
2. **Default Creation**: If file doesn't exist or deserialization fails, a new `XMLSettings()` instance is created and saved
3. **UELib Application**: Settings are immediately applied to `UnrealConfig` static properties:
   - `UnrealConfig.SuppressComments = Options.bSuppressComments`
   - `UnrealConfig.PreBeginBracket = ParseFormatOption(Options.PreBeginBracket)`
   - `UnrealConfig.PreEndBracket = ParseFormatOption(Options.PreEndBracket)`
   - `UnrealConfig.Indention = ParseIndention(Options.Indention)`
4. **Variable Types**: `CopyVariableTypes()` transfers custom array type definitions to `UnrealConfig.VariableTypes` dictionary

### Save Sequence

[UE Explorer/Program.cs:275-285]()

1. `UC_Options` collects modified values from UI controls
2. Updates `Program.Options` properties
3. Calls `Program.SaveConfig()` which serializes to XML using `XmlTextWriter`
4. Re-applies settings to `UnrealConfig` to take effect immediately

Sources: [UE Explorer/Program.cs:165-285](), [UE Explorer/UI/Tabs/UC_Options.cs:73-122]()

## .NET Settings (Settings.Default)

The `Settings.Default` object manages UI state that persists automatically through .NET's configuration system. These settings are defined in `Settings.settings` and auto-generated in `Settings.Designer.cs`.

### Properties

**Main Window State**
- `WindowLocation` (Point): Main window screen position
- `WindowSize` (Size): Main window dimensions
- `WindowState` (FormWindowState): Maximized, Normal, or Minimized

**Hex Viewer Window State**
- `HexViewerLocation` (Point): Hex viewer dialog screen position
- `HexViewerSize` (Size): Hex viewer dialog dimensions
- `HexViewerState` (FormWindowState): Window state
- `HexViewer_ViewASCII` (bool): Whether ASCII column is visible
- `HexViewer_ViewByte` (bool): Whether byte column is visible

**Splitter Positions**
- `PackageExplorer_SplitterDistance` (int): Package explorer's SplitContainer position
- `HexViewer_SplitterDistance` (int): Hex viewer's SplitContainer position
- `HexPanel_SplitterDistance` (int): Hex panel's SplitContainer position

### Usage Pattern

.NET Settings are accessed directly without explicit load/save calls:

```csharp
// Reading
int distance = Settings.Default.PackageExplorer_SplitterDistance;

// Writing
Settings.Default.WindowSize = this.Size;
Settings.Default.Save(); // Optional - auto-saved on clean exit
```

Sources: [UE Explorer/Properties/Settings.Designer.cs:1-159](), [UE Explorer/Properties/Settings.settings:1-39](), [UE Explorer/App.config:1-69]()

## UC_Options User Interface

`UC_Options` is a UserControl-based tab that provides the primary configuration editing interface. It organizes settings into logical GroupBoxes.

```mermaid
graph TB
    UCOptions["UC_Options<br/>UserControl_Tab"]
    
    subgraph "GroupBox Categories"
        GB1["groupBox2<br/>Package Deserialization"]
        GB2["groupBox1<br/>Package Initialization"]
        GB3["groupBox3<br/>Decompiler Output"]
        GB4["groupBox4<br/>Third-Party Integration"]
        GB5["groupBox5<br/>Array Type Definitions"]
    end
    
    subgraph "Package Deserialization Controls"
        NTLCombo["ComboBox_NativeTable<br/>Native Table Selection"]
        VersionCheck["CheckBox_Version<br/>Force Version Override"]
        VersionNum["NumericUpDown_Version"]
        LicenseeCheck["CheckBox_LicenseeMode<br/>Force Licensee Mode"]
        LicenseeNum["NumericUpDown_LicenseeMode"]
    end
    
    subgraph "Decompiler Output Controls"
        SuppressCheck["SuppressComments<br/>CheckBox"]
        PreBeginText["PreBeginBracket<br/>TextBox"]
        PreEndText["PreEndBracket<br/>TextBox"]
        IndentNum["IndentionNumeric<br/>NumericUpDown"]
        Preview["BracketPreview<br/>RichTextBox"]
    end
    
    subgraph "Array Types Controls"
        TypeTree["VariableTypesTree<br/>TreeView"]
        TypeGroup["VariableTypeGroup<br/>TextBox"]
        TypeCombo["VariableType<br/>ComboBox"]
        AddBtn["NewArrayType<br/>Button"]
        DelBtn["DeleteArrayType<br/>Button"]
    end
    
    UCOptions --> GB1
    UCOptions --> GB2
    UCOptions --> GB3
    UCOptions --> GB4
    UCOptions --> GB5
    
    GB1 --> NTLCombo
    GB1 --> VersionCheck
    GB1 --> VersionNum
    GB1 --> LicenseeCheck
    GB1 --> LicenseeNum
    
    GB3 --> SuppressCheck
    GB3 --> PreBeginText
    GB3 --> PreEndText
    GB3 --> IndentNum
    GB3 --> Preview
    
    GB5 --> TypeTree
    GB5 --> TypeGroup
    GB5 --> TypeCombo
    GB5 --> AddBtn
    GB5 --> DelBtn
```

### Form Initialization

[UE Explorer/UI/Tabs/UC_Options.cs:21-65]()

When `UC_Options_Load` is called:

1. **Load Current Settings**: Calls `Program.LoadConfig()` to refresh from disk
2. **Populate Native Tables**: Scans `Native Tables\*.NTL` files and populates `ComboBox_NativeTable`
3. **Set Control Values**: Transfers `Program.Options` properties to UI controls
4. **Initialize Variable Types Tree**: Populates `VariableTypesTree` with existing type definitions
5. **Attach Event Handlers**: Connects bracket preview update handlers

### Save Operation

[UE Explorer/UI/Tabs/UC_Options.cs:73-122]()

The `Button_Save_Click` handler:

1. Reads all control values
2. Updates `Program.Options` properties
3. Reconstructs `InitFlags` enum based on checkboxes
4. Clears and rebuilds `VariableTypes` list from tree nodes
5. Calls `Program.SaveConfig()` to persist to XML
6. Re-applies settings to `UnrealConfig` via `CopyVariableTypes()`
7. Shows success message dialog

Sources: [UE Explorer/UI/Tabs/UC_Options.cs:1-253](), [UE Explorer/UI/Tabs/UC_Options.Designer.cs:1-430]()

## Format Parsing Functions

The configuration system includes utility functions to transform user-editable format strings into runtime-usable formats.

### ParseFormatOption

[UE Explorer/Program.cs:270-273]()

Converts user-friendly format placeholders to actual control sequences:
- `%NEWLINE%` → `\r\n` (carriage return + line feed)
- `%TABS%` → `{0}` (string format placeholder for tab indentation)

Used for `PreBeginBracket` and `PreEndBracket` settings.

### ParseIndention

[UE Explorer/Program.cs:265-268]()

Converts an integer (number of spaces) into a string of spaces:

```csharp
internal static string ParseIndention(int indentionCount)
{
    return String.Empty.PadLeft(indentionCount, ' ');
}
```

### ParseVariable

[UE Explorer/Program.cs:225-248]()

Parses array type definition strings in format `"Package.Class.Property:PropertyType"`:

1. Splits on `:` delimiter
2. Extracts property name from group path
3. Parses `PropertyType` enum from type string
4. Returns tuple: `(propertyName, fullGroup, propertyType)`

Sources: [UE Explorer/Program.cs:225-273]()

## Variable Types System

Variable Types is a specialized configuration subsystem that allows users to override default array property type inference during decompilation.

### Problem Statement

UnrealScript bytecode does not always preserve complete type information for dynamic array elements. When decompiling properties like `var array<Actor> Skins;`, the decompiler needs to know that `Skins` contains `ObjectProperty` elements, not generic data.

### Solution: Type Override Registry

[UE Explorer/Program.cs:193-219]()

`XMLSettings.VariableTypes` maintains a list of property paths with explicit type annotations:

```
Engine.Actor.Skins:ObjectProperty
Engine.SkeletalMeshComponent.AnimSets:ObjectProperty
Engine.SequenceOp.InputLinks:StructProperty
Core.Object.RawDistribution.LookupTable:FloatProperty
```

### Runtime Application

[UE Explorer/Program.cs:250-263]()

`CopyVariableTypes()` transforms the string list into `UnrealConfig.VariableTypes` dictionary:

```csharp
Dictionary<string, Tuple<string, PropertyType>>
// Key: Property name (e.g., "Skins")
// Value: (Full group path, Property type)
```

The decompiler queries this dictionary when encountering array properties to determine correct element types.

### UI Management

[UE Explorer/UI/Tabs/UC_Options.cs:150-199]()

`UC_Options` provides a TreeView-based editor:
- **TreeView**: Displays all type definitions
- **Properties Panel**: Shows/edits selected definition's group and type
- **Add/Delete Buttons**: Manage definition list
- **Type ComboBox**: Populated with all `PropertyType` enum values except `StructOffset`

Sources: [UE Explorer/Program.cs:193-263](), [UE Explorer/UI/Tabs/UC_Options.cs:46-199]()

## Native Tables Configuration

Native Table Lists (NTL files) are critical for correct UnrealScript decompilation. They map bytecode function indices to native function names.

### NTL Path Setting

[UE Explorer/UI/Tabs/UC_Options.cs:27-32](), [UE Explorer/UI/Tabs/UC_Options.cs:67-71]()

1. **Discovery**: `GetNativeTables()` scans `Native Tables\*.NTL` files in application directory
2. **UI Population**: File names (without extension) populate `ComboBox_NativeTable`
3. **Selection**: User selects game/engine version (e.g., "UT3", "XCOM2")
4. **Storage**: Selected name stored in `Program.Options.NTLPath`

### Impact on Decompilation

When UELib decompiles bytecode, it uses the configured NTL to resolve:
- Native function calls (e.g., index `0x0200` → `"Log"`)
- Native property operators
- Built-in function references

Incorrect NTL selection results in:
- Wrong function names in decompiled code
- Missing function declarations
- Incomprehensible output

Sources: [UE Explorer/UI/Tabs/UC_Options.cs:27-32](), [UE Explorer/UI/Tabs/UC_Options.cs:67-71]()

## Registry Integration

UE Explorer can register itself as the default handler for Unreal Engine file extensions.

### Registry Structure

[UE Explorer/Program.cs:312-317]()

```
HKEY_CLASSES_ROOT\
  .upk\ -> "UEExplorer.AnyUnrealFile"
  .u\   -> "UEExplorer.AnyUnrealFile"
  .usx\ -> "UEExplorer.AnyUnrealFile"
  (etc.)
  
  UEExplorer.AnyUnrealFile\
    DefaultIcon\ -> "unrealfile.ico"
    shell\
      open in UE Explorer\
        command\ -> "\"C:\...\UE Explorer.exe\" \"%1\""
```

### Registration Functions

**AreFileTypesRegistered**

[UE Explorer/Program.cs:314-317]()

Checks if `HKCR\UEExplorer.AnyUnrealFile` key exists.

**ToggleRegisterFileTypes**

[UE Explorer/Program.cs:319-395]()

```mermaid
flowchart TD
    Start["ToggleRegisterFileTypes(undo)"]
    
    GetExts["Get extension list from<br/>UnrealExtensions.FormatUnrealExtensionsAsList()"]
    
    CheckUndo{"undo == true?"}
    
    Register["Register Mode"]
    Unregister["Unregister Mode"]
    
    CreateKeys["For each extension:<br/>Create/Update registry key"]
    SetHandler["Set default value to<br/>UEExplorer.AnyUnrealFile"]
    SetProperties["Call ToggleFileProperties()<br/>Set icon, shell command"]
    
    DeleteKeys["Delete UEExplorer.AnyUnrealFile<br/>key tree"]
    RemoveRefs["For each extension:<br/>Remove if referencing<br/>UEExplorer"]
    RestoreProps["Restore OldAssociation<br/>values"]
    
    Start --> GetExts
    GetExts --> CheckUndo
    CheckUndo -->|false| Register
    CheckUndo -->|true| Unregister
    
    Register --> CreateKeys
    CreateKeys --> SetHandler
    SetHandler --> SetProperties
    
    Unregister --> DeleteKeys
    DeleteKeys --> RemoveRefs
    RemoveRefs --> RestoreProps
```

**ToggleFileProperties**

[UE Explorer/Program.cs:397-452]()

Manages DefaultIcon and shell command entries:
- **Register**: Sets icon path, adds "open in UE Explorer" context menu
- **Unregister**: Restores original icon (from `OldAssociation` value), removes menu entries

Sources: [UE Explorer/Program.cs:310-454]()

## Bracket Preview System

The Options dialog includes a live preview of decompiler output formatting.

[UE Explorer/UI/Tabs/UC_Options.cs:216-241]()

### UpdateBracketPreview Implementation

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant Controls as "PreBeginBracket<br/>PreEndBracket<br/>IndentionNumeric"
    participant Handler as "UpdateBracketPreview()"
    participant UConfig as "UnrealConfig<br/>(Temporarily)"
    participant Preview as "BracketPreview<br/>RichTextBox"
    
    User->>Controls: Edit format string
    Controls->>Handler: TextChanged event
    Handler->>UConfig: Save current values
    Handler->>UConfig: Apply preview values
    Handler->>UConfig: UDecompilingState.ResetTabs()
    Handler->>Handler: Generate sample code
    Note over Handler: function Preview()<br/>{<br/>  if( true )<br/>  {<br/>    [CODE]<br/>  }<br/>}
    Handler->>Preview: Set Text property
    Handler->>UConfig: Restore original values
```

The preview generates a sample function with nested brackets, demonstrating:
- Function declaration with begin bracket
- Nested if statement
- Multiple indentation levels
- Proper bracket placement

Sources: [UE Explorer/UI/Tabs/UC_Options.cs:61-64](), [UE Explorer/UI/Tabs/UC_Options.cs:201-241]()

## Configuration File Locations

### Primary Configuration Files

| File | Path | Purpose |
|------|------|---------|
| `UEExplorerConfig.xml` | `%AppData%\Local\Eliot.vu\UE Explorer.exe_...\<version>\UEExplorerConfig.xml` | User preferences (XMLSettings) |
| `User.config` | `%AppData%\Local\Eliot.vu\UE Explorer.exe_...\<version>\user.config` | .NET Settings (auto-managed) |
| `App.config` | Application directory | Build-time configuration |
| `Log.txt` | `%AppData%\Local\Eliot.vu\UE Explorer.exe_...\<version>\Log.txt` | Console output stream |

### Supporting Files

| File/Directory | Path | Purpose |
|----------------|------|---------|
| Native Tables | `<AppDir>\Native Tables\*.NTL` | Function name mappings |
| Templates | `<AppDir>\Config\Templates\*` | Code generation templates |

### Path Constants

[UE Explorer/Program.cs:157-161]()

```csharp
public static readonly string s_appDataDir = Application.UserAppDataPath;
private static readonly string s_settingsPath = Path.Combine(s_appDataDir, "UEExplorerConfig.xml");
private static readonly string s_appFilesDir = Application.StartupPath;
internal static readonly string s_templateDir = Path.Combine(s_appFilesDir, "Config", "Templates");
```

Sources: [UE Explorer/Program.cs:115-161]()

## Error Handling

### Configuration Load Failures

[UE Explorer/Program.cs:167-180]()

If `XmlSerializer.Deserialize()` throws an exception:
1. Error message written to `Console.Error`
2. New default `XMLSettings` instance created
3. Application continues with default settings
4. User can save corrected settings via `UC_Options`

### Missing Configuration File

[UE Explorer/Program.cs:183-186]()

If `UEExplorerConfig.xml` doesn't exist on first run:
1. `SaveConfig()` immediately called
2. Creates XML file with default values
3. Ensures consistent behavior for new installations

Sources: [UE Explorer/Program.cs:165-186]()

---

# Page: Tab Management

# Tab Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Tabs/TabsCollection.cs](UE Explorer/UI/Tabs/TabsCollection.cs)
- [UE Explorer/UI/Tabs/UC_CacheExtractor.Designer.cs](UE Explorer/UI/Tabs/UC_CacheExtractor.Designer.cs)
- [UE Explorer/UI/Tabs/UC_CacheExtractor.cs](UE Explorer/UI/Tabs/UC_CacheExtractor.cs)
- [UE Explorer/UI/Tabs/UC_ModExplorer.cs](UE Explorer/UI/Tabs/UC_ModExplorer.cs)
- [UE Explorer/UI/Tabs/UserControl_Tab.cs](UE Explorer/UI/Tabs/UserControl_Tab.cs)

</details>



## Purpose and Scope

The Tab Management system provides the infrastructure for displaying multiple concurrent views within UE Explorer's main window. This system wraps the third-party Storm.TabControl library and provides a standardized interface for creating, displaying, and managing tabbed user interface components.

For information about the main application window that hosts the tab system, see [Application Lifecycle](#3). For details about specific tab implementations like the Package Explorer or Hex Viewer, see [Package Explorer](#4) and [Hex Viewer System](#5).

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:1-99]()

## Architecture Overview

The tab management system consists of three primary layers: the Storm.TabControl wrapper, a component interface contract, and concrete tab implementations. The `TabsCollection` class serves as the primary API for the application to interact with tabs, while individual tab components implement either the `ITabComponent` interface or extend the `UserControl_Tab` base class.

### Component Relationship Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        ProgramForm["ProgramForm<br/>(Main Window)"]
    end
    
    subgraph "Tab Management API"
        TabsCollection["TabsCollection<br/>(Tab Manager)"]
        ITabComponent["ITabComponent<br/>(Interface)"]
        UserControl_Tab["UserControl_Tab<br/>(Base Class)"]
    end
    
    subgraph "Third-Party Library"
        TabStrip["Storm.TabControl.TabStrip<br/>(UI Control)"]
        TabStripItem["TabStripItem<br/>(Individual Tab)"]
    end
    
    subgraph "Concrete Tab Implementations"
        UC_PackageExplorer["UC_PackageExplorer"]
        UC_UClassFile["UC_UClassFile"]
        UC_CacheExtractor["UC_CacheExtractor"]
        UC_ModExplorer["UC_ModExplorer"]
        UC_Default["UC_Default"]
    end
    
    ProgramForm --> TabsCollection
    TabsCollection --> TabStrip
    TabStrip --> TabStripItem
    
    ITabComponent -.->|"implements"| UserControl_Tab
    UserControl_Tab -.->|"extends"| UC_PackageExplorer
    UserControl_Tab -.->|"extends"| UC_UClassFile
    UserControl_Tab -.->|"extends"| UC_CacheExtractor
    UserControl_Tab -.->|"extends"| UC_ModExplorer
    UserControl_Tab -.->|"extends"| UC_Default
    
    TabsCollection -.->|"queries"| ITabComponent
    TabStripItem --> ITabComponent
```

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:1-99](), [UE Explorer/UI/Tabs/UserControl_Tab.cs:1-22]()

## Core Components

### TabsCollection Class

The `TabsCollection` class is the central coordinator for tab management, providing a facade over the Storm.TabControl library. It is marked with a `TODO: Deprecate` comment, suggesting planned refactoring, but remains the active implementation.

**Key Responsibilities:**
- Wrapping the `TabStrip` control from Storm.TabControl
- Creating and adding new tabs programmatically
- Managing tab selection and lifecycle events
- Providing access to the currently selected tab component

**Class Structure:**

| Member | Type | Purpose |
|--------|------|---------|
| `_TabStrip` | `TabStrip` | Reference to the underlying Storm TabStrip control |
| `SelectedComponent` | `ITabComponent` | Property exposing the currently selected tab's component |
| `GetTab(string)` | Method | Retrieves a tab by its unique name |
| `HasTab(string)` | Method | Checks if a tab with the given name exists |
| `InsertTab(Type, string)` | Method | Creates a tab from a component type |
| `AddTab(Control, string, string)` | Method | Adds a pre-constructed control as a tab |
| `CloseTab(TabStripItem)` | Method | Removes a tab from the strip |

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:18-99]()

### ITabComponent Interface

The `ITabComponent` interface defines the contract that all tab components must fulfill to integrate with the tab management system. Like `TabsCollection`, it is marked for deprecation but remains in active use.

```mermaid
classDiagram
    class ITabComponent {
        <<interface>>
        +TabSave() void
        +TabFind() void
        +TabSelected(bool isSelected) void
    }
    
    class UserControl_Tab {
        +TabSave() void
        +TabFind() void
        +TabSelected(bool isSelected) void
    }
    
    class UC_PackageExplorer {
        +TabSave() void
        +TabFind() void
        +TabSelected(bool isSelected) void
    }
    
    class UC_CacheExtractor {
        +TabSave() void
        +TabFind() void
        +TabSelected(bool isSelected) void
    }
    
    ITabComponent <|.. UserControl_Tab : implements
    UserControl_Tab <|-- UC_PackageExplorer : extends
    UserControl_Tab <|-- UC_CacheExtractor : extends
```

**Interface Methods:**

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `TabSave()` | None | Invoked when the user triggers a save operation while this tab is active |
| `TabFind()` | None | Invoked when the user triggers a find operation while this tab is active |
| `TabSelected(bool)` | `isSelected` - whether this tab is now selected | Notification when tab selection state changes |

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:10-15](), [UE Explorer/UI/Tabs/UserControl_Tab.cs:1-22]()

### UserControl_Tab Base Class

`UserControl_Tab` is an abstract base class that implements `ITabComponent` and extends `System.Windows.Forms.UserControl`. It provides default (empty) implementations of all interface methods, allowing derived classes to override only the methods they need.

**Characteristics:**
- Marked with `[ComVisible(false)]` to prevent COM interop
- All interface methods are virtual, enabling selective override
- Default implementations are no-ops, providing safe fallback behavior

**Sources:** [UE Explorer/UI/Tabs/UserControl_Tab.cs:1-22]()

## Tab Lifecycle

### Creating and Adding Tabs

Tabs can be created in two ways: by instantiating a component type dynamically, or by adding a pre-constructed control.

**Type-Based Creation:**

The `InsertTab` method creates a tab by specifying the component type and caption. It performs duplicate checking using the type name as a unique identifier.

```mermaid
sequenceDiagram
    participant Caller
    participant TabsCollection
    participant Activator
    participant TabStrip
    
    Caller->>TabsCollection: InsertTab(Type, caption)
    TabsCollection->>TabsCollection: HasTab(typeName)?
    alt Tab Already Exists
        TabsCollection-->>Caller: return (no action)
    else Tab Does Not Exist
        TabsCollection->>Activator: CreateInstance(componentType)
        Activator-->>TabsCollection: Control instance
        TabsCollection->>TabsCollection: AddTab(control, caption, typeName)
        TabsCollection->>TabStrip: AddTab(tabItem, false)
        TabsCollection->>TabStrip: Set SelectedItem
        TabsCollection-->>Caller: Tab created and selected
    end
```

The method uses `Debug.Assert` to verify that the provided type is a subclass of `Control` at [UE Explorer/UI/Tabs/TabsCollection.cs:50]().

**Direct Control Addition:**

The `AddTab` method accepts a pre-constructed control, providing more flexibility:

1. Makes the `TabStrip` visible
2. Sets the control's `Dock` property to `DockStyle.Fill`
3. Creates a new `TabStripItem` with the specified caption
4. Assigns a unique name (either provided or derived from the control type)
5. Adds the tab to the strip
6. Adds the control to the tab item's controls collection
7. Selects the newly added tab

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:48-79]()

### Tab Selection and Event Handling

Tab selection triggers a cascade of notifications through the `TabStripItemSelectionChanged` event handler. When a tab's selection state changes, the system notifies all tab components implementing `ITabComponent`.

**Selection Event Flow:**

```mermaid
sequenceDiagram
    participant User
    participant TabStrip
    participant TabsCollection
    participant OldTab as "Previous Tab<br/>(ITabComponent)"
    participant NewTab as "New Tab<br/>(ITabComponent)"
    
    User->>TabStrip: Click tab
    TabStrip->>TabsCollection: TabStripItemSelectionChanged event
    TabsCollection->>TabsCollection: Check ChangeType == SelectionChanged
    
    loop For Each Tab in TabStrip.Items
        alt Tab is Selected Item
            TabsCollection->>NewTab: TabSelected(true)
        else Tab is Not Selected
            TabsCollection->>OldTab: TabSelected(false)
        end
    end
```

The event handler at [UE Explorer/UI/Tabs/TabsCollection.cs:86-97]() iterates through all tabs and calls `TabSelected()` on each component, passing `true` for the selected tab and `false` for all others. This allows each tab to respond to selection state changes (e.g., pausing background operations when deselected).

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:86-97]()

### Accessing Active Tab

The `SelectedComponent` property provides read-only access to the currently active tab's component. It uses a concise implementation that navigates the Storm.TabControl hierarchy:

```
SelectedComponent => (ITabComponent)_TabStrip.SelectedItem?.Controls[0];
```

This assumes that each `TabStripItem` contains exactly one control at index 0, which is the tab's content component. The null-conditional operator (`?.`) safely handles cases where no tab is selected.

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:29]()

### Closing Tabs

The `CloseTab` method provides a simple wrapper around the Storm.TabControl's `RemoveTab` method. It accepts a `TabStripItem` reference and delegates the removal to the underlying `TabStrip`.

**Note:** The current implementation does not:
- Dispose of the tab's control resources
- Prompt the user for confirmation if unsaved changes exist
- Notify the tab component before removal

These lifecycle management concerns are handled by the calling code, typically in `ProgramForm`.

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:81-84]()

## Integration with Storm.TabControl

UE Explorer uses the Storm.TabControl library (LGPL 2.1 licensed) as its underlying tab rendering and interaction system. The `TabsCollection` class acts as an adapter, providing a simplified API tailored to UE Explorer's needs.

### Dependency Structure

```mermaid
graph LR
    subgraph "UE Explorer Code"
        TabsCollection["TabsCollection"]
        ProgramForm["ProgramForm"]
    end
    
    subgraph "Storm.TabControl.dll"
        TabStrip["TabStrip<br/>(Visual Control)"]
        TabStripItem["TabStripItem<br/>(Tab Container)"]
        TabStripItemChangedEventArgs["TabStripItemChangedEventArgs"]
        TabStripItemChangeTypes["TabStripItemChangeTypes"]
    end
    
    ProgramForm --> TabsCollection
    TabsCollection --> TabStrip
    TabStrip --> TabStripItem
    TabStrip --> TabStripItemChangedEventArgs
    TabStripItemChangedEventArgs --> TabStripItemChangeTypes
```

**Key Storm.TabControl Types Used:**

| Type | Purpose in UE Explorer |
|------|------------------------|
| `TabStrip` | The main container control that renders the tab bar and hosts tab content |
| `TabStripItem` | Represents an individual tab with caption, icon, and child controls |
| `TabStripItemChangedEventArgs` | Event arguments for tab state changes (selection, addition, removal) |
| `TabStripItemChangeTypes` | Enumeration specifying the type of change (e.g., `SelectionChanged`) |

The `TabsCollection` constructor subscribes to the `TabStripItemSelectionChanged` event at [UE Explorer/UI/Tabs/TabsCollection.cs:26](), and properly unsubscribes during disposal at [UE Explorer/UI/Tabs/TabsCollection.cs:33]() to prevent memory leaks.

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:1-36]()

## Example Implementations

### UC_CacheExtractor

`UC_CacheExtractor` is a tab component that provides a UI for browsing and extracting Unreal Engine cache files. It demonstrates standard tab implementation patterns.

**Implementation Details:**

| Aspect | Implementation |
|--------|---------------|
| Base Class | `UserControl_Tab` |
| Purpose | Extract and manage Unreal Engine cache entries (.uxx files) |
| Key Components | `DataGridView` for cache file listing, context menu for operations |
| Tab Methods | Uses inherited default implementations (no overrides) |

The class stores a reference to an `UnrealCache` object at [UE Explorer/UI/Tabs/UC_CacheExtractor.cs:13]() and populates a grid with cache entries. User interactions are handled through button clicks and context menu items rather than through the `ITabComponent` interface methods.

**Sources:** [UE Explorer/UI/Tabs/UC_CacheExtractor.cs:1-145]()

### UC_ModExplorer

`UC_ModExplorer` is a simpler tab component that demonstrates minimal tab implementation. It extends `UserControl_Tab` and provides a UI for exploring mod files.

**Key Characteristics:**
- Extends `UserControl_Tab` at [UE Explorer/UI/Tabs/UC_ModExplorer.cs:7]()
- Stores a `FileName` property for tracking the associated file
- Implements export functionality through toolbar buttons
- Uses inherited default implementations for all `ITabComponent` methods

This component shows that tab implementations can be lightweight, relying primarily on standard Windows Forms event handling rather than the tab-specific interface methods.

**Sources:** [UE Explorer/UI/Tabs/UC_ModExplorer.cs:1-30]()

## Tab Naming and Uniqueness

The tab management system enforces uniqueness based on tab names. Both `InsertTab` and `AddTab` assign a unique name to each tab, stored in the `TabStripItem.Name` property.

**Naming Strategy:**

```mermaid
flowchart TD
    Start["Tab Creation Requested"]
    CheckType{"InsertTab<br/>(type-based)?"}
    UseTypeName["uniqueName = componentType.Name"]
    CheckProvided{"uniqueName<br/>provided?"}
    UseProvided["Use provided name"]
    UseControlType["uniqueName = component.GetType.Name"]
    CheckExists["HasTab(uniqueName)?"]
    Abort["Return without creating tab"]
    Create["Create TabStripItem with uniqueName"]
    
    Start --> CheckType
    CheckType -->|Yes| UseTypeName
    CheckType -->|No| CheckProvided
    CheckProvided -->|Yes| UseProvided
    CheckProvided -->|No| UseControlType
    UseTypeName --> CheckExists
    UseProvided --> Create
    UseControlType --> Create
    CheckExists -->|Exists| Abort
    CheckExists -->|New| Create
```

The `GetTab` and `HasTab` methods query tabs by name using the `Controls` collection's string indexer at [UE Explorer/UI/Tabs/TabsCollection.cs:38-46]().

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:38-79]()

## Disposal and Cleanup

The `TabsCollection` class implements `IDisposable` to ensure proper cleanup of event subscriptions. The disposal pattern prevents memory leaks by unsubscribing from the Storm.TabControl events.

**Disposal Sequence:**

1. Unsubscribe from `TabStripItemSelectionChanged` event
2. Nullify the `_TabStrip` reference

**Note:** The current implementation does not dispose of individual tab components or the `TabStrip` control itself. These are managed by their parent containers through standard Windows Forms disposal chains.

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:31-36]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Eliot.Extensions.ExecGenerator/Eliot.Extensions.ExecGenerator.csproj](Eliot.Extensions.ExecGenerator/Eliot.Extensions.ExecGenerator.csproj)
- [Eliot.Extensions.NativesTableListGenerator/Eliot.Extensions.NTLGenerator.csproj](Eliot.Extensions.NativesTableListGenerator/Eliot.Extensions.NTLGenerator.csproj)
- [UE Explorer/Development/IExtension.cs](UE Explorer/Development/IExtension.cs)
- [UE Explorer/UI/Dialogs/ExceptionDialog.cs](UE Explorer/UI/Dialogs/ExceptionDialog.cs)

</details>



## Purpose and Scope

The Extension System provides a plugin architecture that allows dynamic loading of external functionality into UE Explorer. This system enables third-party developers to add custom features without modifying the core application. Extensions are implemented as separate .NET DLLs that implement the `IExtension` interface and are discovered at runtime through reflection.

This page covers the extension interface contract, loading mechanism, and capabilities. For information about the main application window that hosts extensions, see [Application Lifecycle](#3). For tab management used by extensions to create UI, see [Tab Management](#8).

---

## IExtension Interface Contract

Extensions must implement the `IExtension` interface, which defines the contract for all plugins. The interface consists of two methods that manage the extension lifecycle:

```mermaid
classDiagram
    class IExtension {
        <<interface>>
        +Initialize(ProgramForm form)
        +OnActivate(object sender, EventArgs e)
    }
    
    class ExtensionTitleAttribute {
        +string Title
        +ExtensionTitleAttribute(string title)
    }
    
    class ProgramForm {
        +TabsCollection Tabs
        +UC_PackageExplorer OpenedPackage
        +MenuStrip MainMenu
    }
    
    class ExecGenerator {
        +Initialize(ProgramForm form)
        +OnActivate(object sender, EventArgs e)
    }
    
    class NTLGenerator {
        +Initialize(ProgramForm form)
        +OnActivate(object sender, EventArgs e)
    }
    
    IExtension <|.. ExecGenerator : implements
    IExtension <|.. NTLGenerator : implements
    ExtensionTitleAttribute ..> IExtension : decorates
    IExtension ..> ProgramForm : receives
```

**Interface Methods**

| Method | Parameters | Purpose | Call Timing |
|--------|-----------|---------|-------------|
| `Initialize` | `ProgramForm form` | Receives reference to main form; performs setup tasks | Called once after main form initialization |
| `OnActivate` | `object sender, EventArgs e` | Handles user activation; performs extension's primary function | Called each time user selects extension from menu |

**ExtensionTitleAttribute**

The `ExtensionTitleAttribute` class provides metadata for menu display. Extensions should decorate their implementation class with this attribute to specify the display name in the Tools menu [UE Explorer/Development/IExtension.cs:21-29]().

Sources: [UE Explorer/Development/IExtension.cs:1-30]()

---

## Extension Discovery and Loading

Extensions are discovered through a lazy-loading mechanism triggered when the user opens the Tools menu. The loading process uses .NET reflection to scan DLL files in the Extensions directory.

```mermaid
sequenceDiagram
    participant User
    participant ToolsMenu as "Tools Menu"
    participant ExtensionLoader as "Extension Loader"
    participant FileSystem as "Extensions Directory"
    participant Reflection as ".NET Reflection API"
    participant Extension as "IExtension Instance"
    participant ProgramForm

    User->>ToolsMenu: Opens Tools menu
    ToolsMenu->>ExtensionLoader: Menu opening event
    ExtensionLoader->>FileSystem: Scan for *.dll files
    FileSystem-->>ExtensionLoader: List of DLL paths
    
    loop For each DLL
        ExtensionLoader->>Reflection: Assembly.LoadFrom(dll)
        Reflection-->>ExtensionLoader: Assembly object
        ExtensionLoader->>Reflection: GetTypes() implementing IExtension
        Reflection-->>ExtensionLoader: Type[] matching interface
        
        alt IExtension found
            ExtensionLoader->>Reflection: Get ExtensionTitleAttribute
            Reflection-->>ExtensionLoader: Title string
            ExtensionLoader->>Reflection: Activator.CreateInstance(type)
            Reflection-->>ExtensionLoader: Extension instance
            ExtensionLoader->>Extension: Initialize(ProgramForm)
            Extension->>ProgramForm: Store form reference
            ExtensionLoader->>ToolsMenu: Add menu item with Title
        end
    end
    
    User->>ToolsMenu: Clicks extension menu item
    ToolsMenu->>Extension: OnActivate(sender, e)
    Extension->>ProgramForm: Access form, tabs, packages
```

**Loading Mechanism**

The extension loader performs the following steps:

1. **Directory Scan**: Searches the Extensions directory for all DLL files
2. **Assembly Loading**: Uses `Assembly.LoadFrom()` to load each DLL into the AppDomain
3. **Type Discovery**: Calls `Assembly.GetTypes()` and filters for types implementing `IExtension`
4. **Attribute Extraction**: Reads `ExtensionTitleAttribute` to get the display name
5. **Instance Creation**: Uses `Activator.CreateInstance()` to instantiate the extension
6. **Initialization**: Calls `Initialize(ProgramForm)` to provide application context
7. **Menu Integration**: Creates a menu item under Tools > Extensions with the title

This lazy-loading approach defers the overhead of loading extensions until they are actually needed, improving application startup time.

Sources: Diagram 5 from architecture overview, [UE Explorer/Development/IExtension.cs:1-30]()

---

## Built-in Extensions

UE Explorer ships with two built-in extensions that serve as both functional tools and reference implementations for extension development.

### ExecGenerator

The **ExecGenerator** extension generates executable bytecode analysis or transformation utilities. This extension demonstrates how to process UnrealScript bytecode and create custom code generation tools.

**Project Configuration**

```mermaid
graph LR
    ExecGenProj["Eliot.Extensions.ExecGenerator.csproj"]
    UEExplorerProj["UEExplorer.csproj"]
    UELibProj["Eliot.UELib.csproj"]
    
    ExecGenProj -->|"ProjectReference<br/>Private=false"| UEExplorerProj
    ExecGenProj -->|"ProjectReference<br/>Private=false"| UELibProj
    
    ExecGenProj -.->|"EnableDynamicLoading=true"| DotNetSDK["Microsoft.NET.Sdk"]
```

Key project properties:
- **TargetFramework**: `net48`
- **OutputType**: `Library`
- **EnableDynamicLoading**: `true` (enables plugin loading)
- **Private References**: `false` (prevents copying referenced assemblies)
- **ExcludeAssets**: `runtime` (avoids asset duplication)

Sources: [Eliot.Extensions.ExecGenerator/Eliot.Extensions.ExecGenerator.csproj:1-33]()

### NTLGenerator (NativesTableListGenerator)

The **NTLGenerator** extension creates Native Table List (.NTL) files from loaded packages. These files map native function indices to function names, which is critical for accurate decompilation. For more on how NTL files are used, see [Decompilation System](#4.3).

**Project Configuration**

```mermaid
graph LR
    NTLGenProj["Eliot.Extensions.NTLGenerator.csproj"]
    UEExplorerProj["UEExplorer.csproj"]
    UELibProj["Eliot.UELib.csproj"]
    
    NTLGenProj -->|"ProjectReference<br/>Private=false"| UEExplorerProj
    NTLGenProj -->|"ProjectReference<br/>Private=false"| UELibProj
    
    NTLGenProj -.->|"EnableDynamicLoading=true"| DotNetSDK["Microsoft.NET.Sdk"]
```

Key differences from ExecGenerator:
- **RootNamespace**: `Eliot.Extensions.NativesTableListGenerator`
- **AssemblyName**: `Eliot.Extensions.NativesTableListGenerator`
- **LangVersion**: `latest` (uses newer C# features)

Sources: [Eliot.Extensions.NativesTableListGenerator/Eliot.Extensions.NTLGenerator.csproj:1-35]()

---

## Extension Capabilities

Extensions receive full access to the main application context through the `ProgramForm` parameter passed to `Initialize()`. This provides extensive capabilities for UI manipulation and data processing.

```mermaid
graph TB
    Extension["IExtension Implementation"]
    
    subgraph "ProgramForm Access"
        ProgramForm["ProgramForm"]
        TabsCollection["TabsCollection"]
        MainMenu["MenuStrip MainMenu"]
        StatusBar["StatusStrip"]
        OpenedPackage["UC_PackageExplorer"]
    end
    
    subgraph "Data Access"
        UnrealPackage["UnrealPackage"]
        UClass["UClass Objects"]
        UFunction["UFunction Objects"]
        UProperty["UProperty Objects"]
        ExportTable["Export Tables"]
        ImportTable["Import Tables"]
    end
    
    subgraph "UELib API"
        Decompiler["IUnrealDecompilable"]
        Serializer["IUnrealSerializableClass"]
        NativeTables["Native Table Lists"]
        TokenStream["UByteCodeDecompiler"]
    end
    
    subgraph "Extension Actions"
        CreateUI["Create Custom Tabs"]
        ModifyMenu["Add Menu Items"]
        ProcessData["Process Package Data"]
        ExportFiles["Export Custom Formats"]
        ShowDialogs["Display Custom Dialogs"]
    end
    
    Extension -->|"Initialize(form)"| ProgramForm
    ProgramForm --> TabsCollection
    ProgramForm --> MainMenu
    ProgramForm --> StatusBar
    ProgramForm --> OpenedPackage
    
    OpenedPackage --> UnrealPackage
    UnrealPackage --> UClass
    UnrealPackage --> UFunction
    UnrealPackage --> UProperty
    UnrealPackage --> ExportTable
    UnrealPackage --> ImportTable
    
    UnrealPackage --> Decompiler
    UnrealPackage --> Serializer
    UnrealPackage --> NativeTables
    UnrealPackage --> TokenStream
    
    Extension --> CreateUI
    Extension --> ModifyMenu
    Extension --> ProcessData
    Extension --> ExportFiles
    Extension --> ShowDialogs
    
    CreateUI -.-> TabsCollection
    ModifyMenu -.-> MainMenu
    ProcessData -.-> UELib API
```

**Accessible Components**

| Component | Access Path | Capabilities |
|-----------|------------|--------------|
| **TabsCollection** | `ProgramForm.Tabs` | Add custom tabs, close tabs, enumerate open tabs |
| **UC_PackageExplorer** | `ProgramForm.OpenedPackage` | Access loaded package, navigate objects, trigger decompilation |
| **UnrealPackage** | `OpenedPackage.Package` | Read package header, exports, imports, names, bytecode |
| **MenuStrip** | `ProgramForm.MainMenu` | Add menu items, create custom menus |
| **StatusStrip** | `ProgramForm.StatusBar` | Display status messages |

**Common Extension Patterns**

1. **Custom Decompilers**: Access `UFunction` objects and implement alternative bytecode interpretation
2. **Export Formats**: Read package data and write to custom file formats
3. **Analysis Tools**: Process object hierarchies and generate reports
4. **UI Enhancements**: Create custom tab types using `ITabComponent` interface (see [Tab Management](#8))
5. **Batch Processing**: Iterate through multiple packages programmatically

Sources: Diagram 5 from architecture overview, [UE Explorer/Development/IExtension.cs:1-30]()

---

## Extension Project Structure

Extension projects must follow specific structural requirements to be compatible with UE Explorer's loading mechanism.

### Required Project Configuration

**SDK and Framework**

Extensions must target the Microsoft.NET.Sdk with .NET Framework 4.8:
- Set `<TargetFramework>net48</TargetFramework>`
- Use `<Project Sdk="Microsoft.NET.Sdk">`

**Dynamic Loading Support**

Enable plugin loading with:
- Set `<EnableDynamicLoading>true</EnableDynamicLoading>`
- Set `<OutputType>Library</OutputType>`

**Reference Configuration**

Reference UEExplorer and UELib projects with specific settings:
- Set `<Private>false</Private>` to prevent assembly copying
- Set `<ExcludeAssets>runtime</ExcludeAssets>` to avoid runtime asset duplication

This prevents the extension DLL from including copies of UEExplorer.exe and UELib.dll, which are already loaded in the main application domain.

Sources: [Eliot.Extensions.ExecGenerator/Eliot.Extensions.ExecGenerator.csproj:1-33](), [Eliot.Extensions.NativesTableListGenerator/Eliot.Extensions.NTLGenerator.csproj:1-35]()

### Extension Assembly Structure

```mermaid
graph TB
    ExtensionDLL["Extension.dll<br/>(Your Extension)"]
    
    subgraph "Required Elements"
        IExtensionImpl["Class implementing IExtension"]
        InitMethod["Initialize(ProgramForm)"]
        ActivateMethod["OnActivate(object, EventArgs)"]
        TitleAttr["[ExtensionTitle('Display Name')]"]
    end
    
    subgraph "Optional Elements"
        CustomUI["Custom UserControl Classes"]
        HelperClasses["Helper/Utility Classes"]
        Resources["Embedded Resources"]
        Config["Configuration Files"]
    end
    
    subgraph "Referenced Assemblies (Not Copied)"
        UEExplorer["UEExplorer.exe"]
        UELib["Eliot.UELib.dll"]
        SystemWinForms["System.Windows.Forms.dll"]
    end
    
    ExtensionDLL --> IExtensionImpl
    IExtensionImpl --> InitMethod
    IExtensionImpl --> ActivateMethod
    IExtensionImpl --> TitleAttr
    
    ExtensionDLL -.-> CustomUI
    ExtensionDLL -.-> HelperClasses
    ExtensionDLL -.-> Resources
    ExtensionDLL -.-> Config
    
    IExtensionImpl -.->|"References (Private=false)"| UEExplorer
    IExtensionImpl -.->|"References (Private=false)"| UELib
    CustomUI -.->|"May use"| SystemWinForms
```

Sources: [Eliot.Extensions.ExecGenerator/Eliot.Extensions.ExecGenerator.csproj:1-33](), [Eliot.Extensions.NativesTableListGenerator/Eliot.Extensions.NTLGenerator.csproj:1-35]()

---

## Developing Custom Extensions

### Minimal Extension Template

A minimal extension requires the following elements:

**1. Implement IExtension Interface**

Create a class that implements both required methods from `IExtension`. Store the `ProgramForm` reference in `Initialize()` for use in `OnActivate()`.

**2. Apply ExtensionTitleAttribute**

Decorate your class with `[ExtensionTitle("Your Extension Name")]` to specify how it appears in the Tools menu [UE Explorer/Development/IExtension.cs:21-29]().

**3. Configure Project File**

Set up your .csproj with:
- `TargetFramework`: `net48`
- `OutputType`: `Library`
- `EnableDynamicLoading`: `true`
- ProjectReferences to UEExplorer and UELib with `Private=false`

**4. Deploy to Extensions Directory**

Build your project and copy the output DLL to the `Extensions` subdirectory of the UE Explorer installation.

### Error Handling

Extensions should implement robust error handling, especially in `OnActivate()`. Unhandled exceptions in extensions can affect the stability of the main application. Consider using try-catch blocks and displaying errors through `MessageBox.Show()` or logging to files.

The main application's exception handling system [UE Explorer/UI/Dialogs/ExceptionDialog.cs:1-72]() may capture extension errors, but this should not be relied upon.

Sources: [UE Explorer/Development/IExtension.cs:1-30](), [UE Explorer/UI/Dialogs/ExceptionDialog.cs:1-72](), [Eliot.Extensions.ExecGenerator/Eliot.Extensions.ExecGenerator.csproj:1-33]()

---

## Extension Lifecycle Summary

```mermaid
stateDiagram-v2
    [*] --> NotLoaded: Application starts
    NotLoaded --> Discovered: User opens Tools menu
    Discovered --> Loaded: Assembly.LoadFrom()
    Loaded --> Initialized: Initialize(ProgramForm) called
    Initialized --> Ready: Stored form reference
    Ready --> Activated: User clicks menu item
    Activated --> Ready: OnActivate() completes
    Ready --> [*]: Application closes
    
    note right of Discovered
        Scans Extensions directory
        Filters for IExtension types
    end note
    
    note right of Initialized
        Extension receives ProgramForm
        Can access UI and packages
    end note
    
    note right of Activated
        Performs extension's main function
        May create tabs, process data
    end note
```

The extension lifecycle progresses through distinct phases:
1. **NotLoaded**: Extension DLL exists but is not yet loaded
2. **Discovered**: Reflection has found the extension type
3. **Loaded**: Assembly is loaded into AppDomain
4. **Initialized**: `Initialize()` has been called with `ProgramForm` reference
5. **Ready**: Extension is available in menu and ready for activation
6. **Activated**: `OnActivate()` is executing user-triggered functionality

Extensions remain in the Ready state between activations and can be activated multiple times during an application session.

Sources: [UE Explorer/Development/IExtension.cs:1-30](), Diagram 5 from architecture overview

---

# Page: Resource Management and Localization

# Resource Management and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/Properties/Resources.Designer.cs](UE Explorer/Properties/Resources.Designer.cs)
- [UE Explorer/Properties/Resources.nl.resx](UE Explorer/Properties/Resources.nl.resx)
- [UE Explorer/Properties/Resources.resx](UE Explorer/Properties/Resources.resx)

</details>



## Purpose and Scope

This document describes the resource management and localization system used throughout UE Explorer. The system manages all user-facing strings, images, and other assets, providing support for multiple languages through .NET's standard resource framework.

For information about application configuration and settings management, see [Configuration System](#7).

## Overview

UE Explorer uses .NET's ResX-based resource management system to centralize all user-facing content. The system provides:

- **Centralized string management** - All UI text, messages, and labels are stored in resource files
- **Multi-language support** - Culture-specific resource files enable localization (currently English and Dutch)
- **Type-safe access** - Auto-generated strongly-typed class provides compile-time safety
- **Binary resource storage** - Icons and images are referenced through the resource system

The resource system is implemented in the `UEExplorer.Properties` namespace using three primary files:
- `Resources.resx` - Default English resources
- `Resources.nl.resx` - Dutch localization overrides
- `Resources.Designer.cs` - Auto-generated accessor class

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:1-913](), [UE Explorer/Properties/Resources.resx:1-422](), [UE Explorer/Properties/Resources.nl.resx:1-369]()

## Architecture

```mermaid
graph TB
    subgraph "Resource Definition"
        ResX["Resources.resx<br/>(Default English)"]
        ResXNL["Resources.nl.resx<br/>(Dutch Overrides)"]
    end
    
    subgraph "Build-Time Generation"
        Builder["StronglyTypedResourceBuilder"]
        Designer["Resources.Designer.cs<br/>(Auto-generated)"]
    end
    
    subgraph "Runtime Access Layer"
        ResourcesClass["Properties.Resources<br/>(Static Class)"]
        ResourceManager["System.Resources.ResourceManager"]
        CultureInfo["System.Globalization.CultureInfo"]
    end
    
    subgraph "Application Components"
        ProgramForm["ProgramForm"]
        PackageExplorer["UC_PackageExplorer"]
        OptionsUI["UC_Options"]
        HexViewer["HexViewerForm"]
        OtherUI["Other UI Components"]
    end
    
    ResX --> Builder
    ResXNL -.->|"Overrides for nl-NL"| Builder
    Builder -->|"Generates"| Designer
    Designer -->|"Defines"| ResourcesClass
    
    ResourcesClass --> ResourceManager
    ResourceManager --> CultureInfo
    
    CultureInfo -.->|"Selects"| ResX
    CultureInfo -.->|"Selects"| ResXNL
    
    ResourcesClass --> ProgramForm
    ResourcesClass --> PackageExplorer
    ResourcesClass --> OptionsUI
    ResourcesClass --> HexViewer
    ResourcesClass --> OtherUI
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:11-61](), [UE Explorer/Properties/Resources.resx:1-119]()

## Resource File Format

### ResX Structure

Resource files use the XML-based ResX format defined by Microsoft. Each resource entry contains:

| Element | Description |
|---------|-------------|
| `name` | Unique identifier for the resource |
| `value` | The actual string content or file reference |
| `comment` | Optional context information for translators |
| `type` | Data type for non-string resources |
| `mimetype` | Encoding format for binary resources |

Example string resource from [UE Explorer/Properties/Resources.resx:126-130]():

```xml
<data name="NEW_VERSION_AVAILABLE_MESSAGE" xml:space="preserve">
  <value>Clicking yes will bring you to the page with the latest version!
Your version: {0}
Latest version: {1}</value>
  <comment>Dialog description.</comment>
</data>
```

Example image resource from [UE Explorer/Properties/Resources.resx:133-135]():

```xml
<data name="History" type="System.Resources.ResXFileRef, System.Windows.Forms">
  <value>..\Resources\History.png;System.Drawing.Bitmap, ...</value>
</data>
```

**Sources:** [UE Explorer/Properties/Resources.resx:1-119]()

### Culture-Specific Resources

The Dutch localization file `Resources.nl.resx` follows the same structure but only contains entries that differ from the default English version. When the application runs with Dutch culture settings, the `ResourceManager` automatically selects Dutch strings where available and falls back to English for untranslated items.

Example from [UE Explorer/Properties/Resources.nl.resx:120-122]():

```xml
<data name="NAME_IS" xml:space="preserve">
  <value>Naam is {0}</value>
</data>
```

**Sources:** [UE Explorer/Properties/Resources.nl.resx:120-369]()

## Strongly-Typed Access

### Generated Resources Class

The `Resources.Designer.cs` file is automatically generated by Visual Studio's `StronglyTypedResourceBuilder` and should never be manually edited. The class structure is:

```mermaid
classDiagram
    class Resources {
        -static ResourceManager resourceMan
        -static CultureInfo resourceCulture
        +static ResourceManager ResourceManager$
        +static CultureInfo Culture$
        +static Bitmap Backwards$
        +static string CANNOT_IMPORT_BINARY_NOTEQUAL_LENGTH$
        +static string Error$
        ... (100+ properties)
    }
    
    class ResourceManager {
        +GetString(name, culture)
        +GetObject(name, culture)
    }
    
    class CultureInfo {
        +Name
        +CurrentUICulture
    }
    
    Resources --> ResourceManager : uses
    Resources --> CultureInfo : uses
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:22-60]()

### Property Accessors

Each resource is exposed as a static property. String resources return `string`, while image resources return `System.Drawing.Bitmap`. The accessor implementation from [UE Explorer/Properties/Resources.Designer.cs:76-80]():

```csharp
internal static string CANNOT_IMPORT_BINARY_NOTEQUAL_LENGTH {
    get {
        return ResourceManager.GetString("CANNOT_IMPORT_BINARY_NOTEQUAL_LENGTH", resourceCulture);
    }
}
```

For image resources from [UE Explorer/Properties/Resources.Designer.cs:66-71]():

```csharp
internal static System.Drawing.Bitmap Backwards {
    get {
        object obj = ResourceManager.GetObject("Backwards", resourceCulture);
        return ((System.Drawing.Bitmap)(obj));
    }
}
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:63-911]()

## Resource Categories

### String Resources

String resources are organized by functional category:

#### UI Labels and Titles

| Resource Key | Purpose | Example Usage |
|--------------|---------|---------------|
| `Homepage` | Tab title for homepage | Main window tab headers |
| `Options` | Settings tab title | Options dialog |
| `HexView_Offset` | Hex viewer column header | Hex viewer control |
| `Open_File` | File dialog title | File selection dialogs |

**Sources:** [UE Explorer/Properties/Resources.resx:290-293](), [UE Explorer/Properties/Resources.resx:210-212]()

#### Status Messages

Progress and operation status strings with format placeholders:

| Resource Key | Format | Example |
|--------------|--------|---------|
| `PACKAGE_LOADING` | Simple message | "Loading Package..." |
| `CONSTRUCTING_OBJECTS` | Simple message | "Constructing Objects..." |
| `DESERIALIZING_OBJECTS` | Simple message | "Deserializing Objects..." |
| `ProgramForm_LoadFile_Loading_file` | `{0}` = filename | "Loading file {0}..." |

**Sources:** [UE Explorer/Properties/Resources.resx:369-371](), [UE Explorer/Properties/Resources.resx:119-125]()

#### Error and Warning Messages

Messages for user notifications and dialogs:

| Resource Key | Format | Usage Context |
|--------------|--------|---------------|
| `PACKAGE_IS_COMPRESSED` | Multi-line | Package validation failure |
| `INVALID_NAME_INDEX` | `{0}` = index | Data validation error |
| `CLASS_ISNT_SUPPORTED` | `{0}` = class name | Decompilation limitation |
| `COULDNT_SAVE_EXCEPTION` | `{0}` = exception | File save error |

**Sources:** [UE Explorer/Properties/Resources.resx:312-318](), [UE Explorer/Properties/Resources.resx:177-179]()

#### Context Menu Items

Node action labels used in tree views and context menus:

| Resource Key | Display Text | Action |
|--------------|--------------|--------|
| `NodeItem_ViewScript` | "View Script" | Show decompiled UnrealScript |
| `NodeItem_ViewBuffer` | "View Buffer" | Open hex viewer |
| `NodeItem_ViewTokens` | "View Tokens" | Display bytecode tokens |
| `NodeItem_ViewDefaultProperties` | "View DefaultProperties" | Show property data |

**Sources:** [UE Explorer/Properties/Resources.resx:299-301](), [UE Explorer/Properties/Resources.resx:348-350]()

#### Dialog Messages

Confirmation and information dialogs with placeholders:

| Resource Key | Format | Dialog Type |
|--------------|--------|-------------|
| `NEW_VERSION_AVAILABLE_MESSAGE` | `{0}` = current, `{1}` = latest | Update notification |
| `EXPORTED_ALL_PACKAGE_CLASSES` | `{0}` = package, `{1}` = path | Export confirmation |
| `SAVE_QUESTION_WARNING` | Fixed text | Save confirmation |

**Sources:** [UE Explorer/Properties/Resources.resx:126-130](), [UE Explorer/Properties/Resources.resx:196-200]()

### Image Resources

Images are stored as file references and accessed as `System.Drawing.Bitmap` objects:

| Resource Key | File Path | Purpose |
|--------------|-----------|---------|
| `Backwards` | `Resources\Backwards.png` | Navigation button icon |
| `Forwards` | `Resources\Forwards.png` | Navigation button icon |
| `Copy` | `Resources\Copy.png` | Clipboard operation icon |
| `Paste` | `Resources\Paste.png` | Clipboard operation icon |
| `search` | `Resources\Search.png` | Search function icon |
| `History` | `Resources\History.png` | History navigation icon |
| `UE_ProgramLogo` | `UI\Main\ProgramLogo.png` | Application logo |

**Sources:** [UE Explorer/Properties/Resources.resx:133-135](), [UE Explorer/Properties/Resources.resx:171-173](), [UE Explorer/Properties/Resources.resx:253-255]()

## Usage Patterns

### Accessing String Resources

Components throughout the application access resources through the static `Resources` class:

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant Resources as "Properties.Resources"
    participant ResourceManager as "ResourceManager"
    participant ResX as "Resources.resx /<br/>Resources.nl.resx"
    
    UI->>Resources: PACKAGE_LOADING
    Resources->>ResourceManager: GetString("PACKAGE_LOADING", culture)
    ResourceManager->>ResX: Lookup key in culture-specific file
    ResX-->>ResourceManager: "Loading Package..." or "Pakket aan het laden..."
    ResourceManager-->>Resources: Localized string
    Resources-->>UI: Return value
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:39-47]()

### String Formatting

Many resources include format placeholders for dynamic content. The pattern is:

1. Retrieve the format string from resources
2. Use `string.Format` with runtime values

Example pattern:
```csharp
// Resource definition: "Loading file {0}..."
string message = string.Format(
    Resources.ProgramForm_LoadFile_Loading_file,
    filename
);
```

**Sources:** [UE Explorer/Properties/Resources.resx:262-265]()

### Image Resource Usage

Image resources are loaded as bitmaps for use in UI controls:

```csharp
// Example: Setting a button icon
button.Image = Resources.Copy;

// Example: Setting form icon
this.Icon = Icon.FromHandle(Resources.UE_ProgramLogo.GetHicon());
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:130-135]()

## Localization Support

### Culture Selection

The `Resources.Culture` property can be set to override the default culture selection:

```mermaid
graph LR
    Start["Application Start"] --> CheckCulture{"Culture<br/>Specified?"}
    CheckCulture -->|"Yes"| SetCulture["Resources.Culture<br/>= specified culture"]
    CheckCulture -->|"No"| UseCurrent["Use Thread.CurrentUICulture"]
    SetCulture --> ResourceManager["ResourceManager<br/>selects resources"]
    UseCurrent --> ResourceManager
    ResourceManager --> NLCheck{"nl-NL<br/>requested?"}
    NLCheck -->|"Yes"| LoadNL["Load Resources.nl.resx<br/>fallback to Resources.resx"]
    NLCheck -->|"No"| LoadDefault["Load Resources.resx"]
```

From [UE Explorer/Properties/Resources.Designer.cs:54-60]():

```csharp
internal static global::System.Globalization.CultureInfo Culture {
    get {
        return resourceCulture;
    }
    set {
        resourceCulture = value;
    }
}
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:49-61]()

### Supported Languages

| Culture Code | Language | Resource File | Coverage |
|-------------|----------|---------------|----------|
| (default) | English | `Resources.resx` | 100% (base) |
| `nl-NL` | Dutch | `Resources.nl.resx` | ~80% of strings |

The Dutch translation includes most user-facing strings but does not duplicate image resources or URLs that don't require translation.

**Sources:** [UE Explorer/Properties/Resources.nl.resx:1-369]()

### Translation Workflow

To add or update localized strings:

1. Add the English string to `Resources.resx` with a descriptive key name
2. Build the project to regenerate `Resources.Designer.cs`
3. Add translated entries to culture-specific `.resx` files (e.g., `Resources.nl.resx`)
4. Use the same key name in all resource files

Example comparison:

**English** [UE Explorer/Properties/Resources.resx:196-200]():
```xml
<data name="EXPORTED_ALL_PACKAGE_CLASSES" xml:space="preserve">
  <value>Exported all package classes of {0} to {1}

Click Yes if you want to go to the output directory!</value>
</data>
```

**Dutch** [UE Explorer/Properties/Resources.nl.resx:211-215]():
```xml
<data name="EXPORTED_ALL_PACKAGE_CLASSES" xml:space="preserve">
  <value>Alle klassen van {0} zijn naar {1} geëxporteerd.

Klik op ja als je nu naar deze map wilt gebracht worden!</value>
</data>
```

**Sources:** [UE Explorer/Properties/Resources.resx:196-200](), [UE Explorer/Properties/Resources.nl.resx:211-215]()

## Resource Organization

### Naming Conventions

Resource keys follow consistent naming patterns:

| Pattern | Example | Purpose |
|---------|---------|---------|
| `ACTION_DESCRIPTION` | `PACKAGE_LOADING` | Operation status messages |
| `ERROR_DESCRIPTION` | `INVALID_NAME_INDEX` | Error messages |
| `ComponentName_ContextDescription` | `HexView_Offset` | Component-specific labels |
| `NodeItem_ActionName` | `NodeItem_ViewScript` | Context menu actions |
| `DialogContext_TYPE` | `ExceptionDialog_THANKS` | Dialog messages |

**Sources:** [UE Explorer/Properties/Resources.resx:1-422]()

### Resource Key Mapping

```mermaid
graph TB
    subgraph "UI Components"
        PF["ProgramForm"]
        PE["UC_PackageExplorer"]
        HV["HexViewerForm"]
        Opt["UC_Options"]
    end
    
    subgraph "String Resources"
        PF_Strings["'ProgramForm_*'<br/>keys"]
        PE_Strings["'NodeItem_*'<br/>'PACKAGE_*'<br/>keys"]
        HV_Strings["'HexView_*'<br/>keys"]
        Gen_Strings["'SAVE_*'<br/>'ERROR_*'<br/>'SUCCESS'<br/>general keys"]
    end
    
    subgraph "Image Resources"
        Icons["'Backwards'<br/>'Forwards'<br/>'Copy'<br/>'Paste'<br/>'search'<br/>'History'"]
        Logo["'UE_ProgramLogo'"]
    end
    
    PF --> PF_Strings
    PF --> Gen_Strings
    PF --> Logo
    PE --> PE_Strings
    PE --> Gen_Strings
    HV --> HV_Strings
    HV --> Icons
    Opt --> Gen_Strings
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:63-911]()

## Adding New Resources

### Adding String Resources

1. Open `Resources.resx` in Visual Studio's resource editor or XML editor
2. Add a new `<data>` entry with unique key and value
3. Optionally add a `<comment>` for translator context
4. Save the file - `Resources.Designer.cs` will auto-regenerate
5. Add translations to culture-specific files if needed

Example addition:
```xml
<data name="MY_NEW_MESSAGE" xml:space="preserve">
  <value>This is a new message with parameter {0}</value>
  <comment>Shown when user performs action X</comment>
</data>
```

**Sources:** [UE Explorer/Properties/Resources.resx:1-422]()

### Adding Image Resources

1. Place the image file in an appropriate subdirectory (e.g., `Resources\` or `UI\Main\`)
2. Add to `Resources.resx` as a `ResXFileRef`:

```xml
<data name="MyIcon" type="System.Resources.ResXFileRef, System.Windows.Forms">
  <value>..\Resources\MyIcon.png;System.Drawing.Bitmap, ...</value>
</data>
```

3. The generated property will be:
```csharp
internal static System.Drawing.Bitmap MyIcon {
    get {
        object obj = ResourceManager.GetObject("MyIcon", resourceCulture);
        return ((System.Drawing.Bitmap)(obj));
    }
}
```

**Sources:** [UE Explorer/Properties/Resources.resx:133-135](), [UE Explorer/Properties/Resources.Designer.cs:66-71]()

## Best Practices

### Resource Management Guidelines

| Guideline | Rationale |
|-----------|-----------|
| Never modify `Resources.Designer.cs` directly | File is auto-generated and will be overwritten |
| Use descriptive, uppercase key names | Improves searchability and consistency |
| Include format placeholders (`{0}`, `{1}`) where needed | Enables dynamic message construction |
| Add translator comments to complex strings | Provides context for localization |
| Keep image resources separate from string resources | Different update cycles and localization needs |
| Test with non-default culture settings | Verifies fallback behavior |

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:1-9]()

### Localization Considerations

When adding or modifying resources:

- Avoid embedding punctuation in format strings when possible
- Keep sentences complete rather than concatenating fragments
- Consider text expansion in translations (Dutch/German typically 30% longer)
- Use neutral language that works across cultures
- Document any cultural assumptions in comments

Example of proper formatting:
```xml
<!-- Good: Complete sentence with placeholder -->
<data name="FILE_SAVED">
  <value>File {0} has been saved successfully.</value>
</data>

<!-- Avoid: Concatenated fragments -->
<!-- Would require separate "File", "has been saved", "successfully" keys -->
```

**Sources:** [UE Explorer/Properties/Resources.resx:196-200](), [UE Explorer/Properties/Resources.nl.resx:211-215]()

---

# Page: Data Export and Table Nodes

# Data Export and Table Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/ExportHelpers.cs](UE Explorer/ExportHelpers.cs)
- [UE Explorer/Properties/UserHistory.Designer.cs](UE Explorer/Properties/UserHistory.Designer.cs)
- [UE Explorer/UI/Nodes/TableNodes.cs](UE Explorer/UI/Nodes/TableNodes.cs)

</details>



## Purpose and Scope

This document covers two related systems in UE Explorer that enable package data manipulation and display:

1. **Export System** - The `ExportHelpers` class provides batch export functionality to write decompiled UnrealScript classes and package metadata to the file system.
2. **Table Node System** - Tree node implementations (`UTableNode`, `UExportNode`, `UImportNode`) that represent UE package table entries in the user interface with lazy-loaded metadata.

For information about the user-facing export features and UI workflows, see [Export Features](#4.5). For details on how decompilation works, see [Decompilation System](#4.3). For the broader UI component architecture, see [User Interface Components](#4.2).

---

## System Overview

The export and table node systems work together to transform in-memory package representations into persistent files and visual tree structures. The export system writes decompiled content to disk in batch operations, while table nodes provide interactive UI representations of package metadata with on-demand expansion.

**Export System Architecture**

```mermaid
graph TB
    subgraph "Input"
        Package["UnrealPackage<br/>In-Memory Package"]
        NTL["NativesTablePackage<br/>Function Mappings"]
    end
    
    subgraph "ExportHelpers Static Methods"
        Init["InitializeExportDirectory()<br/>Creates folder structure"]
        Export["ExportPackageClasses()<br/>Main export orchestrator"]
        UPKG["CreateUPKGFile()<br/>Writes package flags"]
    end
    
    subgraph "Processing"
        Load["Load Native Table<br/>From NTLPath"]
        Filter["Filter UClass objects<br/>With ExportTable"]
        Decompile["Decompile each UClass<br/>or ScriptText"]
        Write["Write .uc files<br/>ANSI encoding"]
    end
    
    subgraph "Output"
        Dir["AppData/Exported/<br/>PackageName/Classes/"]
        UCFiles["*.uc files<br/>One per class"]
        UPKGFile["*.upkg file<br/>Package flags"]
    end
    
    Package --> Export
    Export --> Init
    Init --> Dir
    Export --> Load
    Load --> NTL
    Load --> Filter
    Filter --> Package
    Filter --> Decompile
    Decompile --> Write
    Write --> UCFiles
    Export --> UPKG
    UPKG --> UPKGFile
```

**Table Node Type Hierarchy**

```mermaid
graph TB
    TreeNode["TreeNode<br/>.NET WinForms Base"]
    IContainsTable["IContainsTable<br/>Table property"]
    IDecompilable["IDecompilableObject<br/>Decompile method"]
    
    UTableNode["UTableNode<br/>Abstract base class"]
    UExportNode["UExportNode<br/>Export table representation"]
    UImportNode["UImportNode<br/>Import table representation"]
    
    UObjectTableItem["UObjectTableItem<br/>UELib table entry"]
    UExportTableItem["UExportTableItem<br/>Export metadata"]
    UImportTableItem["UImportTableItem<br/>Import metadata"]
    
    TreeNode --> UTableNode
    IContainsTable --> UTableNode
    IDecompilable --> UTableNode
    UTableNode --> UExportNode
    UTableNode --> UImportNode
    
    UObjectTableItem -.->|"Stored in"| UTableNode
    UExportTableItem -.->|"Specialized in"| UExportNode
    UImportTableItem -.->|"Specialized in"| UImportNode
```

Sources: [UE Explorer/ExportHelpers.cs:1-86](), [UE Explorer/UI/Nodes/TableNodes.cs:1-166]()

---

## ExportHelpers Class

The `ExportHelpers` static class provides methods for exporting package contents to the file system. All exports are written to a centralized location under the application data directory.

### Directory Structure

| Constant | Value | Purpose |
|----------|-------|---------|
| `ExportedDir` | `"Exported"` | Top-level export directory name |
| `ClassesDir` | `"Classes"` | Subdirectory for .uc files |
| `PackageExportPath` | `{AppData}/Exported` | Base path for all exports |

The export directory structure follows this pattern:

```
{AppData}/
└── Exported/
    └── {PackageName}/
        ├── Classes/
        │   ├── ClassName1.uc
        │   ├── ClassName2.uc
        │   └── ...
        └── {PackageName}.upkg
```

**InitializeExportDirectory Method**

```mermaid
flowchart TD
    Start["InitializeExportDirectory(package)"]
    BuildPath["Build path:<br/>PackageExportPath + PackageName"]
    CheckExists{"Directory<br/>exists?"}
    GetFiles["Get all files in directory"]
    DeleteLoop["Delete each file"]
    CreateClasses["Create Classes subdirectory"]
    Return["Return classPath"]
    
    Start --> BuildPath
    BuildPath --> CheckExists
    CheckExists -->|Yes| GetFiles
    CheckExists -->|No| CreateClasses
    GetFiles --> DeleteLoop
    DeleteLoop --> CreateClasses
    CreateClasses --> Return
```

The method ensures a clean export directory by deleting existing files before creating the `Classes` subdirectory. This prevents stale files from previous exports.

Sources: [UE Explorer/ExportHelpers.cs:19-33]()

---

### Package Export Process

The `ExportPackageClasses()` method orchestrates the complete export workflow for a package.

**Export Process Flow**

```mermaid
sequenceDiagram
    participant Client
    participant ExportHelpers
    participant Program
    participant FileSystem
    participant UELib
    participant UClass
    
    Client->>ExportHelpers: ExportPackageClasses(package, exportScripts)
    ExportHelpers->>Program: LoadConfig()
    Program-->>ExportHelpers: Configuration loaded
    
    ExportHelpers->>ExportHelpers: InitializeExportDirectory()
    ExportHelpers->>FileSystem: Create directory structure
    
    ExportHelpers->>FileSystem: Open NTL file (NTLPath)
    FileSystem-->>ExportHelpers: NTL file stream
    ExportHelpers->>UELib: NativesTablePackage.Deserialize()
    UELib-->>ExportHelpers: package.NTLPackage
    
    loop For each UClass object
        ExportHelpers->>UClass: Check ExportTable != null
        alt exportScripts && ScriptText != null
            ExportHelpers->>UClass: ScriptText.Decompile()
        else
            ExportHelpers->>UClass: Decompile()
        end
        UClass-->>ExportHelpers: exportContent string
        ExportHelpers->>FileSystem: WriteAllText(ClassName.uc, ANSI)
    end
    
    ExportHelpers->>ExportHelpers: CreateUPKGFile(package, exportPath)
    ExportHelpers->>FileSystem: Write .upkg file
    ExportHelpers-->>Client: Return exportPath
```

**Key Implementation Details**

| Aspect | Implementation |
|--------|----------------|
| Configuration Loading | Calls `Program.LoadConfig()` to ensure current settings |
| Native Table Loading | Reads from `{StartupPath}/Native Tables/{NTLPath}.NTL` |
| Object Filtering | `Objects.Where(o => o is UClass && o.ExportTable != null)` |
| Script vs Class Export | `exportScripts` parameter controls whether to use `ScriptText` or full class decompilation |
| Encoding | All .uc files written with `UnrealEncoding.ANSI` |
| Error Handling | Exceptions logged to console, export continues with remaining classes |

Sources: [UE Explorer/ExportHelpers.cs:50-84]()

---

### UPKG File Generation

The `.upkg` file stores package-level metadata in INI format. This file accompanies exported classes to preserve package flags.

**CreateUPKGFile Method**

The method writes a simple INI-formatted file with package flags extracted from the `PackageSummary`:

```mermaid
graph LR
    Package["UnrealPackage<br/>package.Summary.PackageFlags"]
    Extract["Extract boolean flags:<br/>AllowDownload<br/>ClientOptional<br/>ServerSideOnly"]
    Format["Format as INI:<br/>[Flags]<br/>Key=Value pairs"]
    Write["File.WriteAllLines()<br/>PackageName.upkg"]
    
    Package --> Extract
    Extract --> Format
    Format --> Write
```

**UPKG File Format**

```ini
[Flags]
AllowDownload=True
ClientOptional=False
ServerSideOnly=False
```

Each flag corresponds to a `PackageFlag` enumeration value checked against the package's `PackageFlags` property. The file extension is defined by `UnrealExtensions.UnrealFlagsExt`.

Sources: [UE Explorer/ExportHelpers.cs:35-48]()

---

## Table Node System

The table node classes provide tree view representations of UE package table entries (exports and imports). These nodes implement lazy loading to improve UI performance when displaying large packages.

### UTableNode Abstract Base

`UTableNode` serves as the abstract base class for all table item nodes, implementing common interfaces and defining the contract for derived classes.

**Class Structure**

| Member | Type | Purpose |
|--------|------|---------|
| `Table` | `UObjectTableItem` | Reference to underlying UELib table entry |
| `Object` | `IUnrealDecompilable` | Property exposing `Table.Object` |
| `_IsInitialized` | `bool` | Tracks whether child nodes have been built |
| `Expanded()` | `abstract void` | Called when node is expanded in tree view |
| `Selected()` | `abstract void` | Called when node is selected (unused in current implementation) |
| `Decompile()` | `abstract string` | Returns decompiled representation of table entry |

**Interface Implementations**

- `IContainsTable`: Provides access to the `UObjectTableItem` table entry
- `IDecompilableObject`: Exposes the `Decompile()` method for text generation

Sources: [UE Explorer/UI/Nodes/TableNodes.cs:8-20]()

---

### UExportNode Implementation

`UExportNode` represents an export table entry, displaying rich metadata about objects defined within the package.

**Lazy Loading Pattern**

```mermaid
stateDiagram-v2
    [*] --> Created: Constructor
    Created --> Placeholder: Add "Loading..." dummy node
    Placeholder --> Expanded: User expands node
    Expanded --> BuildChildren: First expansion
    BuildChildren --> Initialized: _IsInitialized = true
    Initialized --> Expanded: Subsequent expansions
    Expanded --> Expanded: No-op if initialized
```

**Child Node Structure**

When expanded, `UExportNode` builds child nodes displaying export metadata:

```mermaid
graph TD
    Root["UExportNode<br/>Export table entry"]
    
    Flags["ObjectFlags:XXXXXXXX<br/>Tooltip shows flag names"]
    ExportFlags["Export Flags:<br/>Flag string"]
    Object["Object:<br/>Table.ToString()"]
    Class["Class:<br/>Table.Class"]
    Super["Super:<br/>Table.Super"]
    Outer["Outer:<br/>Table.Outer"]
    Archetype["Archetype:<br/>Table.Archetype"]
    Components["Components<br/>Component list"]
    PackageFlags["PackageFlags:<br/>Value"]
    PackageGuid["PackageGuid:<br/>GUID value"]
    Size["Object Size:<br/>SerialSize bytes"]
    Offset["Object Offset:<br/>SerialOffset"]
    
    Root --> Flags
    Root --> ExportFlags
    Root --> Object
    Root --> Class
    Root --> Super
    Root --> Outer
    Root --> Archetype
    Root --> Components
    Root --> PackageFlags
    Root --> PackageGuid
    Root --> Size
    Root --> Offset
```

**Conditional Node Creation**

Child nodes are only created if the corresponding data exists:

| Condition | Node Created |
|-----------|--------------|
| `ObjectFlags != 0` | ObjectFlags node with hex value and tooltip |
| `ExportFlags != 0` | Export Flags node with string representation |
| Always | Object node showing table string |
| `ClassIndex != 0` | Class node |
| `SuperIndex != 0` | Super node |
| `OuterIndex != 0` | Outer node |
| `ArchetypeIndex != 0` | Archetype node |
| `ComponentMap.Count > 0` | Components parent with child entries |
| `PackageFlags != 0` | PackageFlags node |
| `PackageGuid != Guid.Empty` | PackageGuid node |
| `SerialSize > 0` | Object Size and Object Offset nodes |

**Decompile Method**

The `Decompile()` method returns a combined string representation:

```
{Table.ToString(true)}

{Object.Decompile()}
```

This includes both the table entry metadata and the decompiled object content (if the object implements `IUnrealDecompilable`).

Sources: [UE Explorer/UI/Nodes/TableNodes.cs:22-120]()

---

### UImportNode Implementation

`UImportNode` represents an import table entry, which references objects defined in external packages. Imports have simpler metadata than exports.

**Child Node Structure**

```mermaid
graph TD
    Root["UImportNode<br/>Import table entry"]
    
    Object["Object:<br/>Table.ToString()"]
    Class["Class:<br/>Table.ClassName"]
    Package["Package:<br/>Table.ClassPackageName"]
    Outer["Outer:<br/>Table.Outer"]
    
    Root --> Object
    Root --> Class
    Root --> Package
    Root --> Outer
```

**Child Nodes**

| Node | Source | Condition |
|------|--------|-----------|
| Object | `Table.ToString()` | Always |
| Class | `Table.ClassName` | Always |
| Package | `Table.ClassPackageName` | Always |
| Outer | `Table.Outer` | `OuterIndex != 0` |

**Decompile Method**

Import nodes return only the table entry string representation:

```
{Table.ToString(true)}
```

Unlike exports, imports don't have decompilable object content since they reference external definitions.

Sources: [UE Explorer/UI/Nodes/TableNodes.cs:122-165]()

---

## Integration Points

The export and table node systems integrate with other UE Explorer components:

**Export System Integration**

```mermaid
graph TB
    subgraph "User Interface"
        PackageExplorer["UC_PackageExplorer<br/>Export menu commands"]
        ContextMenu["Context menus<br/>Export selected items"]
    end
    
    subgraph "ExportHelpers"
        Export["ExportPackageClasses()"]
        Init["InitializeExportDirectory()"]
        UPKG["CreateUPKGFile()"]
    end
    
    subgraph "Configuration"
        Program["Program.cs<br/>LoadConfig()"]
        Options["Program.Options<br/>NTLPath property"]
    end
    
    subgraph "UELib"
        Package["UnrealPackage<br/>Objects collection"]
        NTL["NativesTablePackage<br/>Deserialization"]
        Decompiler["IUnrealDecompilable<br/>Decompile()"]
    end
    
    subgraph "File System"
        AppData["AppData directory"]
        NTLFiles["Native Tables/*.NTL"]
        Output["Exported/PackageName/"]
    end
    
    PackageExplorer --> Export
    ContextMenu --> Export
    Export --> Program
    Export --> Init
    Export --> UPKG
    Program --> Options
    Export --> NTLFiles
    NTLFiles --> NTL
    Export --> Package
    Package --> Decompiler
    Init --> AppData
    Export --> Output
```

**Table Node Integration**

```mermaid
graph TB
    subgraph "Package Explorer UI"
        TreeView["TreeView controls<br/>Dependencies, Content"]
        Selection["TreeView.SelectedNode"]
    end
    
    subgraph "Table Nodes"
        UTableNode["UTableNode base"]
        UExportNode["UExportNode"]
        UImportNode["UImportNode"]
    end
    
    subgraph "UELib Tables"
        ExportTable["List&lt;UExportTableItem&gt;"]
        ImportTable["List&lt;UImportTableItem&gt;"]
    end
    
    subgraph "Display Components"
        TextEditor["TextEditorPanel<br/>Decompiled output"]
        PropertyGrid["Property displays<br/>Metadata"]
    end
    
    TreeView --> UTableNode
    UTableNode --> UExportNode
    UTableNode --> UImportNode
    
    UExportNode -.->|"References"| ExportTable
    UImportNode -.->|"References"| ImportTable
    
    Selection --> TextEditor
    UTableNode --> TextEditor
    UExportNode --> PropertyGrid
    UImportNode --> PropertyGrid
```

Sources: [UE Explorer/ExportHelpers.cs:1-86](), [UE Explorer/UI/Nodes/TableNodes.cs:1-166]()

---

## Usage Patterns

### Exporting a Package

The typical usage pattern for exporting a package programmatically:

```csharp
// Called from Package Explorer UI
string exportPath = package.ExportPackageClasses(exportScripts: false);

// Export path format: {AppData}/Exported/{PackageName}/Classes/
// Files created:
// - {PackageName}/Classes/*.uc (one per UClass)
// - {PackageName}/{PackageName}.upkg (package flags)
```

The `exportScripts` parameter controls whether to export:
- `false`: Full class decompilation via `UClass.Decompile()`
- `true`: Script text only via `UClass.ScriptText.Decompile()` (if available)

### Creating Table Nodes

Table nodes are typically created when populating tree views:

```csharp
// Create export node
var exportNode = new UExportNode();
exportNode.Table = exportTableItem;  // UExportTableItem from UELib
exportNode.Text = exportTableItem.ObjectName;
treeView.Nodes.Add(exportNode);

// Create import node
var importNode = new UImportNode();
importNode.Table = importTableItem;  // UImportTableItem from UELib
importNode.Text = importTableItem.ObjectName;
treeView.Nodes.Add(importNode);
```

Both node types add a dummy "Loading..." child node in their constructors to enable the expand icon. The actual child nodes are built lazily when `Expanded()` is called.

### Accessing Node Data

Components can access table node data through interfaces:

```csharp
// Via IContainsTable interface
if (selectedNode is IContainsTable tableNode)
{
    UObjectTableItem table = tableNode.Table;
    // Access table metadata
}

// Via IDecompilableObject interface
if (selectedNode is IDecompilableObject decompilableNode)
{
    string decompiledText = decompilableNode.Decompile();
    // Display in text editor
}

// Direct casting for type-specific operations
if (selectedNode is UExportNode exportNode)
{
    UExportTableItem exportTable = exportNode.Table;
    // Access export-specific properties
}
```

Sources: [UE Explorer/ExportHelpers.cs:50-84](), [UE Explorer/UI/Nodes/TableNodes.cs:8-20]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/.gitignore](UE Explorer/.gitignore)
- [UE Explorer/Development/IExtension.cs](UE Explorer/Development/IExtension.cs)
- [UE Explorer/UI/Dialogs/AboutDialog.Designer.cs](UE Explorer/UI/Dialogs/AboutDialog.Designer.cs)
- [UE Explorer/UI/Dialogs/AboutDialog.cs](UE Explorer/UI/Dialogs/AboutDialog.cs)
- [UE Explorer/UI/Dialogs/AboutDialog.resx](UE Explorer/UI/Dialogs/AboutDialog.resx)
- [UE Explorer/UI/Dialogs/ExceptionDialog.cs](UE Explorer/UI/Dialogs/ExceptionDialog.cs)
- [UE Explorer/UI/Dialogs/NameReferenceInputDialog.nl.resx](UE Explorer/UI/Dialogs/NameReferenceInputDialog.nl.resx)
- [UE Explorer/UI/Dialogs/NameReferenceInputDialog.resx](UE Explorer/UI/Dialogs/NameReferenceInputDialog.resx)
- [UE Explorer/UI/Dialogs/ObjectReferenceInputDialog.cs](UE Explorer/UI/Dialogs/ObjectReferenceInputDialog.cs)
- [UE Explorer/UI/Dialogs/StructureInputDialog.cs](UE Explorer/UI/Dialogs/StructureInputDialog.cs)
- [UE Explorer/UI/Dialogs/StructureInputDialog.nl.resx](UE Explorer/UI/Dialogs/StructureInputDialog.nl.resx)

</details>



This page documents the various dialog windows and input components used throughout UE Explorer's user interface. These components provide specialized functionality for user interaction, input collection, error reporting, and information display.

For information about the Package Explorer UI components (trees, tables, metadata displays), see [Package Explorer User Interface Components](#4.2). For the hex viewer interface, see [Hex Viewer Control](#5.1). For the script editor interface, see [Script Editor](#6).

## Overview

UE Explorer implements several reusable dialog components that serve specific purposes across the application:

| Dialog Class | Purpose | Usage Context |
|--------------|---------|---------------|
| `AboutDialog` | Display version, credits, license info | Help menu |
| `StructureInputDialog` | Select structure type and name | Hex viewer metadata annotation |
| `ObjectReferenceInputDialog` | Pick object from package | Hex viewer data editing |
| `NameReferenceInputDialog` | Select name from name table | Hex viewer data editing |
| `ExceptionDialog` | Display errors and send reports | Global exception handling |

These dialogs follow Windows Forms design patterns and integrate with the application's localization system for multi-language support.

**Sources:** [UI/Dialogs/AboutDialog.cs:1-67](), [UI/Dialogs/StructureInputDialog.cs:1-16](), [UI/Dialogs/ObjectReferenceInputDialog.cs:1-36](), [UI/Dialogs/ExceptionDialog.cs:1-72]()

## Dialog Component Architecture

The following diagram shows how dialog components integrate with the main application and their primary use cases:

```mermaid
graph TB
    ProgramForm["ProgramForm<br/>(Main Window)"]
    HexViewerForm["HexViewerForm"]
    HexMetaInfo["HexMetaInfo"]
    ExceptionHandler["Global Exception Handler"]
    
    subgraph "Dialog Components"
        AboutDialog["AboutDialog"]
        StructureInputDialog["StructureInputDialog"]
        ObjectReferenceInputDialog["ObjectReferenceInputDialog"]
        NameReferenceInputDialog["NameReferenceInputDialog"]
        ExceptionDialog["ExceptionDialog"]
    end
    
    subgraph "Supporting Components"
        SendDialog["SendDialog"]
        ResourcesResx["Resources.resx"]
        DonatorsData["Donators Data (Web)"]
    end
    
    ProgramForm -->|"Help > About"| AboutDialog
    HexViewerForm -->|"Annotate Structure"| StructureInputDialog
    HexMetaInfo -->|"User Input"| StructureInputDialog
    HexViewerForm -->|"Edit Object Reference"| ObjectReferenceInputDialog
    HexViewerForm -->|"Edit Name Reference"| NameReferenceInputDialog
    ExceptionHandler -->|"Unhandled Exception"| ExceptionDialog
    
    AboutDialog -->|"Downloads"| DonatorsData
    ExceptionDialog -->|"Send Report"| SendDialog
    AboutDialog -.->|"Localization"| ResourcesResx
    ExceptionDialog -.->|"Localization"| ResourcesResx
```

**Sources:** [UI/Dialogs/AboutDialog.cs:11-66](), [UI/Dialogs/StructureInputDialog.cs:6-15](), [UI/Dialogs/ObjectReferenceInputDialog.cs:10-35](), [UI/Dialogs/ExceptionDialog.cs:10-71]()

## About Dialog

The `AboutDialog` displays application information, credits, and license details. It is accessed through the Help menu in the main application window.

### Component Structure

```mermaid
classDiagram
    class AboutDialog {
        +Label VersionLabel
        +Label CopyrightLabel
        +LinkLabel LinkLabel
        +DataGridView DonatorsGrid
        +DataSet DonatorsSet
        +LinkLabel DonateLink
        +LinkLabel LicenseLink
        -const string DONATORS_URL
        +AboutDialog()
        -void AboutForm_Load(sender, e)
        -void AboutForm_Shown(sender, e)
        -void InitializeDonators()
        -string AssemblyCopyright
        -void LicenseLink_LinkClicked(sender, e)
    }
    
    class Form {
        <<Windows Forms>>
    }
    
    AboutDialog --|> Form
    
    note for AboutDialog "Displays version info,\ncredits, license,\nand donator list"
```

**Sources:** [UI/Dialogs/AboutDialog.cs:11-66](), [UI/Dialogs/AboutDialog.Designer.cs:1-273]()

### Key Features

The `AboutDialog` implements several dynamic features beyond static information display:

1. **Version Display**: Retrieves application version from `ProgramForm.Version` and formats it using localized resource strings [UI/Dialogs/AboutDialog.cs:22]().

2. **Copyright Information**: Uses reflection to extract copyright from assembly attributes [UI/Dialogs/AboutDialog.cs:52-59]().

3. **Donator List**: Downloads and displays donator information from a remote XML file at `https://eliotvu.com/files/donators.txt` [UI/Dialogs/AboutDialog.cs:32-50]().

4. **License Viewing**: Opens the local `license.html` file when the license link is clicked [UI/Dialogs/AboutDialog.cs:61-64]().

5. **Credits Display**: Shows third-party library credits including:
   - Storm.TabControl (Theodor Storm Kristensen)
   - ICSharpCode.AvalonEdit (Daniel Grunwald)
   - Eliot.UELib (Eliot van Uytfanghe)
   
**Sources:** [UI/Dialogs/AboutDialog.cs:19-64](), [UI/Dialogs/AboutDialog.Designer.cs:31-258]()

### Localization

The About dialog supports localization through `.resx` files. The dialog is marked as `Localizable = true` in the designer [UI/Dialogs/AboutDialog.resx:814-815](), allowing translated strings to be provided for different cultures.

**Sources:** [UI/Dialogs/AboutDialog.resx:814-815]()

## Input Dialogs

Input dialogs provide specialized UI for collecting structured data from users, primarily used in the hex viewer system for editing package data.

### Structure Input Dialog

The `StructureInputDialog` allows users to specify a structure type and name when annotating binary data regions in the hex viewer.

```mermaid
classDiagram
    class StructureInputDialog {
        +ComboBox typeComboBox
        +ComboBox nameComboBox
        +string InputStructType
        +string InputStructName
        +StructureInputDialog()
        -void StructureInputDialog_Shown(sender, e)
    }
    
    class Form {
        <<Windows Forms>>
    }
    
    StructureInputDialog --|> Form
    
    note for StructureInputDialog "Used by HexMetaInfo\nfor structure annotation"
```

The dialog exposes two properties:
- `InputStructType`: Returns the selected structure type from the combo box [UI/Dialogs/StructureInputDialog.cs:10]()
- `InputStructName`: Returns the selected structure name from the combo box [UI/Dialogs/StructureInputDialog.cs:12]()

On display, the dialog automatically focuses the type combo box for immediate user input [UI/Dialogs/StructureInputDialog.cs:14]().

**Sources:** [UI/Dialogs/StructureInputDialog.cs:6-16](), [UI/Dialogs/StructureInputDialog.nl.resx:1-126]()

### Object Reference Input Dialog

The `ObjectReferenceInputDialog` enables users to select object references from a package's object table. This is used when editing object reference fields in the hex viewer.

```mermaid
classDiagram
    class ObjectReferenceInputDialog {
        +UObject DefaultObjectReference
        +UnrealPackage Linker
        +ComboBox inputComboBox
        +UObject InputObjectReference
        +ObjectReferenceInputDialog()
        -void ObjectReferenceInputDialog_Load(sender, e)
        -void ObjectReferenceInputDialog_Shown(sender, e)
        -void inputComboBox_DrawItem(sender, e)
    }
    
    class UObject {
        <<UELib>>
        +string GetReferencePath()
    }
    
    class UnrealPackage {
        <<UELib>>
        +List~UObject~ Objects
    }
    
    ObjectReferenceInputDialog --> UnrealPackage
    ObjectReferenceInputDialog --> UObject
```

Key implementation details:

1. **Object Population**: On load, the dialog populates the combo box with all objects from the linked package [UI/Dialogs/ObjectReferenceInputDialog.cs:19-26]():
   ```csharp
   object[] items = Linker.Objects.ToArray<object>();
   inputComboBox.Items.AddRange(items);
   inputComboBox.SelectedItem = DefaultObjectReference;
   ```

2. **Custom Drawing**: Implements custom item drawing to display object reference paths instead of default `ToString()` output [UI/Dialogs/ObjectReferenceInputDialog.cs:30-34]():
   ```csharp
   var obj = (UObject)inputComboBox.Items[e.Index];
   TextRenderer.DrawText(e.Graphics, obj.GetReferencePath(), 
       inputComboBox.Font, e.Bounds, inputComboBox.ForeColor);
   ```

3. **Contract Validation**: Uses `Contract.Assert` to ensure the `Linker` property is set before use [UI/Dialogs/ObjectReferenceInputDialog.cs:21]().

**Sources:** [UI/Dialogs/ObjectReferenceInputDialog.cs:10-36]()

### Name Reference Input Dialog

The `NameReferenceInputDialog` (inferred from `.resx` files) provides a similar interface for selecting names from a package's name table. It includes:
- A combo box for name selection (`inputComboBox`)
- A numeric up-down control for index specification (`numberNumericUpDown`)
- Localized labels and text

The dialog supports both combo box selection and direct numeric input, allowing users to specify name table entries by either browsing or entering an index directly.

**Sources:** [UI/Dialogs/NameReferenceInputDialog.resx:1-243](), [UI/Dialogs/NameReferenceInputDialog.nl.resx:1-20]()

## Exception Dialog

The `ExceptionDialog` provides a user-friendly interface for displaying unhandled exceptions and optionally sending error reports to developers.

### Exception Display Flow

```mermaid
flowchart TD
    Start["Unhandled Exception"] --> Show["ExceptionDialog.Show(error, exception)"]
    Show --> Format["Format Exception Data"]
    Format --> Display["Display Dialog"]
    Display --> UserChoice{User Action}
    
    UserChoice -->|Cancel| Close["Close Dialog"]
    UserChoice -->|"OK (Send Report)"| SendDialog["Open SendDialog"]
    
    SendDialog --> UserInfo{User Provides Info?}
    UserInfo -->|Yes| PostReport["POST to Website API"]
    UserInfo -->|No| Close
    
    PostReport --> Success{POST Success?}
    Success -->|Yes| ShowSuccess["Show Success Message"]
    Success -->|No| ShowError["Show Error Message"]
    
    ShowSuccess --> Close
    ShowError --> Close
    Close --> End["End"]
```

**Sources:** [UI/Dialogs/ExceptionDialog.cs:10-72]()

### Implementation Details

The `ExceptionDialog` class provides a static `Show` method that handles the entire exception reporting workflow [UI/Dialogs/ExceptionDialog.cs:17-38]():

1. **Exception Formatting**: Cleans up file paths in exception messages and stack traces by removing development-specific path prefixes [UI/Dialogs/ExceptionDialog.cs:21-31]():
   ```csharp
   exceptionDialog.ExceptionStack.Text = String.Format("Thrown by:{0}\r\n{1}{2}", 
       exception.TargetSite.Name, exception.StackTrace, exception.InnerException
   );
   exceptionDialog.ExceptionStack.Text = exceptionDialog.ExceptionStack.Text.Replace(
       @"C:\Users\Eliot\Documents\Visual Studio 2010\Projects\", 
       String.Empty
   );
   ```

2. **Report Submission**: If the user chooses to send a report, the dialog opens a `SendDialog` for additional information, then POSTs data to the website [UI/Dialogs/ExceptionDialog.cs:40-69]():
   ```csharp
   var postData = "data[reports][log]=" + HttpUtility.UrlEncode(logData)
       + "&data[reports][title]=" + HttpUtility.UrlEncode(ExceptionError.Text)
       + "&data[reports][description]=" + HttpUtility.UrlEncode(sendDialog.InfoText.Text)
       + "&data[reports][reporter_email]=" + HttpUtility.UrlEncode(sendDialog.Email.Text);
   
   WebRequest.Create(Program.WEBSITE_URL + "report/send/").Post(postData);
   ```

3. **User Feedback**: Shows localized success or error messages using resource strings [UI/Dialogs/ExceptionDialog.cs:58-67]():
   - Success: `Resources.ExceptionDialog_THANKS`
   - Failure: `Resources.ExceptionDialog_FAIL`

**Sources:** [UI/Dialogs/ExceptionDialog.cs:10-72]()

## Common Dialog Patterns

All dialogs in UE Explorer follow consistent design patterns:

### Pattern Summary

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **Localization** | `.resx` and `.nl.resx` files | Multi-language support |
| **Modal Display** | `ShowDialog()` calls | Blocking user interaction |
| **Property Exposure** | Public getters for input | Type-safe result access |
| **Designer Separation** | `.Designer.cs` files | Visual design isolation |
| **Focus Management** | `_Shown` event handlers | Keyboard usability |

### Localization Architecture

```mermaid
graph LR
    Dialog["Dialog Form"]
    
    subgraph "Resource Files"
        DefaultResx["[Dialog].resx<br/>(English)"]
        DutchResx["[Dialog].nl.resx<br/>(Dutch)"]
    end
    
    Runtime["Runtime Culture"]
    
    Runtime -->|"Culture = nl-NL"| DutchResx
    Runtime -->|"Culture = en-US"| DefaultResx
    DefaultResx --> Dialog
    DutchResx --> Dialog
```

Each dialog with localizable content provides:
- A base `.resx` file with English strings
- An optional `.nl.resx` file with Dutch translations
- The `$this.Localizable` metadata set to `true` in the base `.resx`

At runtime, the .NET resource system automatically selects the appropriate resource file based on the current UI culture.

**Sources:** [UI/Dialogs/AboutDialog.resx:814-815](), [UI/Dialogs/StructureInputDialog.nl.resx:1-126](), [UI/Dialogs/NameReferenceInputDialog.nl.resx:1-20]()

### Designer Pattern

All dialogs separate visual design from logic using the partial class pattern:
- `[Dialog].cs`: Contains business logic and event handlers
- `[Dialog].Designer.cs`: Contains auto-generated UI initialization code

This separation ensures that manual code changes don't interfere with the Windows Forms designer and vice versa. The designer file includes:
- Component initialization in `InitializeComponent()`
- Resource string application
- Layout and positioning
- Event handler wiring

**Sources:** [UI/Dialogs/AboutDialog.cs:11](), [UI/Dialogs/AboutDialog.Designer.cs:29-258]()