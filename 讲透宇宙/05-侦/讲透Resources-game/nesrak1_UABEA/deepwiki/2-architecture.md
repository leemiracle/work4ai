<!-- source: DeepWiki mcp.deepwiki.com · repo nesrak1/UABEA · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AudioClipPlugin/AudioClipPlugin.csproj](AudioClipPlugin/AudioClipPlugin.csproj)
- [FontPlugin/FontPlugin.csproj](FontPlugin/FontPlugin.csproj)
- [Libs/AssetsTools.NET.dll](Libs/AssetsTools.NET.dll)
- [Libs/AssetsTools.NET.xml](Libs/AssetsTools.NET.xml)
- [TextAssetPlugin/TextAssetPlugin.csproj](TextAssetPlugin/TextAssetPlugin.csproj)
- [TexturePlugin/TexturePlugin.csproj](TexturePlugin/TexturePlugin.csproj)
- [TexturePluginPreview/TexturePluginPreview.csproj](TexturePluginPreview/TexturePluginPreview.csproj)
- [UABEAvalonia.sln](UABEAvalonia.sln)
- [UABEAvalonia/UABEAvalonia.csproj](UABEAvalonia/UABEAvalonia.csproj)

</details>



This document describes the high-level architecture of Unity Asset Bundle Extractor Avalonia (UABEA), a cross-platform tool for examining and modifying Unity asset bundles. It covers the main components, their relationships, and data flow within the system. For detailed information about specific components, see the corresponding wiki pages referenced throughout this document.

## System Overview

UABEA is built with a modular, plugin-based architecture designed to support multiple platforms while providing extensibility for handling various types of Unity assets. The system consists of four major subsystems:

```mermaid
graph TD
    subgraph "Core Libraries"
        AssetsTools["AssetsTools.NET<br>(Core Asset Manipulation)"]
        AssetsToolsCpp2IL["AssetsTools.NET.Cpp2IL<br>(C++ to IL Processing)"]
        AssetsToolsTexture["AssetsTools.NET.Texture<br>(Texture Processing)"]
        AssetsToolsMonoCecil["AssetsTools.NET.MonoCecil<br>(Assembly Handling)"]
    end

    subgraph "Main Application"
        UABEAvalonia["UABEAvalonia<br>(Main Application)"]
        ThemeHandler["ThemeHandler<br>(UI Theming)"]
        CommandLineHandler["CommandLineHandler<br>(CLI Operations)"]
        AssetWorkspace["AssetWorkspace<br>(Asset Management)"]
    end

    subgraph "Plugin System"
        PluginSystem["Plugin System"]
        TexturePlugin["TexturePlugin"]
        TextAssetPlugin["TextAssetPlugin"]
        AudioClipPlugin["AudioClipPlugin"]
        FontPlugin["FontPlugin"]
    end

    subgraph "Native Libraries"
        TexToolWrap["TexToolWrap<br>(Native Texture Processing)"]
        PVRTexLib["PVRTexLib"]
        ISPC["ISPC Texture Compressor"]
        Crnlib["Crunch Library"]
    end

    AssetsTools --> AssetsToolsCpp2IL
    AssetsTools --> AssetsToolsTexture
    AssetsTools --> AssetsToolsMonoCecil
    
    UABEAvalonia --> AssetsTools
    UABEAvalonia --> ThemeHandler
    UABEAvalonia --> CommandLineHandler
    UABEAvalonia --> AssetWorkspace
    UABEAvalonia --> PluginSystem
    
    PluginSystem --> TexturePlugin
    PluginSystem --> TextAssetPlugin
    PluginSystem --> AudioClipPlugin
    PluginSystem --> FontPlugin
    
    TexturePlugin --> AssetsToolsTexture
    TexturePlugin --> TexToolWrap
    TexToolWrap --> PVRTexLib
    TexToolWrap --> ISPC
    TexToolWrap --> Crnlib
    
    TextAssetPlugin --> AssetsTools
    AudioClipPlugin --> AssetsTools
    FontPlugin --> AssetsTools
```

Sources: [UABEAvalonia.sln](/UABEAvalonia.sln), [UABEAvalonia/UABEAvalonia.csproj](/UABEAvalonia/UABEAvalonia.csproj)

## Core Libraries

At the foundation of UABEA is AssetsTools.NET, a library designed for parsing and manipulating Unity asset files and bundles. This core library provides critical functionality for reading, modifying, and writing Unity assets.

### AssetsTools.NET Components

AssetsTools.NET provides several key components:

| Component | Purpose |
|-----------|---------|
| AssetsManager | Central class for loading, managing, and accessing asset files and bundles |
| AssetsFileInstance | Wrapper around an AssetsFile with path and bundle information |
| BundleFileInstance | Handles Unity bundle files, managing compression and file entry access |
| AssetTypeValueField | Represents the structure and data of an asset |

These components work together to provide a high-level API for asset manipulation, hiding the complexities of Unity's asset format.

Sources: [Libs/AssetsTools.NET.dll](/Libs/AssetsTools.NET.dll), [Libs/AssetsTools.NET.xml](/Libs/AssetsTools.NET.xml)

## Main Application Architecture

The main application (UABEAvalonia) provides the user interface and coordinates the various components of the system. Built using the Avalonia UI framework, it offers a cross-platform experience consistent across Windows and Linux.

```mermaid
graph TD
    subgraph "UABEAvalonia Application"
        MainWindow["MainWindow<br>(Main UI)"]
        InfoWindow["InfoWindow<br>(Asset Inspection)"]
        DataWindow["DataWindow<br>(Raw Data View)"]
        
        AssetWorkspace["AssetWorkspace<br>(Asset Management)"]
        AssetsManagerWrapper["AssetsManager<br>(File Loading/Saving)"]
        
        PluginManager["PluginManager<br>(Plugin Loading)"]
        CommandLine["CommandLineHandler<br>(CLI Operations)"]
        ThemeManager["ThemeHandler<br>(UI Theming)"]
    end
    
    MainWindow --> AssetWorkspace
    MainWindow --> InfoWindow
    InfoWindow --> DataWindow
    
    AssetWorkspace --> AssetsManagerWrapper
    
    MainWindow --> PluginManager
    MainWindow --> CommandLine
    MainWindow --> ThemeManager
    
    InfoWindow --> PluginManager
```

Key components include:

- **MainWindow**: The entry point for the application where users can open asset bundles
- **InfoWindow**: Displays asset information and allows operations on assets
- **AssetWorkspace**: Manages loaded assets, bundles, and their relationships
- **PluginManager**: Discovers, loads, and manages plugins that extend functionality

Sources: [UABEAvalonia/UABEAvalonia.csproj](/UABEAvalonia/UABEAvalonia.csproj)

## Plugin System

UABEA's plugin system allows for extensibility by providing a framework for adding support for different asset types. Each plugin implements a common interface and registers specific options for handling particular assets.

```mermaid
graph LR
    subgraph "UABEAvalonia Host Application"
        PluginLoader["Plugin Loader"]
        PluginInterface["UABEAPlugin Interface"]
        AssetWorkspace["AssetWorkspace"]
        InfoWindow["InfoWindow"]
    end
    
    subgraph "Plugin Implementations"
        TexturePlugin["TexturePlugin"]
        TextAssetPlugin["TextAssetPlugin"]
        AudioClipPlugin["AudioClipPlugin"]
        FontPlugin["FontPlugin"]
    end
    
    subgraph "Plugin Options"
        ImportTextureOption["ImportTextureOption"]
        ExportTextureOption["ExportTextureOption"]
        ImportTextAssetOption["ImportTextAssetOption"]
        ExportTextAssetOption["ExportTextAssetOption"]
        ExportAudioClipOption["ExportAudioClipOption"]
        ImportFontOption["ImportFontOption"]
        ExportFontOption["ExportFontOption"]
    end
    
    PluginLoader -->|"loads"| TexturePlugin
    PluginLoader -->|"loads"| TextAssetPlugin
    PluginLoader -->|"loads"| AudioClipPlugin
    PluginLoader -->|"loads"| FontPlugin
    
    PluginInterface -.->|"implements"| TexturePlugin
    PluginInterface -.->|"implements"| TextAssetPlugin
    PluginInterface -.->|"implements"| AudioClipPlugin
    PluginInterface -.->|"implements"| FontPlugin
    
    TexturePlugin -->|"registers"| ImportTextureOption
    TexturePlugin -->|"registers"| ExportTextureOption
    TextAssetPlugin -->|"registers"| ImportTextAssetOption
    TextAssetPlugin -->|"registers"| ExportTextAssetOption
    AudioClipPlugin -->|"registers"| ExportAudioClipOption
    FontPlugin -->|"registers"| ImportFontOption
    FontPlugin -->|"registers"| ExportFontOption
    
    InfoWindow -->|"uses"| AssetWorkspace
    AssetWorkspace -.->|"provided to"| ImportTextureOption
    AssetWorkspace -.->|"provided to"| ExportTextureOption
    AssetWorkspace -.->|"provided to"| ImportTextAssetOption
    AssetWorkspace -.->|"provided to"| ExportTextAssetOption
    AssetWorkspace -.->|"provided to"| ExportAudioClipOption
    AssetWorkspace -.->|"provided to"| ImportFontOption
    AssetWorkspace -.->|"provided to"| ExportFontOption
```

The plugin system follows these principles:

1. Each plugin is loaded dynamically at runtime from the "plugins" directory
2. Plugins implement the `UABEAPlugin` interface to integrate with the main application
3. Plugins register import/export options that appear in the UI for applicable asset types
4. When an option is selected, the plugin is provided with the necessary context to perform its operation

Sources: [TexturePlugin/TexturePlugin.csproj](/TexturePlugin/TexturePlugin.csproj), [TextAssetPlugin/TextAssetPlugin.csproj](/TextAssetPlugin/TextAssetPlugin.csproj), [AudioClipPlugin/AudioClipPlugin.csproj](/AudioClipPlugin/AudioClipPlugin.csproj), [FontPlugin/FontPlugin.csproj](/FontPlugin/FontPlugin.csproj)

## Native Library Integration

For performance-critical operations, especially texture processing, UABEA integrates with native libraries. The TexturePlugin serves as an example of this integration:

```mermaid
flowchart TD
    subgraph "Texture Processing Pipeline"
        TexturePlugin["TexturePlugin<br>(.NET Code)"]
        TexToolWrap["TexToolWrap<br>(C++ Wrapper)"]
        
        subgraph "Native Libraries"
            PVRTexLib["PVRTexLib<br>(ASTC, ETC, etc.)"]
            ISPC["ISPC Texture Compressor<br>(DXT/BC)"]
            Crnlib["Crunch Library"]
            AssetRipper["AssetRipper.TextureDecoder"]
        end
    end
    
    TexturePlugin -->|"P/Invoke"| TexToolWrap
    TexToolWrap -->|"uses"| PVRTexLib
    TexToolWrap -->|"uses"| ISPC
    TexToolWrap -->|"uses"| Crnlib
    TexturePlugin -->|"direct usage"| AssetRipper
```

The texture processing system demonstrates how UABEA handles cross-platform concerns:

1. Platform-specific native libraries are built and packaged for both Windows (x86/x64) and Linux (x86/x64)
2. The build system detects the current platform and copies the appropriate native libraries
3. P/Invoke is used to call into the native code from managed code

Sources: [TexturePlugin/TexturePlugin.csproj:44-128](/TexturePlugin/TexturePlugin.csproj:44-128), [TexToolWrap/TexToolWrap.vcxproj](/TexToolWrap/TexToolWrap.vcxproj)

## Asset Bundle Management Flow

The following sequence diagram illustrates how UABEA handles the typical workflow for examining and modifying Unity asset bundles:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant AssetsManager
    participant InfoWindow
    participant Plugins
    
    User->>MainWindow: Open Asset Bundle
    MainWindow->>AssetsManager: LoadBundleFile()
    AssetsManager-->>MainWindow: BundleFileInstance
    
    User->>MainWindow: Select file in bundle
    MainWindow->>MainWindow: Display file info
    User->>MainWindow: Click "Info"
    
    MainWindow->>AssetsManager: LoadAssetsFileFromBundle()
    AssetsManager-->>MainWindow: AssetsFileInstance
    MainWindow->>InfoWindow: Open with AssetsFileInstance
    
    InfoWindow->>AssetsManager: GetAssetInfo() / GetAssetsOfType()
    AssetsManager-->>InfoWindow: Asset data
    InfoWindow->>InfoWindow: Display assets in DataGrid
    
    User->>InfoWindow: Select asset
    User->>InfoWindow: Click action (View/Export/Import/etc)
    
    alt Export/Import/Edit via Plugin
        InfoWindow->>Plugins: Execute plugin option
        Plugins->>AssetsManager: Get/Modify asset data
        Plugins-->>InfoWindow: Success/Failure
    else View Data
        InfoWindow->>InfoWindow: Open DataWindow
    end
    
    User->>InfoWindow: Save changes
    InfoWindow->>AssetsManager: Write modified data
    AssetsManager-->>InfoWindow: Success/Failure
```

This flow demonstrates the interaction between the UI, core libraries, and plugins during typical usage of the application. The AssetsManager provides the bridge between the UI and the actual asset data.

## Cross-Platform Support

UABEA is designed to work on multiple platforms through:

1. **Avalonia UI Framework**: Provides a cross-platform UI system that works on Windows and Linux
2. **Platform-Specific Native Libraries**: Native code is compiled for multiple platforms and architectures
3. **Build System Configuration**: The build system detects the platform and selects appropriate native libraries

```mermaid
graph TD
    subgraph "Build and Deployment System"
        BuildSystem["Build System"]
        
        subgraph "Platform Detection"
            MSBuildIsWindows["MSBuild::IsOsPlatform(Windows)"]
            MSBuildIsLinux["MSBuild::IsOsPlatform(Linux)"]
            LinuxUnameCheck["uname -m"]
        end
        
        subgraph "Configuration"
            WinX64Config["win-x64 Config"]
            WinX86Config["win-x86 Config"]
            LinuxX64Config["linux-x64 Config"]
            LinuxX86Config["linux-x86 Config"]
        end
        
        subgraph "Native Libraries"
            WinX64Libs["Windows x64 Libraries"]
            WinX86Libs["Windows x86 Libraries"]
            LinuxX64Libs["Linux x64 Libraries"]
            LinuxX86Libs["Linux x86 Libraries"]
        end
    end
    
    BuildSystem -->|"checks"| MSBuildIsWindows
    BuildSystem -->|"checks"| MSBuildIsLinux
    MSBuildIsLinux -->|"runs"| LinuxUnameCheck
    
    MSBuildIsWindows -->|"x64 platform"| WinX64Config
    MSBuildIsWindows -->|"x86 platform"| WinX86Config
    LinuxUnameCheck -->|"x86_64"| LinuxX64Config
    LinuxUnameCheck -->|"i386/i686"| LinuxX86Config
    
    WinX64Config -->|"copies"| WinX64Libs
    WinX86Config -->|"copies"| WinX86Libs
    LinuxX64Config -->|"copies"| LinuxX64Libs
    LinuxX86Config -->|"copies"| LinuxX86Libs
```

This platform-specific configuration ensures that the appropriate native libraries are included in the build output directory based on the target platform.

Sources: [TexturePlugin/TexturePlugin.csproj:47-80](/TexturePlugin/TexturePlugin.csproj:47-80)

## Build and Deployment System

UABEA's build system is designed to handle the complexities of a cross-platform application with multiple components, including plugins and native libraries:

```mermaid
graph TD
    subgraph "Source Code"
        UABEASolution["UABEAvalonia.sln"]
        UABEAProject["UABEAvalonia Project"]
        Plugins["Plugin Projects"]
        NativeCode["TexToolWrap (C++)"]
    end
    
    subgraph "Build Process"
        MSBuild["MSBuild"]
        BuildUABEA["Build UABEAvalonia"]
        BuildPlugins["Build Plugins"]
        BuildNative["Build Native Libraries"]
        CopyPlugins["Copy Plugins to Output"]
        CopyNative["Copy Native Libraries to Output"]
    end
    
    subgraph "Output Artifacts"
        WindowsBuild["Windows Build"]
        LinuxBuild["Linux Build"]
    end
    
    UABEASolution -->|"contains"| UABEAProject
    UABEASolution -->|"contains"| Plugins
    UABEASolution -->|"contains"| NativeCode
    
    UABEASolution -->|"built by"| MSBuild
    MSBuild -->|"executes"| BuildUABEA
    MSBuild -->|"executes"| BuildPlugins
    MSBuild -->|"executes"| BuildNative
    
    BuildUABEA -->|"triggers"| CopyPlugins
    BuildPlugins -->|"provides DLLs for"| CopyPlugins
    BuildNative -->|"provides libraries for"| CopyNative
    
    CopyPlugins -->|"contributes to"| WindowsBuild
    CopyPlugins -->|"contributes to"| LinuxBuild
    CopyNative -->|"contributes to"| WindowsBuild
    CopyNative -->|"contributes to"| LinuxBuild
```

Key aspects of the build system:

1. **MSBuild Targets**: Custom targets in project files handle copying plugins and native libraries
2. **Platform Detection**: Build scripts detect the platform and architecture to copy appropriate files
3. **Post-Build Actions**: After building, plugins are copied to the main application's plugins directory
4. **Native Library Handling**: Native libraries are copied to platform-specific directories following .NET runtime conventions

Sources: [UABEAvalonia/UABEAvalonia.csproj:79-93](/UABEAvalonia/UABEAvalonia.csproj:79-93), [TexturePlugin/TexturePlugin.csproj:99-128](/TexturePlugin/TexturePlugin.csproj:99-128)

## Summary

UABEA's architecture is built around a modular design with a clear separation of concerns:

1. **Core Libraries**: Provide the fundamental functionality for manipulating Unity assets
2. **Main Application**: Offers the user interface and coordinates the components
3. **Plugin System**: Enables extensibility for handling different asset types
4. **Native Libraries**: Deliver performance for computationally intensive operations

This architecture allows UABEA to be:
- Cross-platform, working on both Windows and Linux
- Extensible through plugins
- Efficient by leveraging native code where necessary
- Maintainable due to clear component boundaries

For more detailed information on specific components, see [Core Libraries](#3) and [Plugin System](#5).

---

