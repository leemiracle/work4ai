<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 9 Extension System · fetched 2026-11-16 -->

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

