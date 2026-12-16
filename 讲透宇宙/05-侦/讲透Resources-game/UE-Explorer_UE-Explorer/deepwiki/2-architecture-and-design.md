<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 2 Architecture and Design · fetched 2026-11-16 -->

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

