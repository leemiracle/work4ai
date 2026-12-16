<!-- source: DeepWiki mcp.deepwiki.com · repo nesrak1/UABEA · page 4 Main Application · fetched 2026-11-16 -->

# Main Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TextAssetPlugin/TextAssetPlugin.csproj](TextAssetPlugin/TextAssetPlugin.csproj)
- [TexturePlugin/TexturePlugin.csproj](TexturePlugin/TexturePlugin.csproj)
- [TexturePluginPreview/TexturePluginPreview.csproj](TexturePluginPreview/TexturePluginPreview.csproj)
- [UABEAvalonia/App.axaml](UABEAvalonia/App.axaml)
- [UABEAvalonia/Program.cs](UABEAvalonia/Program.cs)
- [UABEAvalonia/TextHighlighting/UABEDumpRegistryOptions.cs](UABEAvalonia/TextHighlighting/UABEDumpRegistryOptions.cs)
- [UABEAvalonia/ThemeHandler.cs](UABEAvalonia/ThemeHandler.cs)
- [UABEAvalonia/UABEAvalonia.csproj](UABEAvalonia/UABEAvalonia.csproj)

</details>



## Overview

The Main Application is the core executable component of UABEA (Unity Asset Bundle Extractor Avalonia), providing both a graphical user interface and command-line interface for inspecting and modifying Unity asset bundles. This page documents the main application's architecture, components, and functionality. For information about the core libraries that power the application, see [Core Libraries](#3).

Sources: [UABEAvalonia/UABEAvalonia.csproj:1-94](), [UABEAvalonia/Program.cs:1-84]()

## Architecture Overview

The UABEA Main Application is built using the Avalonia UI framework, providing a cross-platform interface that works on both Windows and Linux. The application serves as a host for plugins that extend its functionality while providing core asset management capabilities.

```mermaid
graph TD
    subgraph "Main Application Components"
        Program["Program<br>(Entry Point)"]
        App["App<br>(Avalonia Application)"]
        MainWindow["MainWindow<br>(Primary UI)"]
        InfoWindow["InfoWindow<br>(Asset Inspector)"]
        ThemeHandler["ThemeHandler<br>(UI Theming)"]
        CommandLineHandler["CommandLineHandler<br>(CLI Operations)"]
        AssetWorkspace["AssetWorkspace<br>(Asset Management)"]
        PluginLoader["PluginLoader<br>(Plugin System)"]
    end

    subgraph "Core Libraries"
        AssetsTools["AssetsTools.NET<br>(Core Asset Manipulation)"]
    end

    subgraph "Plugins"
        TexturePlugin["TexturePlugin"]
        TextAssetPlugin["TextAssetPlugin"]
        AudioClipPlugin["AudioClipPlugin"]
        FontPlugin["FontPlugin"]
    end

    Program --> App
    App --> MainWindow
    MainWindow --> InfoWindow
    MainWindow --> ThemeHandler
    Program --> CommandLineHandler
    
    InfoWindow --> AssetWorkspace
    CommandLineHandler --> AssetWorkspace
    
    MainWindow --> PluginLoader
    PluginLoader --> TexturePlugin
    PluginLoader --> TextAssetPlugin
    PluginLoader --> AudioClipPlugin
    PluginLoader --> FontPlugin
    
    AssetWorkspace --> AssetsTools
    TexturePlugin --> AssetsTools
    TextAssetPlugin --> AssetsTools
    AudioClipPlugin --> AssetsTools
    FontPlugin --> AssetsTools
```

Sources: [UABEAvalonia/Program.cs:11-83](), [UABEAvalonia/App.axaml:1-20](), [UABEAvalonia/ThemeHandler.cs:1-31]()

## Application Components

### Program Entry Point

The `Program` class serves as the entry point for the application, handling command-line arguments and exceptions, and determining whether to launch the GUI or CLI interface.

```mermaid
flowchart TD
    Start["Program.Main()"] --> CheckArgs{"Args > 0?"}
    CheckArgs -->|"Yes"| CLI["Run CommandLineHandler"]
    CheckArgs -->|"No"| GUI["Start Avalonia UI"]
    
    GUI --> BuildApp["BuildAvaloniaApp()"]
    BuildApp --> ConfigureApp["Configure App"]
    ConfigureApp --> DetectPlatform["Use Platform Detection"]
    DetectPlatform --> Launch["Launch Application"]
    
    Start --> SetupExceptionHandler["Set Up Global Exception Handler"]
    SetupExceptionHandler --> LogCrashesToFile["Log Crashes to uabeacrash.log"]
```

Sources: [UABEAvalonia/Program.cs:11-83]()

### Theming System

The `ThemeHandler` provides a centralized system for managing the application's theme (light/dark mode). It interfaces with Avalonia's theme system.

```mermaid
flowchart LR
    subgraph "ThemeHandler"
        UseDarkTheme["UseDarkTheme Property"]
    end
    
    subgraph "Avalonia Application"
        ThemeVariant["ThemeVariant"]
    end
    
    UseDarkTheme -->|"set"| SetTheme["Set Application RequestedThemeVariant"]
    SetTheme -->|"Dark"| ThemeVariant
    SetTheme -->|"Light"| ThemeVariant
```

Sources: [UABEAvalonia/ThemeHandler.cs:10-31]()

### Asset Workspace

The `AssetWorkspace` is a central component that manages loading, processing, and saving Unity asset bundles and their contents. It provides an interface for both the GUI and command-line components to interact with asset files.

```mermaid
flowchart TD
    subgraph "AssetWorkspace"
        LoadBundle["Load Asset Bundle"]
        LoadAssetsFile["Load Assets File"]
        GetAssetInfo["Get Asset Information"]
        ModifyAsset["Modify Asset Data"]
        SaveChanges["Save Changes"]
    end
    
    subgraph "AssetsTools.NET"
        BundleFileInstance["BundleFileInstance"]
        AssetsFileInstance["AssetsFileInstance"]
        AssetTypeValueField["AssetTypeValueField"]
    end
    
    LoadBundle --> BundleFileInstance
    BundleFileInstance --> LoadAssetsFile
    LoadAssetsFile --> AssetsFileInstance
    AssetsFileInstance --> GetAssetInfo
    GetAssetInfo --> AssetTypeValueField
    AssetTypeValueField --> ModifyAsset
    ModifyAsset --> SaveChanges
    SaveChanges --> AssetsFileInstance
```

Sources: [UABEAvalonia/UABEAvalonia.csproj:38-51]()

### Plugin System Integration

The Main Application includes a plugin system that allows for extensibility. Plugins are loaded at runtime and provide specialized functionality for different asset types.

```mermaid
flowchart TD
    subgraph "Main Application"
        PluginLoader["Plugin Loader"]
        PluginDirectory["plugins/ Directory"]
        InfoWindow["InfoWindow"]
    end
    
    subgraph "Plugin Interface"
        UABEAPlugin["UABEAPlugin Interface"]
        PluginOptions["Plugin Options"]
    end
    
    subgraph "Loaded Plugins"
        TexturePlugin["TexturePlugin.dll"]
        TextAssetPlugin["TextAssetPlugin.dll"]
        AudioClipPlugin["AudioClipPlugin.dll"]
        FontPlugin["FontPlugin.dll"]
    end
    
    PluginLoader -->|"Scans"| PluginDirectory
    PluginDirectory -->|"Contains"| TexturePlugin
    PluginDirectory -->|"Contains"| TextAssetPlugin
    PluginDirectory -->|"Contains"| AudioClipPlugin
    PluginDirectory -->|"Contains"| FontPlugin
    
    PluginLoader -->|"Loads"| TexturePlugin
    PluginLoader -->|"Loads"| TextAssetPlugin
    PluginLoader -->|"Loads"| AudioClipPlugin
    PluginLoader -->|"Loads"| FontPlugin
    
    TexturePlugin -->|"Implements"| UABEAPlugin
    TextAssetPlugin -->|"Implements"| UABEAPlugin
    AudioClipPlugin -->|"Implements"| UABEAPlugin
    FontPlugin -->|"Implements"| UABEAPlugin
    
    UABEAPlugin -->|"Provides"| PluginOptions
    PluginOptions -->|"Used by"| InfoWindow
```

Sources: [UABEAvalonia/UABEAvalonia.csproj:79-85](), [TexturePlugin/TexturePlugin.csproj:99-128](), [TextAssetPlugin/TextAssetPlugin.csproj:30-48]()

## Application Flow

### Startup Flow

The application startup process determines whether to launch the GUI or CLI interface based on command-line arguments.

```mermaid
sequenceDiagram
    participant User
    participant Program
    participant CommandLineHandler
    participant App
    participant MainWindow
    
    User->>Program: Start Application
    Program->>Program: Set up exception handler
    
    alt With Command Line Arguments
        Program->>CommandLineHandler: Process arguments
        CommandLineHandler->>User: Display results
    else Without Arguments
        Program->>App: Start Avalonia UI
        App->>MainWindow: Create and show
        MainWindow->>User: Display UI
    end
```

Sources: [UABEAvalonia/Program.cs:21-55]()

### Asset Bundle Processing

When working with asset bundles, the application follows a specific workflow for loading, inspecting, and modifying assets.

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant InfoWindow
    participant AssetWorkspace
    participant Plugins
    
    User->>MainWindow: Open Asset Bundle
    MainWindow->>AssetWorkspace: Load bundle
    AssetWorkspace-->>MainWindow: Bundle loaded
    
    User->>MainWindow: Select asset file
    MainWindow->>InfoWindow: Open asset file
    InfoWindow->>AssetWorkspace: Get asset information
    AssetWorkspace-->>InfoWindow: Asset data
    InfoWindow->>User: Display asset details
    
    alt Edit Asset
        User->>InfoWindow: Edit asset
        InfoWindow->>AssetWorkspace: Update asset data
        AssetWorkspace-->>InfoWindow: Confirm update
    else Use Plugin
        User->>InfoWindow: Select plugin action
        InfoWindow->>Plugins: Execute plugin option
        Plugins->>AssetWorkspace: Process asset
        AssetWorkspace-->>Plugins: Return results
        Plugins-->>InfoWindow: Return processed data
        InfoWindow->>User: Display results
    end
    
    User->>InfoWindow: Save changes
    InfoWindow->>AssetWorkspace: Save modified data
    AssetWorkspace-->>InfoWindow: Save confirmation
    InfoWindow->>User: Confirm save
```

Sources: [UABEAvalonia/UABEAvalonia.csproj:38-51]()

## Build and Deployment

The Main Application is built using the .NET 6.0 framework, targeting cross-platform compatibility. The project includes post-build steps to copy plugins and other required files to the output directory.

### Project Structure

| Component | Description |
|-----------|-------------|
| Main Application | UABEAvalonia (.NET 6.0 WinExe) |
| UI Framework | Avalonia 11.0.1 |
| Core Libraries | AssetsTools.NET and related libraries |
| Plugins | TexturePlugin, TextAssetPlugin, AudioClipPlugin, FontPlugin |
| Native Libraries | TexToolWrap, PVRTexLib, ISPC, Crnlib |

### Build Process

```mermaid
flowchart TD
    Build["Build UABEAvalonia Project"] --> CompileApp["Compile Main Application"]
    CompileApp --> CopyResources["Copy Resources and Assets"]
    CopyResources --> CreatePluginDir["Create plugins/ Directory"]
    
    subgraph "Plugin Build Process"
        BuildPlugins["Build Plugin Projects"]
        CopyPlugins["Copy Plugin DLLs to plugins/ Directory"]
    end
    
    BuildPlugins --> CopyPlugins
    CreatePluginDir --> CopyPlugins
    
    subgraph "Native Libraries"
        BuildNative["Build Native Libraries"]
        CopyNative["Copy Native Libraries to runtimes/platform/native/"]
    end
    
    BuildNative --> CopyNative
    CopyPlugins --> FinalOutput["Final Application Output"]
    CopyNative --> FinalOutput
```

Sources: [UABEAvalonia/UABEAvalonia.csproj:79-93](), [TexturePlugin/TexturePlugin.csproj:99-128](), [TextAssetPlugin/TextAssetPlugin.csproj:30-48]()

## Command Line Interface

In addition to the GUI, the Main Application provides a command-line interface for batch processing and automation. The CLI is handled by the `CommandLineHandler` class.

```mermaid
flowchart TD
    CommandLine["Command Line Arguments"] --> CommandLineHandler["CommandLineHandler.CLHMain()"]
    
    CommandLineHandler --> ParseArgs["Parse Arguments"]
    ParseArgs --> ValidateArgs["Validate Arguments"]
    
    ValidateArgs --> Operations{"Operation Type"}
    
    Operations -->|"Export"| ExportAsset["Export Asset"]
    Operations -->|"Import"| ImportAsset["Import Asset"]
    Operations -->|"List"| ListAssets["List Assets"]
    Operations -->|"Help"| PrintHelp["Print Help"]
    
    ExportAsset --> AssetWorkspace["AssetWorkspace"]
    ImportAsset --> AssetWorkspace
    ListAssets --> AssetWorkspace
```

Sources: [UABEAvalonia/Program.cs:47-54]()

## Text Highlighting and UI Enhancements

The application includes custom text highlighting for improved readability when displaying Unity's binary formats in text form. This is handled by the `UABEDumpRegistryOptions` class which extends TextMateSharp's functionality.

Sources: [UABEAvalonia/TextHighlighting/UABEDumpRegistryOptions.cs:1-97]()

---

