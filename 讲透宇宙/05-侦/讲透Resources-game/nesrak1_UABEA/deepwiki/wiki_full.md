# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReleaseFiles/icons_license.txt](ReleaseFiles/icons_license.txt)
- [ReleaseFiles/uabea.txt](ReleaseFiles/uabea.txt)
- [UABEAvalonia/Assets/logo.png](UABEAvalonia/Assets/logo.png)
- [readme.md](readme.md)

</details>



UABEA (Unity Asset Bundle Extractor Avalonia) is a cross-platform tool for reading, modifying, and writing Unity Asset Bundles and Serialized Files. It provides a comprehensive set of features for inspecting and manipulating assets within Unity's binary file formats. Unlike similar tools that focus primarily on extraction, UABEA is designed as a modding and research tool with advanced editing capabilities.

For information about the overall architecture and design principles, see [Architecture](#2). For details about the core libraries that power UABEA, see [Core Libraries](#3).

Sources: [readme.md:9-11](https://github.com/nesrak1/UABEA/blob/master/readme.md#9-11)

## Purpose and Scope

UABEA enables users to:

- Open and inspect Unity asset bundles and serialized files
- View and modify asset data within these files
- Extract and replace assets
- Work with specific asset types through specialized plugins (textures, text assets, audio clips, fonts)
- Handle modern Unity features like Addressables

The tool supports Unity versions 5.0 and up, making it suitable for working with assets from a wide range of Unity-based games and applications.

Sources: [readme.md:11-19](https://github.com/nesrak1/UABEA/blob/master/readme.md#11-19), [ReleaseFiles/uabea.txt:1-3]()

## System Architecture Overview

UABEA consists of several interconnected components, from core libraries to UI and plugins:

```mermaid
graph TD
    subgraph "User Interface"
        UABEAvalonia["UABEAvalonia<br>(Main Application)"]
        InfoWindow["InfoWindow<br>(Asset Inspector)"]
        DataWindow["DataWindow<br>(Data Viewer)"]
    end

    subgraph "Core Processing"
        AssetsTools["AssetsTools.NET<br>(Core Asset Manipulation)"]
        AssetWorkspace["AssetWorkspace<br>(Asset Management)"]
        CommandLine["CommandLineHandler<br>(CLI Operations)"]
    end

    subgraph "Plugin System"
        PluginLoader["Plugin Loader"]
        PluginInterface["UABEAPlugin Interface"]
        Plugins["Specialized Plugins<br>(Texture, Text, Audio, Font)"]
    end

    subgraph "Native Libraries"
        TextureProcessing["Texture Processing<br>(TexToolWrap)"]
        ThirdPartyLibs["Third-Party Libraries<br>(PVRTexLib, ISPC, Crunch)"]
    end

    UABEAvalonia --> InfoWindow
    InfoWindow --> DataWindow
    UABEAvalonia --> AssetWorkspace
    UABEAvalonia --> CommandLine
    UABEAvalonia --> PluginLoader
    
    AssetWorkspace --> AssetsTools
    PluginLoader --> PluginInterface
    PluginInterface --> Plugins
    Plugins --> AssetsTools
    Plugins --> TextureProcessing
    TextureProcessing --> ThirdPartyLibs
```

Sources: [readme.md:21-35](https://github.com/nesrak1/UABEA/blob/master/readme.md#21-35)

## Key Components

### Core Libraries

1. **AssetsTools.NET**: The foundation library that handles reading, parsing, and writing Unity asset bundles and serialized files.
2. **AssetsTools.NET.Cpp2IL**: Provides C++ to IL code processing for analyzing IL code in assets.
3. **AssetsTools.NET.Texture**: Specialized component for texture asset handling.
4. **AssetsTools.NET.MonoCecil**: Integrates with Mono.Cecil for assembly handling.

### Main Application

1. **UABEAvalonia**: The main application built with Avalonia UI framework for cross-platform compatibility.
2. **AssetWorkspace**: Manages loaded assets and provides a workspace for asset manipulation.
3. **InfoWindow**: The primary interface for displaying and editing asset information.
4. **ThemeHandler**: Manages UI theming.
5. **CommandLineHandler**: Enables command-line operations for batch processing.

### Plugin System

UABEA uses a plugin architecture to extend functionality for specific asset types:

1. **TexturePlugin**: Handles importing/exporting and converting texture assets.
2. **TextAssetPlugin**: For working with text-based assets.
3. **AudioClipPlugin**: Provides audio file extraction and conversion.
4. **FontPlugin**: Specialized for font assets.

Sources: [readme.md:25-34](https://github.com/nesrak1/UABEA/blob/master/readme.md#25-34)

## Workflow Overview

The typical workflow for using UABEA involves:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow as "MainWindow"
    participant BundleManager as "Bundle Manager"
    participant AssetViewer as "Asset Viewer"
    participant Plugins as "Plugin System"
    
    User->>MainWindow: Open asset bundle/file
    MainWindow->>BundleManager: Load bundle/file
    BundleManager->>MainWindow: Return loaded assets
    
    User->>MainWindow: Select asset for inspection
    MainWindow->>AssetViewer: Open asset in viewer
    
    alt Export Asset
        User->>AssetViewer: Request export
        AssetViewer->>Plugins: Process export request
        Plugins->>User: Save exported file
    else Modify Asset
        User->>AssetViewer: Edit asset properties
        AssetViewer->>BundleManager: Update asset data
    else Replace Asset
        User->>AssetViewer: Import replacement
        AssetViewer->>Plugins: Process import
        Plugins->>BundleManager: Replace asset data
    end
    
    User->>MainWindow: Save changes
    MainWindow->>BundleManager: Write modified bundle/file
    BundleManager->>User: Save completed file
```

Sources: [readme.md:13-15](https://github.com/nesrak1/UABEA/blob/master/readme.md#13-15)

## Technology Stack

UABEA is built using a combination of technologies:

| Component | Technology/Library | Purpose |
|-----------|-------------------|---------|
| User Interface | Avalonia | Cross-platform UI framework |
| | Dock.Avalonia | Dockable UI panels |
| | AvaloniaEdit | Text editing component |
| Asset Processing | AssetsTools.NET | Core asset manipulation |
| | Cpp2IL | C++ to IL code processing |
| | Mono.Cecil | .NET assembly inspection |
| Texture Handling | AssetRipper.TextureDecoder | Texture decoding |
| | ISPC Texture Compressor | Texture compression |
| | Unity crnlib | Crunch texture format support |
| | PVRTexLib | PowerVR texture format support |
| Image Processing | ImageSharp | Image manipulation |
| Audio Processing | Fsb5Sharp | FMOD audio format support |
| Icons | Font Awesome | UI icons |

Sources: [readme.md:21-35](https://github.com/nesrak1/UABEA/blob/master/readme.md#21-35), [ReleaseFiles/uabea.txt:4-17]()

## Special Considerations

### Addressables Support

Many modern Unity games use the Addressables system, which requires special handling. Addressables bundles typically have paths like `StreamingAssets/aa/XXX/something.bundle`. To modify these bundles, users need to clear CRC checks using the AddressablesTools utility.

Sources: [readme.md:17-19](https://github.com/nesrak1/UABEA/blob/master/readme.md#17-19)

### Extraction vs. Modding

While UABEA can be used for asset extraction, it's primarily designed as a modding and research tool. For users solely interested in extracting assets from Unity games, alternative tools like AssetRipper or AssetStudio might be more appropriate.

Sources: [readme.md:13-15](https://github.com/nesrak1/UABEA/blob/master/readme.md#13-15)

## Cross-Platform Support

UABEA is designed to run on multiple platforms:

```mermaid
graph TD
    subgraph "Target Platforms"
        Windows["Windows"]
        Linux["Linux/Ubuntu"]
    end
    
    subgraph "Build System"
        GithubActions["GitHub Actions CI/CD"]
        BuildProcess["Build Process"]
    end
    
    subgraph "Output Artifacts"
        WindowsBuild["uabea-windows.zip"]
        LinuxBuild["uabea-ubuntu.zip"]
    end
    
    GithubActions --> BuildProcess
    BuildProcess --> WindowsBuild
    BuildProcess --> LinuxBuild
    WindowsBuild --> Windows
    LinuxBuild --> Linux
```

Sources: [readme.md:3-5](https://github.com/nesrak1/UABEA/blob/master/readme.md#3-5)

## Asset Types and Processing

UABEA can handle various Unity asset types through its plugin system. Each asset type has specialized processing:

| Asset Type | Plugin | Capabilities |
|------------|--------|--------------|
| Textures | TexturePlugin | Import/export in various formats, texture conversion, preview |
| Text Assets | TextAssetPlugin | View/edit text content, import/export as text files |
| Audio Clips | AudioClipPlugin | Export to common audio formats, audio preview |
| Fonts | FontPlugin | Font preview, import/export |
| Other Assets | Core functionality | View raw data, modify properties |

Sources: [readme.md:21-35](https://github.com/nesrak1/UABEA/blob/master/readme.md#21-35)

---

# Page: Architecture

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

# Page: Core Libraries

# Core Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libs/AssetsTools.NET.Cpp2IL.dll](Libs/AssetsTools.NET.Cpp2IL.dll)
- [Libs/AssetsTools.NET.MonoCecil.dll](Libs/AssetsTools.NET.MonoCecil.dll)
- [Libs/AssetsTools.NET.Texture.deps.json](Libs/AssetsTools.NET.Texture.deps.json)
- [Libs/AssetsTools.NET.Texture.dll](Libs/AssetsTools.NET.Texture.dll)
- [Libs/AssetsTools.NET.dll](Libs/AssetsTools.NET.dll)
- [Libs/AssetsTools.NET.xml](Libs/AssetsTools.NET.xml)
- [UABEAvalonia/Assets/Icons/asset-text-asset.png](UABEAvalonia/Assets/Icons/asset-text-asset.png)
- [UABEAvalonia/Assets/Icons/asset-text-asset.svg](UABEAvalonia/Assets/Icons/asset-text-asset.svg)

</details>



The Core Libraries in UABEA form the foundation of the application's ability to read, modify, and write Unity asset bundles and their contents. This page provides an overview of the key libraries that power UABEA's functionality, their purposes, and how they interact. For information about the main application UI and functionality, see [Main Application](#4).

## Library Overview

UABEA's core functionality is built upon four primary libraries that handle different aspects of Unity asset processing:

```mermaid
graph TB
    subgraph "Core Libraries"
        direction TB
        AssetsTools["AssetsTools.NET<br>(Core Asset Manipulation)"]
        Cpp2IL["AssetsTools.NET.Cpp2IL<br>(C++ to IL Processing)"]
        Texture["AssetsTools.NET.Texture<br>(Texture Processing)"]
        MonoCecil["AssetsTools.NET.MonoCecil<br>(Assembly Handling)"]
        
        AssetsTools --> Cpp2IL
        AssetsTools --> Texture
        AssetsTools --> MonoCecil
    end
    
    User(("User")) --> UABEA["UABEA Application"]
    UABEA --> AssetsTools
    
    subgraph "External Dependencies"
        AssetRipper["AssetRipper.TextureDecoder"]
        LibCpp2IL["LibCpp2IL"]
        Mono.Cecil["Mono.Cecil"]
    end
    
    Texture --> AssetRipper
    Cpp2IL --> LibCpp2IL
    MonoCecil --> Mono.Cecil
```

Sources: Libs/AssetsTools.NET.Texture.deps.json

## AssetsTools.NET

AssetsTools.NET is the primary library responsible for loading, parsing, and manipulating Unity asset files and bundles. It provides the foundation for all asset operations in UABEA.

### Key Components

```mermaid
classDiagram
    class AssetsManager {
        +LoadAssetsFile()
        +LoadBundleFile()
        +UnloadAssetsFile()
        +UnloadBundleFile()
        +LoadAssetsFileFromBundle()
        +GetTypeInstance()
    }
    
    class AssetsFileInstance {
        +path: string
        +name: string
        +file: AssetsFile
        +parentBundle: BundleFileInstance
    }
    
    class BundleFileInstance {
        +path: string
        +name: string
        +file: AssetBundleFile
        +loadedAssetsFiles: List
    }
    
    class AssetBundleFile {
        +Header: AssetBundleHeader
        +BlockAndDirInfo: AssetBundleBlockAndDirInfo
        +GetFileData()
    }
    
    class AssetTypeValueField {
        +fieldName: string
        +value: AssetTypeValue
        +children: List
        +Get()
        +Set()
    }
    
    AssetsManager --> AssetsFileInstance: manages
    AssetsManager --> BundleFileInstance: manages
    BundleFileInstance --> AssetBundleFile: contains
    AssetsFileInstance --> "0..*" AssetTypeValueField: accesses
```

Sources: Libs/AssetsTools.NET.xml, Libs/AssetsTools.NET.dll

### Main Features

1. **Asset Bundle Loading and Manipulation**
   - Loading and unpacking bundle files
   - Accessing individual assets within bundles
   - Handling compressed bundles

2. **Asset File Operations**
   - Reading and parsing Unity asset files
   - Processing dependencies between asset files
   - Managing asset references

3. **Type Information System**
   - Reading Unity asset type information
   - Building type hierarchies
   - Supporting serialization and deserialization of complex types

4. **Asset Modification**
   - Creating asset replacers for modifying assets
   - Managing changes to assets
   - Writing modified assets back to files

Sources: Libs/AssetsTools.NET.xml

### Common Usage Pattern

```mermaid
sequenceDiagram
    participant App as "UABEA Application"
    participant AM as "AssetsManager"
    participant BFI as "BundleFileInstance"
    participant AFI as "AssetsFileInstance"
    participant ATI as "AssetTypeInstance"
    
    App->>AM: new AssetsManager()
    App->>AM: LoadBundleFile(path)
    AM-->>App: BundleFileInstance
    App->>AM: LoadAssetsFileFromBundle(bundleInst)
    AM->>BFI: GetFileData()
    BFI-->>AM: fileData
    AM->>AM: Create AssetsFileInstance
    AM-->>App: AssetsFileInstance
    
    App->>AFI: GetAssetInfo(pathId)
    AFI-->>App: AssetFileInfoEx
    App->>AM: GetTypeInstance(fileInst, info)
    AM-->>App: AssetTypeInstance
    
    App->>ATI: GetBaseField()
    ATI-->>App: AssetTypeValueField
    
    Note over App, ATI: Modify asset data...
    
    App->>AM: Write changes back
```

Sources: Libs/AssetsTools.NET.xml

## AssetsTools.NET.Cpp2IL

AssetsTools.NET.Cpp2IL provides support for processing IL2CPP-compiled Unity games, helping UABEA understand and manipulate MonoBehaviour scripts in games that use IL2CPP.

### Key Components

```mermaid
graph TD
    UABEA["UABEA Application"]
    Cpp2IL["Cpp2IlTempGenerator"]
    LibCpp2IL["LibCpp2IL"]
    Il2CppMetadata["Il2CppMetadata"]
    MonoBehaviourGen["IMonoBehaviourTemplateGenerator"]
    
    UABEA --> Cpp2IL
    Cpp2IL -.implements.-> MonoBehaviourGen
    Cpp2IL --> LibCpp2IL: "uses"
    LibCpp2IL --> Il2CppMetadata: "processes"
    
    subgraph "Key Functions"
        InitCpp2IL["InitializeCpp2IL()"]
        ResetCpp2IL["ResetCpp2IL()"]
        GetTemplateField["GetTemplateField()"]
    end
    
    Cpp2IL --> InitCpp2IL
    Cpp2IL --> ResetCpp2IL
    Cpp2IL --> GetTemplateField
```

Sources: Libs/AssetsTools.NET.Cpp2IL.dll

### Main Features

1. **IL2CPP Integration**
   - Initialization of LibCpp2IL for metadata processing
   - Setting and managing Unity version information
   - Finding and parsing IL2CPP metadata files

2. **MonoBehaviour Template Generation**
   - Generating field templates for MonoBehaviour scripts
   - Recreating class structure from IL2CPP metadata
   - Supporting script modification in IL2CPP games

3. **Type Reflection Support**
   - Mapping IL2CPP types to .NET types
   - Handling generic types and containers
   - Supporting custom attributes

Sources: Libs/AssetsTools.NET.Cpp2IL.dll

## AssetsTools.NET.Texture

AssetsTools.NET.Texture handles the processing of Unity texture assets, supporting various texture formats, compression methods, and conversion operations.

### Key Components

```mermaid
graph TD
    subgraph "Texture Processing Pipeline"
        TextureFile["Texture Asset"]
        TextureData["Texture Data"]
        DecodedData["Decoded Pixel Data"]
        EncodedData["Encoded Texture Data"]
        OutputImage["Output Image"]
        
        TextureFile --> TextureData: "Extract"
        TextureData --> DecodedData: "Decode"
        DecodedData --> EncodedData: "Encode"
        DecodedData --> OutputImage: "Export"
        EncodedData --> TextureFile: "Import"
    end
    
    subgraph "Format Handlers"
        ASTC["ASTC Handler"]
        DXT["DXT/BC Handler"]
        ETC["ETC Handler"]
        PVRTC["PVRTC Handler"]
        Uncompressed["Raw Format Handler"]
    end
    
    DecodedData --> ASTC
    DecodedData --> DXT
    DecodedData --> ETC
    DecodedData --> PVRTC
    DecodedData --> Uncompressed
    
    subgraph "External Decoders"
        AssetRipper["AssetRipper.TextureDecoder"]
    end
    
    ASTC --> AssetRipper
    DXT --> AssetRipper
    ETC --> AssetRipper
```

Sources: Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.Texture.deps.json

### Main Features

1. **Texture Format Support**
   - Reading and writing various Unity texture formats
   - Handling platform-specific texture encodings
   - Supporting different compression methods

2. **Conversion Operations**
   - Converting between texture formats
   - Unpacking compressed textures
   - Creating textures from raw pixel data

3. **Integration with External Libraries**
   - Using AssetRipper.TextureDecoder for advanced format support
   - Handling specialized texture compression formats

Sources: Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.Texture.deps.json

## AssetsTools.NET.MonoCecil

AssetsTools.NET.MonoCecil provides integration with Mono.Cecil to analyze and process .NET assemblies, which is essential for understanding script types and structures in Unity assets.

### Key Components

```mermaid
graph TD
    MonoCecilLib["AssetsTools.NET.MonoCecil"]
    Cecil["Mono.Cecil"]
    AssemblyDef["AssemblyDefinition"]
    TypeDef["TypeDefinition"]
    FieldDef["FieldDefinition"]
    AttributeData["CustomAttributeData"]
    
    MonoCecilLib --> Cecil: "uses"
    Cecil --> AssemblyDef: "reads"
    AssemblyDef --> TypeDef: "contains"
    TypeDef --> FieldDef: "contains"
    TypeDef --> AttributeData: "has"
    FieldDef --> AttributeData: "has"
    
    subgraph "Key Functions"
        LoadAssembly["Load Assembly"]
        FindType["Find Type"]
        GetFields["Get Fields"]
        GetAttributes["Get Attributes"]
    end
    
    MonoCecilLib --> LoadAssembly
    MonoCecilLib --> FindType
    MonoCecilLib --> GetFields
    MonoCecilLib --> GetAttributes
```

Sources: Libs/AssetsTools.NET.MonoCecil.dll

### Main Features

1. **Assembly Analysis**
   - Loading and parsing .NET assemblies
   - Extracting type information
   - Processing assembly references

2. **Type System Integration**
   - Mapping assembly types to Unity serialized types
   - Handling type hierarchies and inheritance
   - Supporting generic types and collections

3. **Custom Attribute Processing**
   - Reading custom attributes on types and fields
   - Supporting Unity-specific attributes like SerializeField
   - Understanding serialization requirements

Sources: Libs/AssetsTools.NET.MonoCecil.dll

## Library Integration Flow

This diagram shows how the core libraries work together to process Unity assets:

```mermaid
flowchart TD
    subgraph "Asset Processing Flow"
        direction TB
        Start["Start Asset Operation"] --> LoadBundle["Load Bundle\n(AssetsTools.NET)"]
        LoadBundle --> LoadAsset["Load Asset File\n(AssetsTools.NET)"]
        LoadAsset --> Identify["Identify Asset Type\n(AssetsTools.NET)"]
        
        Identify -->|"MonoBehaviour"| MonoProcess["Process MonoBehaviour\n(AssetsTools.NET.Cpp2IL)"]
        Identify -->|"Texture2D"| TexProcess["Process Texture\n(AssetsTools.NET.Texture)"]
        Identify -->|".NET Assembly"| AsmProcess["Process Assembly\n(AssetsTools.NET.MonoCecil)"]
        Identify -->|"Other Asset"| OtherProcess["Process Generic Asset\n(AssetsTools.NET)"]
        
        MonoProcess --> TypeGen["Generate Type Structure"]
        TypeGen --> ScriptData["Extract Script Data"]
        
        TexProcess --> TextureDecode["Decode Texture Data"]
        TextureDecode --> TextureConvert["Convert Format"]
        
        AsmProcess --> AsmReflect["Reflect Assembly"]
        AsmReflect --> TypeInfo["Extract Type Information"]
        
        ScriptData --> ModifyAsset["Modify Asset"]
        TextureConvert --> ModifyAsset
        TypeInfo --> ModifyAsset
        OtherProcess --> ModifyAsset
        
        ModifyAsset --> SaveChanges["Save Changes\n(AssetsTools.NET)"]
        SaveChanges --> End["End Asset Operation"]
    end
```

Sources: Libs/AssetsTools.NET.dll, Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.MonoCecil.dll

## Integration with UABEA

The Core Libraries provide the engine that powers UABEA's functionality. Here's how they integrate with the main application:

```mermaid
graph TD
    subgraph "UABEA Application"
        UI["User Interface\n(Avalonia)"]
        CommandLine["Command Line Interface"]
        AssetWorkspace["Asset Workspace"]
        InfoWindow["Info Window"]
        PluginSystem["Plugin System"]
    end
    
    subgraph "Core Libraries"
        AssetsTools["AssetsTools.NET"]
        Cpp2IL["AssetsTools.NET.Cpp2IL"]
        Texture["AssetsTools.NET.Texture"]
        MonoCecil["AssetsTools.NET.MonoCecil"]
    end
    
    UI --> AssetWorkspace
    CommandLine --> AssetWorkspace
    InfoWindow --> AssetWorkspace
    PluginSystem --> AssetWorkspace
    
    AssetWorkspace --> AssetsTools: "uses for asset operations"
    AssetsTools --> Cpp2IL: "for MonoBehaviour scripts"
    AssetsTools --> Texture: "for texture assets"
    AssetsTools --> MonoCecil: "for assembly analysis"
    
    PluginSystem -->|"TexturePlugin"| Texture: "uses for texture processing"
    PluginSystem -->|"Various Plugins"| AssetsTools: "use for asset operations"
```

Sources: Libs/AssetsTools.NET.dll, Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.MonoCecil.dll

## Common Operations with Core Libraries

The following table summarizes common operations performed with the Core Libraries:

| Operation | Primary Library | Key Classes/Methods | Description |
|-----------|----------------|---------------------|-------------|
| Load Bundle | AssetsTools.NET | `AssetsManager.LoadBundleFile()` | Loads a Unity asset bundle file from disk |
| Load Assets File | AssetsTools.NET | `AssetsManager.LoadAssetsFile()` | Loads a Unity asset file directly or from a bundle |
| Get Asset Data | AssetsTools.NET | `AssetsManager.GetTypeInstance()` | Creates a type instance for accessing asset data |
| Modify Asset | AssetsTools.NET | `AssetTypeValueField` methods | Modify asset field values and structure |
| Process MonoBehaviour | AssetsTools.NET.Cpp2IL | `Cpp2IlTempGenerator` | Generates templates for IL2CPP MonoBehaviours |
| Decode Texture | AssetsTools.NET.Texture | Texture format handlers | Decodes various texture formats to raw pixels |
| Encode Texture | AssetsTools.NET.Texture | Texture format handlers | Encodes raw pixels to various texture formats |
| Analyze Assembly | AssetsTools.NET.MonoCecil | Assembly/Type helpers | Extracts information from .NET assemblies |
| Save Changes | AssetsTools.NET | `AssetsFileWriter` | Writes modified assets back to files |
| Unload Files | AssetsTools.NET | `AssetsManager.Unload*()` methods | Cleans up resources when done with files |

Sources: Libs/AssetsTools.NET.xml, Libs/AssetsTools.NET.dll, Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.MonoCecil.dll

## Summary

The Core Libraries of UABEA form a comprehensive system for working with Unity asset files and bundles. AssetsTools.NET provides the foundation for all asset operations, while the specialized libraries for IL2CPP (Cpp2IL), textures, and assemblies (MonoCecil) extend its capabilities to handle specific asset types and scenarios. Together, these libraries enable UABEA to offer a powerful and flexible tool for Unity asset extraction, analysis, and modification.

Sources: Libs/AssetsTools.NET.dll, Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.Texture.dll, Libs/AssetsTools.NET.MonoCecil.dll

---

# Page: AssetsTools.NET

# AssetsTools.NET

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libs/AssetsTools.NET.dll](Libs/AssetsTools.NET.dll)
- [Libs/AssetsTools.NET.xml](Libs/AssetsTools.NET.xml)

</details>



AssetsTools.NET is the core library that powers UABEA, providing comprehensive functionality for reading, analyzing, and modifying Unity asset files and bundles. This library serves as the foundation for all asset manipulation operations in the application.

## Overview

AssetsTools.NET is a specialized .NET library designed to work with Unity's proprietary asset and bundle formats. It provides a complete API for parsing, extracting, and modifying Unity assets across different Unity versions without requiring Unity engine installation.

```mermaid
graph TD
    subgraph "AssetsTools.NET Core Components"
        AM["AssetsManager<br>High-level manager"]
        AF["AssetsFile<br>Asset file representation"]
        AFI["AssetsFileInstance<br>Asset file wrapper"]
        ABF["AssetBundleFile<br>Bundle representation"]
        BFI["BundleFileInstance<br>Bundle wrapper"]
        TTT["TypeTreeType<br>Unity type representation"]
        ATTF["AssetTypeTemplateField<br>Type template"]
        ATVF["AssetTypeValueField<br>Asset data container"]
    end

    AM -->|"manages"| AFI
    AM -->|"manages"| BFI
    AFI -->|"contains"| AF
    BFI -->|"contains"| ABF
    AF -->|"uses"| TTT
    TTT -->|"creates"| ATTF
    ATTF -->|"creates"| ATVF
```

Sources: [Libs/AssetsTools.NET.xml:30-143]()

## Key Components

### AssetsManager

The `AssetsManager` class provides high-level functionality for loading, managing, and unloading asset files and bundles. It serves as the main entry point for working with Unity assets.

Key operations:
- Loading asset files and bundles from files or streams
- Managing dependencies between assets
- Accessing type information
- Unloading resources when no longer needed

```mermaid
sequenceDiagram
    participant Client
    participant AM as "AssetsManager"
    participant AFI as "AssetsFileInstance"
    participant BFI as "BundleFileInstance"
    
    Client->>AM: LoadAssetsFile(path)
    AM->>AFI: new AssetsFileInstance()
    AFI-->>AM: fileInstance
    AM-->>Client: fileInstance
    
    Client->>AM: LoadBundleFile(path)
    AM->>BFI: new BundleFileInstance()
    BFI-->>AM: bundleInstance
    AM-->>Client: bundleInstance
    
    Client->>AM: LoadAssetsFileFromBundle(bundleInstance)
    AM->>BFI: Extract asset
    BFI->>AFI: new AssetsFileInstance()
    AFI-->>AM: fileInstance
    AM-->>Client: fileInstance
    
    Client->>AM: UnloadAssetsFile(fileInstance)
    AM->>AFI: Close()
    
    Client->>AM: UnloadBundleFile(bundleInstance)
    AM->>BFI: Close()
```

Sources: [Libs/AssetsTools.NET.xml:61-163]()

### Asset Files and Bundles

AssetsTools.NET provides classes for working with both individual asset files and asset bundles:

#### Asset File Structure

- `AssetsFile`: Raw representation of a Unity asset file
- `AssetsFileInstance`: Wrapper with additional metadata like path and parent bundle
- `AssetsFileHeader`: Contains file metadata (version, size, endianness)
- `AssetsFileMetadata`: Contains information about types, dependencies, and assets

#### Asset Bundle Structure

- `AssetBundleFile`: Raw representation of a Unity asset bundle
- `BundleFileInstance`: Wrapper with additional metadata
- `AssetBundleHeader`: Contains bundle metadata (signature, version, engine version)
- `AssetBundleBlockAndDirInfo`: Contains information about bundle blocks and directory entries

Table of key file classes:

| Class | Purpose | Key Properties |
|-------|---------|----------------|
| AssetsFile | Core asset file representation | Header, Metadata, Reader |
| AssetsFileInstance | Wrapper with metadata | path, name, file, parentBundle |
| AssetBundleFile | Core bundle representation | Header, BlockAndDirInfo, DataReader |
| BundleFileInstance | Wrapper for bundles | path, file, reader |

Sources: [Libs/AssetsTools.NET.xml:30-190](), [Libs/AssetsTools.NET.xml:204-325]()

## Asset Data Model

AssetsTools.NET provides a rich model for working with Unity asset data:

```mermaid
graph TD
    subgraph "Asset Data Structure"
        AFI["AssetsFileInstance"]
        AF["AssetsFile"]
        AFM["AssetsFileMetadata"]
        AFInfo["AssetFileInfo<br>Asset entry"]
        TTT["TypeTreeType<br>Type definition"]
        TTN["TypeTreeNode<br>Field definition"]
        
        ATTF["AssetTypeTemplateField<br>Type template"]
        ATVF["AssetTypeValueField<br>Asset data"]
        ATV["AssetTypeValue<br>Field value"]
        
        RTM["RefTypeManager<br>Reference handler"]
    end
    
    AFI -->|"contains"| AF
    AF -->|"contains"| AFM
    AFM -->|"contains list of"| AFInfo
    AFM -->|"contains list of"| TTT
    TTT -->|"contains list of"| TTN
    
    AFInfo -->|"describes"| ATVF
    TTT -->|"generates"| ATTF
    ATTF -->|"creates"| ATVF
    ATVF -->|"contains"| ATV
    ATVF -->|"may contain"| ATVF
    
    RTM -->|"manages references in"| ATVF
```

Sources: [Libs/AssetsTools.NET.xml:426-449](), [Libs/AssetsTools.NET.xml:917-1056](), [Libs/AssetsTools.NET.xml:1072-1112]()

### Asset Information and Types

- `AssetFileInfo`: Contains information about individual assets (path ID, size, type ID)
- `TypeTreeType`: Represents a specific type in Unity's type system
- `TypeTreeNode`: Represents a field within a type
- `AssetTypeTemplateField`: Template structure for a specific type, created from TypeTreeType
- `AssetTypeValueField`: Contains the actual asset data according to its template

Sources: [Libs/AssetsTools.NET.xml:328-413](), [Libs/AssetsTools.NET.xml:917-1026]()

## Working with Assets

### Loading Assets

```csharp
// Loading an assets file
AssetsManager manager = new AssetsManager();
AssetsFileInstance assetFile = manager.LoadAssetsFile("path/to/file.assets", true);

// Loading a bundle
BundleFileInstance bundleFile = manager.LoadBundleFile("path/to/bundle", true);

// Loading an assets file from a bundle
AssetsFileInstance assetFromBundle = manager.LoadAssetsFileFromBundle(bundleFile, 0, true);
```

### Asset Access and Manipulation

```csharp
// Get asset info by path ID
AssetFileInfo info = assetFile.file.GetAssetInfo(pathId);

// Get all assets of a specific type
List<AssetFileInfo> gameObjects = assetFile.file.GetAssetsOfType(AssetClassID.GameObject);

// Reading asset data
AssetTypeValueField baseField = manager.GetTypeInstance(assetFile, info).GetBaseField();

// Accessing fields
string name = baseField["m_Name"].GetValue().AsString();
```

## Type System

AssetsTools.NET implements a comprehensive representation of Unity's type system:

### Class Database

- `ClassDatabaseFile`: Contains type definitions for different Unity versions
- `ClassPackageFile`: Package of class databases for multiple Unity versions
- `ClassDatabaseType`: Representation of a single type in the database

```mermaid
graph TD
    subgraph "Type System"
        TPK["ClassPackageFile<br>Multiple version support"]
        CDB["ClassDatabaseFile<br>Type definitions"]
        CDT["ClassDatabaseType<br>Type description"]
        CDTN["ClassDatabaseTypeNode<br>Field description"]
        
        TTT["TypeTreeType<br>Runtime type"]
        TTN["TypeTreeNode<br>Runtime field"]
        
        ATTF["AssetTypeTemplateField<br>Template"]
        ATVF["AssetTypeValueField<br>Data"]
    end
    
    TPK -->|"contains"| CDB
    CDB -->|"contains list of"| CDT
    CDT -->|"contains"| CDTN
    
    CDB -->|"generates"| TTT
    CDT -->|"generates"| TTT
    CDTN -->|"generates"| TTN
    TTT -->|"contains list of"| TTN
    
    TTT -->|"creates"| ATTF
    CDT -->|"creates"| ATTF
    ATTF -->|"instantiates"| ATVF
```

Sources: [Libs/AssetsTools.NET.xml:1138-1387]()

### Serialization

AssetsTools.NET provides functionality for reading and writing asset data:

- Reading: `AssetTypeTemplateField.MakeValue()` deserializes binary data into a structured `AssetTypeValueField`
- Writing: `AssetTypeValueField.Write()` serializes the structured data back to binary format
- Asset replacement: `AssetsReplacer` classes provide mechanisms for replacing assets in a file

## Integration with UABEA

AssetsTools.NET serves as the foundation for the UABEA application, providing the core functionality that the UI and plugins build upon:

1. UABEAvalonia uses AssetsTools.NET to load and parse asset files and bundles
2. Plugins use AssetsTools.NET to read specific asset types and modify their data
3. The texture processing pipeline uses AssetsTools.NET to access and modify texture assets

Sources: [Libs/AssetsTools.NET.xml:1-1648]()

## Summary

AssetsTools.NET is a comprehensive library for working with Unity asset files and bundles. It provides:

1. Classes for reading and writing Unity asset files and bundles
2. A rich representation of Unity's type system
3. Capabilities for inspecting and modifying asset data
4. Support for different Unity versions through class databases

This library serves as the core foundation upon which the UABEA application and its plugin system are built, enabling deep inspection and modification of Unity game assets without requiring the Unity editor.

---

# Page: Cpp2IL and MonoCecil Integration

# Cpp2IL and MonoCecil Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libs/AssetsTools.NET.Cpp2IL.deps.json](Libs/AssetsTools.NET.Cpp2IL.deps.json)
- [Libs/AssetsTools.NET.Cpp2IL.dll](Libs/AssetsTools.NET.Cpp2IL.dll)
- [Libs/AssetsTools.NET.MonoCecil.deps.json](Libs/AssetsTools.NET.MonoCecil.deps.json)
- [Libs/AssetsTools.NET.MonoCecil.dll](Libs/AssetsTools.NET.MonoCecil.dll)
- [Libs/AssetsTools.NET.Texture.deps.json](Libs/AssetsTools.NET.Texture.deps.json)
- [Libs/AssetsTools.NET.Texture.dll](Libs/AssetsTools.NET.Texture.dll)
- [Libs/AssetsTools.NET.deps.json](Libs/AssetsTools.NET.deps.json)
- [UABEAvalonia/Assets/Icons/asset-text-asset.png](UABEAvalonia/Assets/Icons/asset-text-asset.png)
- [UABEAvalonia/Assets/Icons/asset-text-asset.svg](UABEAvalonia/Assets/Icons/asset-text-asset.svg)
- [UABEAvalonia/Grammars/utxt/syntaxes/utxt.tmLanguage.json](UABEAvalonia/Grammars/utxt/syntaxes/utxt.tmLanguage.json)

</details>



This page documents how UABEA integrates with Cpp2IL and MonoCecil libraries to process Unity assemblies, handle IL code, and analyze scripts in asset files. These two libraries are critical for enabling UABEA to work with both Mono and IL2CPP-based Unity games, providing the ability to generate class templates for proper asset inspection and modification. For details about the overall architecture, see [Architecture](#2).

## Overview

AssetsTools.NET uses two specialized libraries to handle different aspects of Unity's scripting backends:

1. **AssetsTools.NET.Cpp2IL** - Provides support for IL2CPP-based games by facilitating the conversion of compiled C++ code back to a representation of the original IL (Intermediate Language) code.

2. **AssetsTools.NET.MonoCecil** - Enables reading and processing of .NET assemblies from Mono-based games, providing access to type and field definitions for asset analysis.

```mermaid
flowchart TD
    subgraph "Core Libraries"
        AssetsTools["AssetsTools.NET<br>(Core Asset Manipulation)"]
        Cpp2IL["AssetsTools.NET.Cpp2IL<br>(IL2CPP Support)"]
        MonoCecil["AssetsTools.NET.MonoCecil<br>(Mono Assembly Handling)"]
        TextureLib["AssetsTools.NET.Texture<br>(Texture Processing)"]
    end

    subgraph "External Dependencies"
        LibCpp2IL["Samboy063.LibCpp2IL<br>(IL2CPP Reverse Engineering)"]
        Cecil["Mono.Cecil<br>(Assembly Reading/Writing)"]
    end

    AssetsTools --> Cpp2IL
    AssetsTools --> MonoCecil
    Cpp2IL --> LibCpp2IL
    MonoCecil --> Cecil

    subgraph "Application"
        InfoWindow["InfoWindow<br>(Asset Information Display)"]
        AssetWorkspace["AssetWorkspace<br>(Asset Management)"]
    end

    InfoWindow --> Cpp2IL
    InfoWindow --> MonoCecil
    AssetWorkspace --> Cpp2IL
    AssetWorkspace --> MonoCecil
```

Sources: Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.MonoCecil.dll, Libs/AssetsTools.NET.Cpp2IL.deps.json, Libs/AssetsTools.NET.MonoCecil.deps.json

## Cpp2IL Integration

The Cpp2IL integration in UABEA provides support for games built with IL2CPP (IL to C++ compiler), which Unity uses to convert .NET assemblies to native C++ code for platforms where Mono runtime is not available or practical.

### Purpose and Functionality

Cpp2IL enables UABEA to:

1. Process IL2CPP metadata from Unity games
2. Reconstruct type definitions and field layouts from compiled C++ code
3. Generate template fields for MonoBehaviour and other Unity objects
4. Create asset templates for IL2CPP-based games

### Key Components

```mermaid
flowchart TD
    subgraph "AssetsTools.NET.Cpp2IL"
        Cpp2ILTempGenerator["Cpp2ILTempGenerator<br>(Template Generation)"]
        InitCpp2IL["InitializeCpp2IL()<br>(Setup & Initialization)"]
        ResetCpp2IL["ResetCpp2IL()<br>(Cleanup Resources)"]
        RecursiveTypeLoad["RecursiveTypeLoad<br>(Type Resolution)"]
    end

    subgraph "External Library"
        LibCpp2ILMain["LibCpp2ILMain<br>(Main Processing)"]
        LibMetadata["Il2CppMetadata<br>(Game Metadata)"]
        TypeDefinitions["Il2CppTypeDefinition<br>(Type Information)"]
        FieldDefinitions["Il2CppFieldDefinition<br>(Field Information)"]
    end

    InitCpp2IL -->|"initializes"| LibCpp2ILMain
    LibCpp2ILMain -->|"processes"| LibMetadata
    Cpp2ILTempGenerator -->|"implements"| IMonoBehaviourTemplateGenerator
    Cpp2ILTempGenerator -->|"uses"| RecursiveTypeLoad
    RecursiveTypeLoad -->|"reads"| TypeDefinitions
    RecursiveTypeLoad -->|"reads"| FieldDefinitions
    LibMetadata -->|"contains"| TypeDefinitions
    LibMetadata -->|"contains"| FieldDefinitions
```

Sources: Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.Cpp2IL.deps.json

### Initialization Process

The Cpp2IL integration uses the following process to initialize and work with IL2CPP data:

1. **Locate Files**: Find required IL2CPP files (global-metadata.dat, GameAssembly.dll/so)
2. **Initialize Library**: Set up LibCpp2IL with the correct Unity version
3. **Process Metadata**: Load and parse the IL2CPP metadata
4. **Generate Templates**: Create asset templates based on the reconstructed type information

### Template Generation Pipeline

```mermaid
sequenceDiagram
    participant Client as "UABEA Client Code"
    participant Generator as "Cpp2ILTempGenerator"
    participant LibCpp2IL as "LibCpp2IL"
    participant Templates as "Asset Templates"
    
    Client->>Generator: Request script template
    Generator->>LibCpp2IL: Get type information
    LibCpp2IL-->>Generator: Return type definitions
    Generator->>Generator: RecursiveTypeLoad()
    Generator->>Generator: GetAcceptableFields()
    Generator->>Generator: ProcessPPtrTypes()
    Generator->>Templates: Generate template fields
    Templates-->>Client: Return completed template
```

Sources: Libs/AssetsTools.NET.Cpp2IL.dll

## MonoCecil Integration

The MonoCecil integration enables UABEA to work with Mono-based Unity games by processing .NET assemblies directly through the Mono.Cecil library.

### Purpose and Functionality

MonoCecil allows UABEA to:

1. Read and analyze .NET assemblies from Mono-based games
2. Extract type and field definitions for asset templates
3. Process custom attributes and type references
4. Generate templates for MonoBehaviour and ScriptableObject assets

### Key Components

```mermaid
flowchart TD
    subgraph "AssetsTools.NET.MonoCecil"
        MonoCecilTempGenerator["MonoCecilTempGenerator<br>(Template Generation)"]
        ReadTypes["ReadTypes()<br>(Assembly Processing)"]
        GetAcceptableFields["GetAcceptableFields()<br>(Field Selection)"]
        GetTemplateField["GetTemplateField()<br>(Field Creation)"]
    end

    subgraph "Mono.Cecil"
        AssemblyDefinition["AssemblyDefinition<br>(Assembly Data)"]
        TypeDefinition["TypeDefinition<br>(Type Information)"]
        FieldDefinition["FieldDefinition<br>(Field Details)"]
        CustomAttribute["CustomAttribute<br>(Metadata)"]
    end

    MonoCecilTempGenerator -->|"implements"| IMonoBehaviourTemplateGenerator
    MonoCecilTempGenerator -->|"uses"| ReadTypes
    ReadTypes -->|"reads"| AssemblyDefinition
    AssemblyDefinition -->|"contains"| TypeDefinition
    TypeDefinition -->|"contains"| FieldDefinition
    TypeDefinition -->|"has"| CustomAttribute
    FieldDefinition -->|"has"| CustomAttribute
    GetAcceptableFields -->|"processes"| FieldDefinition
    GetTemplateField -->|"creates template from"| FieldDefinition
```

Sources: Libs/AssetsTools.NET.MonoCecil.dll, Libs/AssetsTools.NET.MonoCecil.deps.json

### Assembly Processing

MonoCecil processes assemblies through the following workflow:

1. **Load Assembly**: Read the target .NET assembly using Mono.Cecil
2. **Resolve References**: Load dependent assemblies if needed
3. **Extract Types**: Process type definitions from the assembly
4. **Filter Fields**: Select serializable fields using Unity's serialization rules
5. **Create Templates**: Generate asset templates based on the type information

### Special Type Handling

MonoCecil includes special handling for Unity-specific types and attributes:

- SerializeField attributes
- Unity container types (List, Array)
- Unity reference types (PPtr)
- Custom serializable classes

## Integration with UABEA

Both libraries integrate with UABEA through a common interface, allowing the application to work with either Mono or IL2CPP games transparently.

### Common Interface

```mermaid
classDiagram
    class IMonoBehaviourTemplateGenerator {
        +GetTemplateField(string typeName, bool isRecursiveCall) AssetTypeTemplateField
    }
    
    class MonoCecilTempGenerator {
        +GetTemplateField(string typeName, bool isRecursiveCall) AssetTypeTemplateField
        -ReadTypes() void
        -GetAcceptableFields() List~FieldDefinition~
    }
    
    class Cpp2ILTempGenerator {
        +GetTemplateField(string typeName, bool isRecursiveCall) AssetTypeTemplateField
        -RecursiveTypeLoad() void
        -GetAcceptableFields() List~Il2CppFieldDefinition~
    }
    
    IMonoBehaviourTemplateGenerator <|.. MonoCecilTempGenerator
    IMonoBehaviourTemplateGenerator <|.. Cpp2ILTempGenerator
```

Sources: Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.MonoCecil.dll

### Selection Logic

UABEA automatically selects the appropriate library based on the Unity game type:

1. **Detection Phase**: Determine if the game is Mono or IL2CPP based
2. **Generator Creation**: Create the appropriate template generator
3. **Template Generation**: Use the common interface to generate templates regardless of the underlying implementation

## Unity Version Compatibility

Both libraries need to handle different Unity versions appropriately:

| Unity Version Range | Cpp2IL Support | MonoCecil Support | Notes |
|---------------------|----------------|-------------------|-------|
| 5.x and earlier     | Limited        | Full              | Older versions use Mono exclusively |
| 2017.x - 2018.x     | Partial        | Full              | Transition period with both backends |
| 2019.x and later    | Full           | Full              | Many newer games use IL2CPP |

Sources: Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.MonoCecil.dll

## Common Use Cases

### Inspecting MonoBehaviour Scripts

When inspecting a MonoBehaviour in an asset bundle, UABEA:

1. Determines the script's class name
2. Selects the appropriate template generator (Cpp2IL or MonoCecil)
3. Requests a template for the script
4. Uses the template to properly display and edit serialized data

### Extracting Type Information

Both libraries can be used to extract type information:

1. **Cpp2IL**: Extracts types from IL2CPP metadata
2. **MonoCecil**: Extracts types from .NET assemblies

This type information is crucial for:
- Creating asset templates
- Understanding script structure
- Enabling proper editing of asset data

### Handling Special Unity Types

Both libraries include special handling for Unity-specific types:

- Vector2/3/4, Quaternion, Matrix4x4
- AnimationCurve, Gradient, LayerMask
- Custom serializable classes
- PPtr references to other assets

## Troubleshooting

Common issues when working with these integrations:

1. **Missing Files**: If IL2CPP metadata or Mono assemblies are missing, template generation will fail
2. **Version Mismatch**: If the Unity version is incorrect, type layouts may be wrong
3. **Stripped Assemblies**: Games with stripped assemblies may have incomplete type information
4. **Custom Serialization**: Types with custom serialization may not be fully supported

## Conclusion

The Cpp2IL and MonoCecil integrations provide UABEA with the capability to work with both major Unity scripting backends. Together, they allow UABEA to handle a wide range of Unity games regardless of the underlying implementation details. 

By using common interfaces and automated detection, UABEA can provide a seamless experience for users working with Unity assets, regardless of whether the game uses Mono or IL2CPP.

Sources: Libs/AssetsTools.NET.Cpp2IL.dll, Libs/AssetsTools.NET.MonoCecil.dll, Libs/AssetsTools.NET.Cpp2IL.deps.json, Libs/AssetsTools.NET.MonoCecil.deps.json

---

# Page: Main Application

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

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UABEAvalonia/App.axaml](UABEAvalonia/App.axaml)
- [UABEAvalonia/Forms/InfoWindow.axaml.cs](UABEAvalonia/Forms/InfoWindow.axaml.cs)
- [UABEAvalonia/Forms/MainWindow.axaml.cs](UABEAvalonia/Forms/MainWindow.axaml.cs)
- [UABEAvalonia/Program.cs](UABEAvalonia/Program.cs)
- [UABEAvalonia/TextHighlighting/UABEDumpRegistryOptions.cs](UABEAvalonia/TextHighlighting/UABEDumpRegistryOptions.cs)
- [UABEAvalonia/ThemeHandler.cs](UABEAvalonia/ThemeHandler.cs)
- [UABEAvalonia/Workspace/AssetWorkspace.cs](UABEAvalonia/Workspace/AssetWorkspace.cs)

</details>



This document provides a detailed technical overview of the UABEA (Unity Asset Bundle Extractor Avalonia) user interface system. It covers the primary UI components, their interactions, and how they connect to the underlying functionality. For information on specific asset manipulation capabilities, see [Asset Inspection and Manipulation](#4.2).

## UI Architecture Overview

The UABEA user interface is built with the Avalonia UI framework, providing cross-platform compatibility across Windows, Linux, and potentially other platforms. The UI system consists of multiple windows, dialogs, and components that work together to provide a comprehensive asset extraction and manipulation experience.

```mermaid
graph TD
    subgraph "Main Application Windows"
        MainWindow["MainWindow<br>(Bundle Operations)"]
        InfoWindow["InfoWindow<br>(Asset Operations)"]
        DataWindow["DataWindow<br>(Asset Viewing)"]
    end

    subgraph "Dialog Windows"
        FilterDialog["FilterAssetTypeDialog"]
        SearchDialog["SearchDialog"]
        GoToDialog["GoToAssetDialog"]
        ImportDialog["ImportDialog"]
        ExportDialog["ExportDialog"]
        PluginDialog["PluginWindow"]
    end

    subgraph "Backend Components"
        AssetWorkspace["AssetWorkspace"]
        BundleWorkspace["BundleWorkspace"]
        AssetsManager["AssetsManager"]
        ThemeHandler["ThemeHandler"]
    end

    MainWindow -->|"Opens"| InfoWindow
    InfoWindow -->|"Opens"| DataWindow
    InfoWindow -->|"Uses"| FilterDialog
    InfoWindow -->|"Uses"| SearchDialog
    InfoWindow -->|"Uses"| GoToDialog
    InfoWindow -->|"Uses"| ImportDialog
    InfoWindow -->|"Uses"| ExportDialog
    InfoWindow -->|"Uses"| PluginDialog
    
    MainWindow -->|"Uses"| BundleWorkspace
    InfoWindow -->|"Uses"| AssetWorkspace
    MainWindow -->|"Uses"| ThemeHandler
    
    BundleWorkspace -->|"Uses"| AssetsManager
    AssetWorkspace -->|"Uses"| AssetsManager
```

Sources: [UABEAvalonia/Forms/MainWindow.axaml.cs:18-1026](), [UABEAvalonia/Forms/InfoWindow.axaml.cs:20-82](), [UABEAvalonia/Workspace/AssetWorkspace.cs:11-436]()

## Main Application Window

The MainWindow serves as the entry point for users, providing functionality to open, view, and manipulate asset bundle files.

### Key Components and Functions

- **Menu Bar**: Contains file operations, settings, and application information
- **Bundle File Selector**: ComboBox displaying available files in a bundle
- **Bundle Operation Buttons**: Export, Import, Remove, Info, etc.
- **Theme Switching**: Toggles between light and dark themes

```mermaid
classDiagram
    class MainWindow {
        +BundleWorkspace Workspace
        +AssetsManager am
        +BundleFileInstance BundleInst
        -bool changesUnsaved
        -bool changesMade
        -List~InfoWindow~ openInfoWindows
        +MenuOpen_Click()
        +MenuSave_Click()
        +BtnInfo_Click()
        +SaveBundle()
        +LoadBundle()
        +CompressBundle()
        +SetBundleControlsEnabled()
    }
    
    class BundleWorkspace {
        +AssetsManager am
        +BundleFileInstance BundleInst
        +List~BundleWorkspaceItem~ Files
        +AddOrReplaceFile()
        +RenameFile()
        +GetReplacers()
    }
    
    MainWindow "1" --> "1" BundleWorkspace : uses
    MainWindow "1" --> "*" InfoWindow : opens
```

Sources: [UABEAvalonia/Forms/MainWindow.axaml.cs:18-65](), [UABEAvalonia/Forms/MainWindow.axaml.cs:262-383]()

### User Workflow

When launched, the application presents the main window to the user. From here, users can:

1. Open a bundle file or individual assets file
2. View and select files within a bundle using the ComboBox
3. Perform operations like Export, Import, Remove, or Info on the selected file
4. Save changes to the bundle
5. Toggle between light and dark themes

The main window handles drag-and-drop functionality, allowing users to easily open files by dragging them onto the application window.

Sources: [UABEAvalonia/Forms/MainWindow.axaml.cs:86-89](), [UABEAvalonia/Forms/MainWindow.axaml.cs:181-189]()

## Info Window

The InfoWindow is the central component for asset inspection and manipulation. When a user opens an assets file directly or selects a file in a bundle and clicks "Info", this window displays all assets contained within the file.

### Key Components and Functions

- **Asset DataGrid**: Displays all assets with their IDs, names, and types
- **Asset Details Panel**: Shows selected asset properties (Path ID, File ID, Type)
- **Search Functionality**: Allows searching for assets by name
- **Operation Buttons**: View Data, Export, Import, Edit, Remove, Plugin

```mermaid
classDiagram
    class InfoWindow {
        +AssetWorkspace Workspace
        +AssetsManager am
        -ObservableCollection~AssetInfoDataGridItem~ dataGridItems
        -PluginManager pluginManager
        +BtnViewData_Click()
        +BtnExportRaw_Click()
        +BtnImportRaw_Click()
        +BtnEditData_Click()
        +BtnPlugin_Click()
        +MenuSearchByName_Click()
        +MenuFilter_Click()
        +DataGrid_SelectionChanged()
        +SaveFile()
    }
    
    class AssetWorkspace {
        +AssetsManager am
        +bool fromBundle
        +List~AssetsFileInstance~ LoadedFiles
        +Dictionary~AssetID, AssetContainer~ LoadedAssets
        +bool Modified
        +AddReplacer()
        +GetAssetContainer()
        +GetBaseField()
        +GetAssetsOfType()
    }
    
    class AssetInfoDataGridItem {
        +string Name
        +long PathID
        +int FileID
        +string Type
        +int TypeID
        +long Size
        +AssetContainer assetContainer
    }
    
    InfoWindow "1" --> "1" AssetWorkspace : uses
    InfoWindow "1" --> "*" AssetInfoDataGridItem : displays
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:20-82](), [UABEAvalonia/Forms/InfoWindow.axaml.cs:412-428]()

### Asset Operations

The Info Window provides a rich set of operations for manipulating assets:

1. **View Data**: Opens the DataWindow to show the asset's structured data
2. **Export**: Exports the asset in raw or dumped format
3. **Import**: Imports modified assets from disk
4. **Edit Data**: Allows direct editing of asset properties
5. **Remove**: Removes the asset from the file
6. **Plugin**: Opens the plugin window for specialized asset handling

The operations are implemented as event handlers for button clicks, providing a simple interface to complex functionality.

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:222-410]()

### Search and Filter Functionality

The Info Window includes comprehensive search and filter capabilities:

- **Search by Name**: Searches assets by name text
- **Filter by Type**: Filters the asset list to show only specific asset types
- **Go to Asset**: Jumps to a specific asset by ID

These features help users navigate large asset files with many entries.

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:150-191]()

## Theming System

UABEA supports both light and dark themes through the ThemeHandler class, allowing users to choose their preferred visual style.

```mermaid
classDiagram
    class ThemeHandler {
        -bool _useDarkTheme
        +bool UseDarkTheme
    }
    
    class MainWindow {
        +MenuToggleDarkTheme_Click()
    }
    
    MainWindow --> ThemeHandler : uses
```

The theming system works by setting the application's requested theme variant to either light or dark, which then applies the appropriate styles from the Avalonia styling system.

Sources: [UABEAvalonia/ThemeHandler.cs:10-31](), [UABEAvalonia/Forms/MainWindow.axaml.cs:518-522]()

## UI Workflow and Interaction

The following sequence diagram illustrates the typical workflow when interacting with a bundle file:

```mermaid
sequenceDiagram
    actor User
    participant MainWindow
    participant BundleWorkspace
    participant InfoWindow
    participant AssetWorkspace
    participant DataWindow
    
    User->>MainWindow: Open Bundle File
    MainWindow->>BundleWorkspace: Reset(bundleInst)
    BundleWorkspace-->>MainWindow: Update UI components
    
    User->>MainWindow: Select asset and click Info
    MainWindow->>InfoWindow: Create and show
    InfoWindow->>AssetWorkspace: Create with AssetsManager
    InfoWindow->>InfoWindow: Load assets and populate DataGrid
    
    User->>InfoWindow: Select asset in DataGrid
    InfoWindow->>InfoWindow: Update details panel
    
    User->>InfoWindow: Click View Data
    InfoWindow->>DataWindow: Create and show
    DataWindow->>AssetWorkspace: GetBaseField()
    AssetWorkspace-->>DataWindow: Return asset field data
    DataWindow->>DataWindow: Display structured asset data
    
    User->>InfoWindow: Modify asset
    InfoWindow->>AssetWorkspace: AddReplacer()
    AssetWorkspace->>AssetWorkspace: Mark workspace as modified
    
    User->>InfoWindow: Save changes
    InfoWindow->>AssetWorkspace: Write modified data
    AssetWorkspace-->>InfoWindow: Return success/failure
    InfoWindow-->>MainWindow: Update bundle with changes
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:92-117](), [UABEAvalonia/Forms/MainWindow.axaml.cs:346-383]()

## Application Entry Point and Initialization

The application starts in the Program.cs file, which initializes the Avalonia application and handles command-line arguments if provided.

```mermaid
flowchart TD
    Start["Program.Main()"] --> CheckArgs{"Args.Length > 0?"}
    CheckArgs -->|"Yes"| CommandLine["CommandLineHandler.CLHMain()"]
    CheckArgs -->|"No"| CheckConsole{"Uses Console?"}
    CheckConsole -->|"Yes"| PrintHelp["Print Help Text"]
    CheckConsole -->|"Any"| StartUI["Start Avalonia UI"]
    StartUI --> BuildApp["BuildAvaloniaApp()"]
    BuildApp --> Configure["Configure<App>()"]
    Configure --> UsePlatformDetect["UsePlatformDetect()"]
    UsePlatformDetect --> InitApp["Initialize App"]
    InitApp --> ShowMainWindow["Show MainWindow"]
```

Sources: [UABEAvalonia/Program.cs:21-54]()

## Dialog Windows

UABEA includes several specialized dialog windows for various operations:

- **FilterAssetTypeDialog**: Filters assets by their type
- **SearchDialog**: Provides search functionality
- **GoToAssetDialog**: Jumps to a specific asset by ID
- **ImportBatch/ExportBatch**: Handles batch import/export operations
- **PluginWindow**: Provides access to plugin functionality
- **MessageBoxUtil**: Shows message boxes for information and confirmation

These dialogs enhance the functionality of the main windows and provide a consistent user experience.

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:185-191](), [UABEAvalonia/Forms/InfoWindow.axaml.cs:635-647]()

## Application Styling

The application's visual appearance is controlled through Avalonia styles defined in App.axaml:

- Uses SimpleTheme as the base theme
- Includes DataGrid styles for asset lists
- Includes AvaloniaEdit styles for text editing
- Defines custom control styles

The application uses a consistent style across all windows and dialogs, with the ability to switch between light and dark themes.

Sources: [UABEAvalonia/App.axaml:1-20]()

## Error Handling and Recovery

UABEA includes comprehensive error handling to prevent crashes and provide useful feedback:

- Unhandled exceptions are logged to a file for debugging
- User-friendly error messages are displayed for common issues
- Confirmation dialogs prevent accidental data loss

This ensures a robust user experience even when dealing with complex or corrupted asset files.

Sources: [UABEAvalonia/Program.cs:57-76]()

## Plugin Integration

The UI integrates with the plugin system to provide extended functionality for specific asset types:

- The PluginManager loads plugins from the plugins directory
- The Plugin button in the Info Window opens the plugin interface
- Plugins can register custom import/export operations

This extensible architecture allows the UI to support specialized asset types and operations.

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:402-410]()

---

# Page: Asset Inspection and Manipulation

# Asset Inspection and Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UABEAvalonia/Forms/AssetsFileInfo/AssetsFileInfoWindow.Script.axaml.cs](UABEAvalonia/Forms/AssetsFileInfo/AssetsFileInfoWindow.Script.axaml.cs)
- [UABEAvalonia/Forms/AssetsFileInfo/AssetsFileInfoWindow.axaml.cs](UABEAvalonia/Forms/AssetsFileInfo/AssetsFileInfoWindow.axaml.cs)
- [UABEAvalonia/Forms/DataWindow.axaml.cs](UABEAvalonia/Forms/DataWindow.axaml.cs)
- [UABEAvalonia/Forms/FilterAssetTypeDialog.axaml.cs](UABEAvalonia/Forms/FilterAssetTypeDialog.axaml.cs)
- [UABEAvalonia/Forms/GoToAssetDialog.axaml.cs](UABEAvalonia/Forms/GoToAssetDialog.axaml.cs)
- [UABEAvalonia/Forms/InfoWindow.axaml.cs](UABEAvalonia/Forms/InfoWindow.axaml.cs)
- [UABEAvalonia/Forms/MainWindow.axaml.cs](UABEAvalonia/Forms/MainWindow.axaml.cs)
- [UABEAvalonia/Workspace/AssetWorkspace.cs](UABEAvalonia/Workspace/AssetWorkspace.cs)

</details>



## Purpose and Scope

This document explains how UABEA enables users to inspect and modify Unity assets through its graphical interface. It covers the viewing and editing capabilities for asset information, type trees, and script data. This section focuses on the operations performed on assets after they've been loaded from asset bundles or standalone assets files.

For related topics:
- For loading assets from bundles, see [Main Application](#4)
- For plugin-based asset editing, see [Plugin System](#5)
- For information about the underlying asset data structures, see [AssetsTools.NET](#3.1)

## Core Architecture

The asset inspection and manipulation system is built around several key components that work together to provide a comprehensive set of tools for viewing and modifying Unity assets.

```mermaid
graph TD
    subgraph "Interface Layer"
        InfoWindow["InfoWindow<br>(Main Asset List UI)"]
        DataWindow["DataWindow<br>(Asset Data Inspector)"]
        GoToAssetDialog["GoToAssetDialog<br>(Asset Navigation)"]
        FilterAssetTypeDialog["FilterAssetTypeDialog<br>(Type Filtering)"]
        AssetsFileInfoWindow["AssetsFileInfoWindow<br>(File Metadata)"]
        PluginWindow["PluginWindow<br>(Plugin Operations)"]
    end

    subgraph "Data Management Layer"
        AssetWorkspace["AssetWorkspace<br>(Asset Management)"]
        AssetContainer["AssetContainer<br>(Asset Data Wrapper)"]
        AssetImportExport["AssetImportExport<br>(Import/Export)"]
    end

    subgraph "Core Operations"
        TypeInspection["Type Inspection"]
        DataViewing["Data Viewing"]
        AssetEditing["Asset Editing"]
        AssetReplacement["Asset Replacement"]
        ScriptInspection["Script Inspection"]
        DependencyViewing["Dependency Viewing"]
    end

    InfoWindow -->|"Shows Asset List"| AssetWorkspace
    InfoWindow -->|"Opens"| DataWindow
    InfoWindow -->|"Opens"| GoToAssetDialog
    InfoWindow -->|"Opens"| FilterAssetTypeDialog
    InfoWindow -->|"Opens"| AssetsFileInfoWindow
    InfoWindow -->|"Opens"| PluginWindow

    DataWindow -->|"Displays Data"| AssetContainer
    
    GoToAssetDialog -->|"Navigate To"| AssetWorkspace
    FilterAssetTypeDialog -->|"Filter Assets"| InfoWindow
    
    AssetWorkspace -->|"Manages"| AssetContainer
    AssetContainer -->|"Stores"| TypeInspection
    AssetContainer -->|"Enables"| DataViewing
    AssetContainer -->|"Allows"| AssetEditing
    
    AssetImportExport -->|"Facilitates"| AssetReplacement

    AssetsFileInfoWindow -->|"Enables"| ScriptInspection
    AssetsFileInfoWindow -->|"Enables"| DependencyViewing
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:20-82](), [UABEAvalonia/Workspace/AssetWorkspace.cs:12-66](), [UABEAvalonia/Forms/DataWindow.axaml.cs:12-37]()

The core architecture revolves around:

1. **InfoWindow**: The main interface for viewing loaded assets in a grid format, providing access to inspection and manipulation operations.
2. **AssetWorkspace**: Manages loaded assets and provides methods for retrieving, modifying, and saving asset data.
3. **DataWindow**: Provides a tree view of asset data for detailed inspection.
4. **AssetContainer**: Wraps asset data with information about its location, type, and content.

## Asset Loading and Viewing Workflow

```mermaid
sequenceDiagram
    participant User
    participant InfoWindow as "InfoWindow"
    participant AssetWorkspace as "AssetWorkspace"
    participant DataWindow as "DataWindow"
    participant AssetsFileInfoWindow as "AssetsFileInfoWindow"
    
    User->>InfoWindow: Select asset in data grid
    InfoWindow->>InfoWindow: Display basic properties
    
    User->>InfoWindow: Click "View Data"
    InfoWindow->>AssetWorkspace: GetBaseField(container)
    AssetWorkspace-->>InfoWindow: AssetTypeValueField
    InfoWindow->>DataWindow: Open with asset data
    DataWindow->>User: Display hierarchical asset data
    
    User->>InfoWindow: Click "Info/TypeTree/Dependencies/Scripts"
    InfoWindow->>AssetsFileInfoWindow: Open with selected tab
    AssetsFileInfoWindow->>User: Display file metadata
    
    User->>InfoWindow: Click "Go To Asset"
    InfoWindow->>GoToAssetDialog: Open dialog
    User->>GoToAssetDialog: Enter FileID and PathID
    GoToAssetDialog->>InfoWindow: Return AssetPPtr
    InfoWindow->>InfoWindow: Navigate to specified asset
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:222-237](), [UABEAvalonia/Forms/InfoWindow.axaml.cs:202-216](), [UABEAvalonia/Forms/InfoWindow.axaml.cs:171-183]()

## Asset Information Display

The primary interface for asset inspection is the InfoWindow, which displays a grid of assets with key information:

| Field | Description |
|-------|-------------|
| Name | Asset name (if available) |
| Container | File containing the asset |
| PathID | Unique identifier for the asset within its file |
| Size | Size of the asset in bytes |
| Type | Asset class type (e.g., Texture2D, GameObject) |
| Type ID | Numeric ID of the asset type |

When an asset is selected, additional information is shown in text boxes at the bottom of the window:
- Name
- Path ID
- File ID
- Type (with hexadecimal ID)

### Asset Data Inspection

For detailed inspection of asset data, the DataWindow provides a hierarchical tree view of all fields and values within an asset.

```mermaid
graph TD
    subgraph "DataWindow Process"
        Selection["Select Asset in InfoWindow"]
        ViewData["Click 'View Data' Button"]
        LoadAsset["Load Asset Data from AssetWorkspace"]
        WarnSize["Size Warning if Asset > 500KB"]
        DisplayTree["Display Asset Data in TreeView"]
    end
    
    Selection --> ViewData
    ViewData --> WarnSize
    WarnSize --> LoadAsset
    LoadAsset --> DisplayTree
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:222-237](), [UABEAvalonia/Forms/DataWindow.axaml.cs:28-37](), [UABEAvalonia/Forms/InfoWindow.axaml.cs:620-633]()

Large assets (over 500KB) trigger a warning before loading to prevent performance issues. The `WarnIfAssetSizeLarge` method checks asset size and prompts the user before loading large assets.

## Asset Filtering and Navigation

UABEA provides several methods to filter and navigate through assets:

### Type Filtering

Assets can be filtered by type using the `FilterAssetTypeDialog`:

```mermaid
graph TD
    subgraph "Type Filtering Process"
        OpenFilter["Open Filter Dialog"]
        DisplayTypes["Display Available Types"]
        SelectTypes["Select/Deselect Types"]
        ApplyFilter["Apply Filter to Asset Grid"]
    end
    
    OpenFilter --> DisplayTypes
    DisplayTypes --> SelectTypes
    SelectTypes --> ApplyFilter
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:185-194](), [UABEAvalonia/Forms/FilterAssetTypeDialog.axaml.cs:29-58]()

### Asset Navigation

The `GoToAssetDialog` allows direct navigation to a specific asset by providing its file ID and path ID:

```mermaid
graph TD
    subgraph "Asset Navigation"
        OpenDialog["Open Go To Asset Dialog"]
        SelectFile["Select File from Dropdown"]
        EnterPathID["Enter Path ID"]
        Navigate["Navigate to Asset"]
    end
    
    OpenDialog --> SelectFile
    SelectFile --> EnterPathID
    EnterPathID --> Navigate
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:171-183](), [UABEAvalonia/Forms/GoToAssetDialog.axaml.cs:28-81]()

### Search Functionality

The InfoWindow includes a search function to find assets by name:

```mermaid
graph TD
    subgraph "Asset Search"
        OpenSearch["Open Search Dialog"]
        EnterText["Enter Search Text"]
        SetOptions["Set Search Options<br>(Direction, Case Sensitivity)"]
        FindAsset["Find Matching Asset"]
        ContinueSearch["Press F3 to Continue Search"]
    end
    
    OpenSearch --> EnterText
    EnterText --> SetOptions
    SetOptions --> FindAsset
    FindAsset --> ContinueSearch
    ContinueSearch --> FindAsset
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:150-170](), [UABEAvalonia/Forms/InfoWindow.axaml.cs:84-90]()

## Asset Manipulation Operations

UABEA provides comprehensive tools for modifying assets:

### Data Export and Import

Assets can be exported in two formats:
1. **Raw Export**: Exports the binary asset data without modification
2. **Dump Export**: Exports a human-readable representation in TXT or JSON format

Similarly, assets can be imported from these formats to replace existing assets.

```mermaid
flowchart TD
    subgraph "Export Operations"
        ExportRaw["Export Raw<br>(Binary Data)"]
        ExportDump["Export Dump<br>(Text/JSON)"]
    end
    
    subgraph "Import Operations"
        ImportRaw["Import Raw<br>(Binary Data)"]
        ImportDump["Import Dump<br>(Text/JSON)"]
    end
    
    subgraph "Batch Operations"
        BatchExport["Batch Export<br>(Multiple Assets)"]
        BatchImport["Batch Import<br>(Multiple Assets)"]
    end
    
    Asset["Selected Asset(s)"] --> ExportRaw
    Asset --> ExportDump
    
    ExportRaw --> |".dat file"| FileSystem["File System"]
    ExportDump --> |".txt or .json file"| FileSystem
    
    FileSystem --> ImportRaw
    FileSystem --> ImportDump
    
    ImportRaw --> |"AssetsReplacer"| ModifiedAsset["Modified Asset"]
    ImportDump --> |"AssetsReplacer"| ModifiedAsset
    
    Asset --> |"Multiple Selection"| BatchExport
    BatchExport --> FileSystem
    FileSystem --> BatchImport
    BatchImport --> ModifiedAsset
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:308-796]()

The import/export processes use the `AssetImportExport` class to handle conversion between different formats. When importing, the system creates an `AssetsReplacer` object that describes the changes to be made, which is then added to the `AssetWorkspace` to track pending changes.

### Asset Editing

For direct editing of asset data, UABEA provides:

1. **View Data**: Opens the `DataWindow` to view the asset structure
2. **Edit Data**: Opens a specialized editor for modifying the asset
3. **Remove**: Removes the asset from the file (careful: this can cause issues if the asset is referenced by others)
4. **Plugin**: Opens the plugin system for specialized editing operations (see [Plugin System](#5))

```mermaid
graph TD
    subgraph "Asset Modification Flow"
        ViewData["View Data<br>(Read-only Inspection)"]
        EditData["Edit Data<br>(Modify Asset Fields)"]
        RemoveAsset["Remove Asset<br>(Delete from File)"]
        PluginOps["Plugin Operations<br>(Specialized Editing)"]
        
        CreateReplacer["Create AssetsReplacer"]
        AddToWorkspace["Add to AssetWorkspace"]
        SaveChanges["Save Changes to File"]
    end
    
    EditData --> CreateReplacer
    RemoveAsset --> |"AssetsRemover"| CreateReplacer
    PluginOps --> CreateReplacer
    
    CreateReplacer --> AddToWorkspace
    AddToWorkspace --> SaveChanges
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:360-410](), [UABEAvalonia/Workspace/AssetWorkspace.cs:68-128]()

## File Metadata Inspection

UABEA provides tools for inspecting and modifying file metadata through the `AssetsFileInfoWindow`:

### Type Tree Information

Type trees define the structure of different asset types. The `AssetsFileInfoWindow` allows viewing the type tree information for each file:

```mermaid
graph TD
    subgraph "Type Tree Inspection"
        OpenInfoWindow["Open AssetsFileInfoWindow"]
        SelectTypeTreeTab["Select Type Tree Tab"]
        ViewTypeDefinitions["View Type Definitions"]
        InspectTypeTree["Inspect Type Structure"]
    end
    
    OpenInfoWindow --> SelectTypeTreeTab
    SelectTypeTreeTab --> ViewTypeDefinitions
    ViewTypeDefinitions --> InspectTypeTree
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:207-210](), [UABEAvalonia/Forms/AssetsFileInfo/AssetsFileInfoWindow.axaml.cs:14-126]()

### Script Information

For games with scripts, UABEA can display information about the scripts used in the asset file:

```mermaid
graph TD
    subgraph "Script Inspection"
        OpenInfoWindow["Open AssetsFileInfoWindow"]
        SelectScriptTab["Select Script Tab"]
        LoadScriptTypes["Load Script Type References"]
        DisplayScriptList["Display Script List with Names"]
    end
    
    OpenInfoWindow --> SelectScriptTab
    SelectScriptTab --> LoadScriptTypes
    LoadScriptTypes --> DisplayScriptList
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:216-220](), [UABEAvalonia/Forms/AssetsFileInfo/AssetsFileInfoWindow.Script.axaml.cs:10-52]()

The script inspection functionality extracts information about MonoBehaviour scripts, showing their namespace and class name.

### Dependency Management

Assets often reference other assets. UABEA provides tools for viewing and managing these dependencies:

```mermaid
graph TD
    subgraph "Dependency Management"
        OpenInfoWindow["Open AssetsFileInfoWindow"]
        SelectDepsTab["Select Dependencies Tab"]
        ViewDependencies["View File Dependencies"]
        ModifyDeps["Modify Dependencies if Needed"]
    end
    
    OpenInfoWindow --> SelectDepsTab
    SelectDepsTab --> ViewDependencies
    ViewDependencies --> ModifyDeps
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:211-215](), [UABEAvalonia/Forms/AssetsFileInfo/AssetsFileInfoWindow.axaml.cs:14-126]()

## Special Asset Views

### Scene Hierarchy View

For GameObject assets and components, UABEA provides a hierarchical view of the scene structure:

```mermaid
graph TD
    subgraph "Scene Hierarchy Viewing"
        SelectAsset["Select GameObject or Component"]
        ClickSceneView["Click Scene View Button"]
        LoadGameObject["Load GameObject"]
        DisplayHierarchy["Display Scene Hierarchy"]
    end
    
    SelectAsset --> ClickSceneView
    ClickSceneView --> LoadGameObject
    LoadGameObject --> DisplayHierarchy
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:238-306]()

For component assets, the system first finds the parent GameObject before displaying the hierarchy.

## Saving Changes

After making changes to assets, UABEA provides methods to save them:

```mermaid
flowchart TD
    subgraph "Save Process"
        ModifyAssets["Modify Assets"]
        AddReplacers["Add AssetsReplacers to Workspace"]
        SaveChanges["Save Changes"]
        
        subgraph "Save Paths"
            FromBundle["From Bundle<br>(Store in Memory)"]
            DirectSave["Direct Save<br>(Overwrite File)"]
            SaveAs["Save As<br>(New File)"]
        end
    end
    
    ModifyAssets --> AddReplacers
    AddReplacers --> SaveChanges
    
    SaveChanges --> FromBundle
    SaveChanges --> DirectSave
    SaveChanges --> SaveAs
    
    FromBundle --> |"Return to Bundle Window"| BundleSave["Bundle Save Process"]
    DirectSave --> FileSystem["File System"]
    SaveAs --> FileSystem
```

Sources: [UABEAvalonia/Forms/InfoWindow.axaml.cs:472-611](), [UABEAvalonia/Forms/MainWindow.axaml.cs:550-584]()

When saving changes to assets that came from a bundle, the changes are stored in memory and applied when the bundle itself is saved. For standalone assets files, changes can be saved directly to the original file or to a new file.

## Integration with Core Systems

The asset inspection and manipulation system integrates closely with other UABEA components:

1. **AssetsTools.NET**: Provides the core functionality for reading and writing asset data (see [AssetsTools.NET](#3.1))
2. **Plugin System**: Extends editing capabilities with specialized tools for different asset types (see [Plugin System](#5))
3. **Type System**: Uses type information to properly interpret and display asset data

This integration allows UABEA to handle a wide variety of Unity asset types across different Unity versions.

Sources: [UABEAvalonia/Workspace/AssetWorkspace.cs:1-436](), [UABEAvalonia/Forms/InfoWindow.axaml.cs:1-19]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TexturePlugin/TextureHelper.cs](TexturePlugin/TextureHelper.cs)
- [UABEAvalonia/CommandLineHandler.cs](UABEAvalonia/CommandLineHandler.cs)

</details>



This document provides detailed information about the command-line interface (CLI) capabilities of Unity Asset Bundle Extractor Avalonia (UABEA). The CLI functionality is designed for batch processing and automation of Unity asset bundle operations. For information about the graphical user interface, see [User Interface](#4.1).

## Overview

UABEA's command-line interface allows users to perform operations such as batch exporting and importing of bundle files, as well as applying EMIP (Emulator Installation Package) files, without using the graphical interface. This is particularly useful for automation, scripting, and working with large numbers of asset bundles.

The CLI functionality is currently labeled as "VERY EARLY" in development, which means some features may be unstable or subject to change.

```mermaid
flowchart TD
    subgraph "UABEA Command Line Interface"
        CLI["Command Line Execution"]
        CommandParsing["Command Parsing (CLHMain)"]
        HelpDisplay["Help Display (PrintHelp)"]
        
        subgraph "Commands"
            BatchExport["batchexportbundle"]
            BatchImport["batchimportbundle"]
            ApplyEMIP["applyemip"]
        end
        
        subgraph "Asset Processing"
            Decompression["Bundle Decompression"]
            AssetExtraction["Asset Extraction"]
            AssetReplacement["Asset Replacement"]
            EMIPInstallation["EMIP Installation"]
        end
    end
    
    CLI --> CommandParsing
    CommandParsing --> HelpDisplay
    CommandParsing --> BatchExport
    CommandParsing --> BatchImport
    CommandParsing --> ApplyEMIP
    
    BatchExport --> Decompression
    BatchExport --> AssetExtraction
    
    BatchImport --> Decompression
    BatchImport --> AssetReplacement
    
    ApplyEMIP --> EMIPInstallation
    EMIPInstallation --> Decompression
    EMIPInstallation --> AssetReplacement
```

**Diagram: UABEA Command Line Interface Structure**

Sources: [UABEAvalonia/CommandLineHandler.cs:349-371]()

## Command Line Syntax

UABEA's CLI uses the following general syntax:

```
UABEAvalonia [command] [arguments] [options]
```

Where:
- `[command]` is one of the available commands (batchexportbundle, batchimportbundle, applyemip)
- `[arguments]` are command-specific arguments (typically a directory or file path)
- `[options]` are optional flags that modify the command's behavior

### Available Commands

UABEA currently supports the following CLI commands:

| Command | Description | Arguments |
|---------|-------------|-----------|
| `batchexportbundle` | Extracts all assets from bundles in a directory | `<directory>` |
| `batchimportbundle` | Imports assets back into bundles in a directory | `<directory>` |
| `applyemip` | Applies an EMIP file to a directory | `<emip file> <directory>` |

Sources: [UABEAvalonia/CommandLineHandler.cs:11-31](), [UABEAvalonia/CommandLineHandler.cs:349-371]()

### Command Line Flags

The following flags can be used to modify the behavior of bundle operations:

| Flag | Description |
|------|-------------|
| `-keepnames` | Writes out to the exact file name in the bundle without prepending the bundle's name |
| `-kd` | Keeps temporary .decomp files after operation completion |
| `-fd` | Overwrites existing .decomp files |
| `-md` | Decompresses bundles into memory without writing .decomp files |

Sources: [UABEAvalonia/CommandLineHandler.cs:20-30]()

## Command Implementation Details

### Command Line Entry Point

The main entry point for all CLI operations is the `CLHMain` method, which parses the provided arguments and routes execution to the appropriate command handler.

```mermaid
sequenceDiagram
    participant Application
    participant CLHMain
    participant CommandHandler
    participant AssetProcessing
    
    Application->>CLHMain: Pass command line args
    CLHMain->>CLHMain: Parse command
    
    alt No arguments or invalid command
        CLHMain->>CLHMain: PrintHelp()
    else batchexportbundle
        CLHMain->>CommandHandler: BatchExportBundle(args)
        CommandHandler->>CommandHandler: GetMainFileName(args)
        CommandHandler->>CommandHandler: GetFlags(args)
        CommandHandler->>AssetProcessing: Process bundles
    else batchimportbundle
        CLHMain->>CommandHandler: BatchImportBundle(args)
        CommandHandler->>CommandHandler: GetMainFileName(args)
        CommandHandler->>CommandHandler: GetFlags(args)
        CommandHandler->>AssetProcessing: Process bundles
    else applyemip
        CLHMain->>CommandHandler: ApplyEmip(args)
        CommandHandler->>CommandHandler: GetFlags(args)
        CommandHandler->>AssetProcessing: Apply EMIP file
    end
    
    AssetProcessing-->>Application: Operation result
```

**Diagram: Command Line Execution Flow**

Sources: [UABEAvalonia/CommandLineHandler.cs:349-371]()

### Batch Export Bundle

The `batchexportbundle` command processes all bundle files in a specified directory, decompressing them if necessary, and extracts their contents to the same directory.

```mermaid
flowchart TD
    Start["Start BatchExportBundle"] --> GetDirectory["Get export directory path"]
    GetDirectory --> ValidateDir["Validate directory exists"]
    ValidateDir --> GetFlags["Get command flags"]
    GetFlags --> LoopFiles["Loop through files in directory"]
    
    LoopFiles --> CheckFile["Check if file is a bundle"]
    CheckFile --> DecompressBundle["Decompress bundle if needed"]
    DecompressBundle --> LoopEntries["Loop through bundle entries"]
    LoopEntries --> ExtractData["Extract asset data"]
    ExtractData --> WriteFile["Write data to file"]
    WriteFile --> CleanUp["Clean up (delete .decomp if needed)"]
    CleanUp --> NextFile["Process next file"]
    
    NextFile -->|"More files"| LoopFiles
    NextFile -->|"No more files"| Done["Complete"]
```

**Diagram: Batch Export Bundle Process**

Sources: [UABEAvalonia/CommandLineHandler.cs:101-154]()

The process involves:
1. Validating the existence of the export directory
2. Processing command flags
3. For each file in the directory:
   - Detecting if it's a bundle file
   - Decompressing the bundle if needed
   - Extracting each asset from the bundle
   - Writing the extracted assets to files with appropriate naming

### Batch Import Bundle

The `batchimportbundle` command scans a directory for bundle files and looks for matching extracted assets to import back into the bundles.

```mermaid
flowchart TD
    Start["Start BatchImportBundle"] --> GetDirectory["Get import directory path"]
    GetDirectory --> ValidateDir["Validate directory exists"]
    ValidateDir --> GetFlags["Get command flags"]
    GetFlags --> LoopFiles["Loop through files in directory"]
    
    LoopFiles --> CheckFile["Check if file is a bundle"]
    CheckFile --> DecompressBundle["Decompress bundle if needed"]
    DecompressBundle --> InitReplacers["Initialize replacers list"]
    InitReplacers --> LoopEntries["Loop through bundle entries"]
    LoopEntries --> CheckMatchingFile["Check for matching exported file"]
    
    CheckMatchingFile -->|"File exists"| AddReplacer["Add file as bundle replacer"]
    CheckMatchingFile -->|"No match"| NextEntry["Check next entry"]
    AddReplacer --> NextEntry
    
    NextEntry -->|"More entries"| LoopEntries
    NextEntry -->|"All entries processed"| WriteChanges["Write changes to bundle"]
    WriteChanges --> CleanUp["Clean up resources"]
    CleanUp --> NextFile["Process next file"]
    
    NextFile -->|"More files"| LoopFiles
    NextFile -->|"No more files"| Done["Complete"]
```

**Diagram: Batch Import Bundle Process**

Sources: [UABEAvalonia/CommandLineHandler.cs:156-235]()

The process involves:
1. Validating the existence of the import directory
2. Processing command flags
3. For each bundle file in the directory:
   - Decompressing the bundle if needed
   - Finding matching extracted asset files
   - Creating a replacer for each asset to be imported
   - Writing the modified bundle back to disk

### Apply EMIP

The `applyemip` command applies an EMIP (Emulator Installation Package) file to a target directory. EMIP files contain replacements for assets in existing bundles or standalone assets files.

```mermaid
flowchart TD
    Start["Start ApplyEmip"] --> GetArgs["Get EMIP file and root directory"]
    GetArgs --> ValidateEMIP["Validate EMIP file exists"]
    ValidateEMIP --> ReadEMIP["Read EMIP package"]
    ReadEMIP --> DisplayInfo["Display mod information"]
    DisplayInfo --> ProcessFiles["Process affected files"]
    
    ProcessFiles --> CheckFileType{"Check if file is bundle or assets file"}
    
    CheckFileType -->|"Bundle"| ProcessBundle["Process bundle file"]
    ProcessBundle --> DecompressBundle["Decompress bundle"]
    DecompressBundle --> CreateReplacers["Create bundle replacers"]
    CreateReplacers --> WriteModified["Write modified bundle"]
    WriteModified --> Backup["Create backup of original"]
    Backup --> SwapFiles["Swap mod file with original"]
    
    CheckFileType -->|"Assets File"| ProcessAssets["Process assets file"]
    ProcessAssets --> ReadAssets["Read assets file"]
    ReadAssets --> CreateAssetsReplacers["Create assets replacers"]
    CreateAssetsReplacers --> WriteModifiedAssets["Write modified assets file"]
    WriteModifiedAssets --> BackupAssets["Create backup of original"]
    BackupAssets --> SwapAssetsFiles["Swap mod file with original"]
    
    SwapFiles --> NextFile["Process next affected file"]
    SwapAssetsFiles --> NextFile
    
    NextFile -->|"More files"| ProcessFiles
    NextFile -->|"No more files"| Done["Complete"]
```

**Diagram: Apply EMIP Process**

Sources: [UABEAvalonia/CommandLineHandler.cs:237-347]()

The process involves:
1. Reading and validating the EMIP file
2. Displaying information about the mod
3. Processing each affected file:
   - For bundle files: decompressing, creating replacers, writing modified bundles
   - For assets files: reading, creating replacers, writing modified assets
4. Creating backups of original files
5. Swapping modified files with originals

## Internal Implementation Details

### Bundle Decompression

The `DecompressBundle` method is a core utility used by all commands to handle compressed Unity bundles. It reads a bundle file and decompresses it if necessary.

```mermaid
flowchart TD
    Start["DecompressBundle"] --> ReadBundle["Read bundle file"]
    ReadBundle --> CheckCompressed{"Is bundle compressed?"}
    
    CheckCompressed -->|"Yes"| CheckDecompFile{"decompFile parameter is null?"}
    CheckDecompFile -->|"Yes"| UseMemory["Use memory stream"]
    CheckDecompFile -->|"No"| CreateFile["Create file stream"]
    
    UseMemory --> Unpack["Unpack bundle"]
    CreateFile --> Unpack
    
    Unpack --> RereadBundle["Re-read unpacked bundle"]
    
    CheckCompressed -->|"No"| ReturnBundle["Return bundle as-is"]
    RereadBundle --> ReturnBundle
```

**Diagram: Bundle Decompression Process**

Sources: [UABEAvalonia/CommandLineHandler.cs:54-84]()

### Flag Processing

The CLI uses utility methods to extract flags and file paths from command arguments:

- `GetMainFileName`: Extracts the main file or directory path from arguments
- `GetFlags`: Collects all flag options (starting with `-`) from the arguments

Sources: [UABEAvalonia/CommandLineHandler.cs:33-52]()

### Backup Creation

The system creates sequential backups of files before modifying them using the `GetNextBackup` method. This ensures that original files are not lost during operations.

Sources: [UABEAvalonia/CommandLineHandler.cs:86-99]()

## Usage Examples

### Basic Command Examples

Here are some basic examples of how to use the CLI commands:

**Export all assets from bundles in a directory:**
```
UABEAvalonia batchexportbundle C:\UnityGame\AssetBundles
```

**Import modified assets back into bundles:**
```
UABEAvalonia batchimportbundle C:\UnityGame\AssetBundles
```

**Apply an EMIP mod file:**
```
UABEAvalonia applyemip C:\Mods\MyMod.emip C:\UnityGame
```

### Using Flags

**Export with original names:**
```
UABEAvalonia batchexportbundle C:\UnityGame\AssetBundles -keepnames
```

**Process bundles in memory without creating .decomp files:**
```
UABEAvalonia batchexportbundle C:\UnityGame\AssetBundles -md
```

**Keep decompressed bundle files for further processing:**
```
UABEAvalonia batchimportbundle C:\UnityGame\AssetBundles -kd
```

## Limitations and Notes

As indicated in the help text, the command line support is in very early development and may have stability issues. Users should be aware of the following limitations:

1. The `-keepnames` flag will produce files that are not compatible with the batch import functionality.
2. When using the batch import feature, only files that follow the naming convention `[bundlename]_[assetname]` will be recognized and imported.
3. Bundle decompression behavior can be controlled through the `-kd`, `-fd`, and `-md` flags, but these have different implications for performance and disk usage.

Sources: [UABEAvalonia/CommandLineHandler.cs:11-31]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AudioClipPlugin/Program.cs](AudioClipPlugin/Program.cs)
- [FontPlugin/Program.cs](FontPlugin/Program.cs)
- [TextAssetPlugin/Program.cs](TextAssetPlugin/Program.cs)
- [TextAssetPlugin/TextAssetPlugin.csproj](TextAssetPlugin/TextAssetPlugin.csproj)
- [TexturePlugin/Program.cs](TexturePlugin/Program.cs)
- [TexturePlugin/Texture2DSwitchDeswizzler.cs](TexturePlugin/Texture2DSwitchDeswizzler.cs)
- [TexturePlugin/TextureImportExport.cs](TexturePlugin/TextureImportExport.cs)
- [TexturePlugin/TexturePlugin.csproj](TexturePlugin/TexturePlugin.csproj)
- [TexturePluginPreview/TexturePluginPreview.csproj](TexturePluginPreview/TexturePluginPreview.csproj)
- [UABEAvalonia/Forms/GameObjectViewWindow.axaml.cs](UABEAvalonia/Forms/GameObjectViewWindow.axaml.cs)
- [UABEAvalonia/Forms/PluginWindow.axaml](UABEAvalonia/Forms/PluginWindow.axaml)
- [UABEAvalonia/UABEAvalonia.csproj](UABEAvalonia/UABEAvalonia.csproj)

</details>



The Plugin System is a core component of UABEA (Unity Asset Bundle Extractor Avalonia) that provides an extensible architecture for handling different types of Unity assets. This system allows specialized functionality for importing, exporting, and editing various asset types without modifying the main application codebase.

The plugin architecture uses a standardized interface that allows developers to create plugins that seamlessly integrate with UABEA. Each plugin declares what types of assets it can handle and what operations it can perform on them.

## Architecture Overview

The plugin system is built around a set of interfaces and classes that define how plugins are registered, discovered, and executed.

```mermaid
classDiagram
    class UABEAPlugin {
        +PluginInfo Init()
    }
    class PluginInfo {
        +string name
        +List~UABEAPluginOption~ options
    }
    class UABEAPluginOption {
        +bool SelectionValidForPlugin(AssetsManager, UABEAPluginAction, List~AssetContainer~, out string)
        +Task~bool~ ExecutePlugin(Window, AssetWorkspace, List~AssetContainer~)
    }
    class AssetWorkspace {
        +AddReplacer()
        +GetBaseField()
    }
    
    UABEAPlugin --> PluginInfo : returns
    PluginInfo *-- UABEAPluginOption : contains
    UABEAPluginOption ..> AssetWorkspace : uses
```

Sources: [TexturePlugin/Program.cs:14-33](), [TextAssetPlugin/Program.cs:239-251](), [AudioClipPlugin/Program.cs:280-291](), [FontPlugin/Program.cs:239-251]()

### Core Components

1. **UABEAPlugin Interface** - Base interface that all plugins must implement
2. **PluginInfo** - Contains metadata about the plugin and its available options
3. **UABEAPluginOption** - Represents a specific action a plugin can perform (import, export, etc.)
4. **Plugin Registry** - Manages the loading and registration of plugins

### Plugin Loading Process

```mermaid
sequenceDiagram
    participant App as "UABEA Application"
    participant Loader as "Plugin Loader"
    participant PluginDir as "plugins/ Directory"
    participant Plugin as "Plugin DLL"
    participant Registry as "Plugin Registry"
    
    App->>Loader: Start application
    Loader->>PluginDir: Scan for .dll files
    PluginDir-->>Loader: List of plugin DLLs
    loop For each plugin DLL
        Loader->>Plugin: Load assembly
        Loader->>Plugin: Find UABEAPlugin implementations
        Plugin-->>Loader: Return plugin instances
        Loader->>Plugin: Call Init() method
        Plugin-->>Loader: Return PluginInfo
        Loader->>Registry: Register plugin and options
    end
    App->>Registry: Query available plugins
```

Sources: [UABEAvalonia/UABEAvalonia.csproj:79-86](), [TexturePlugin/TexturePlugin.csproj:99-112](), [TextAssetPlugin/TextAssetPlugin.csproj:31-38]()

## Plugin Interface

All plugins must implement the `UABEAPlugin` interface, which contains a single method:

```csharp
public interface UABEAPlugin
{
    PluginInfo Init();
}
```

The `Init()` method returns a `PluginInfo` object that contains the plugin's name and a list of options (functionality) it provides:

```csharp
public class PluginInfo
{
    public string name;
    public List<UABEAPluginOption> options;
}
```

Each option represents a specific action the plugin can perform, such as importing or exporting a particular asset type.

Sources: [TexturePlugin/Program.cs:16-32](), [TextAssetPlugin/Program.cs:239-251](), [AudioClipPlugin/Program.cs:280-291](), [FontPlugin/Program.cs:239-251]()

## Plugin Options

Plugin options are implemented as classes that inherit from `UABEAPluginOption`. Each option must implement two key methods:

1. **SelectionValidForPlugin** - Determines whether the option can be applied to the selected assets
2. **ExecutePlugin** - Performs the action on the selected assets

```mermaid
flowchart TD
    subgraph "Option Registration"
        A["Plugin.Init()"] --> B["Create PluginInfo"]
        B --> C["Add UABEAPluginOption instances"]
        C --> D["Return PluginInfo"]
    end
    
    subgraph "Option Execution"
        E["User selects assets"] --> F["Check each option with SelectionValidForPlugin()"]
        F --> G["Display valid options to user"]
        G --> H["User selects option"]
        H --> I["Call ExecutePlugin() on selected option"]
        I --> J["Option performs import/export/edit"]
        J --> K["Changes returned to AssetWorkspace"]
    end
```

Sources: [TexturePlugin/Program.cs:20-31](), [TextAssetPlugin/Program.cs:27-131](), [TextAssetPlugin/Program.cs:134-236](), [AudioClipPlugin/Program.cs:30-277](), [FontPlugin/Program.cs:39-133](), [FontPlugin/Program.cs:136-236]()

### Option Selection Validation

The `SelectionValidForPlugin` method determines whether an option is valid for the current selection. It takes the following parameters:

- `AssetsManager` - The assets manager instance
- `UABEAPluginAction` - The action being performed (Import, Export, etc.)
- `List<AssetContainer>` - The list of selected assets
- `out string name` - The display name of the option

Example from TextAssetPlugin:

```csharp
public bool SelectionValidForPlugin(AssetsManager am, UABEAPluginAction action, 
    List<AssetContainer> selection, out string name)
{
    name = "Export .txt";

    if (action != UABEAPluginAction.Export)
        return false;

    foreach (AssetContainer cont in selection)
    {
        if (cont.ClassId != (int)AssetClassID.TextAsset)
            return false;
    }
    return true;
}
```

Sources: [TextAssetPlugin/Program.cs:136-149](), [AudioClipPlugin/Program.cs:32-45](), [FontPlugin/Program.cs:138-151]()

### Option Execution

The `ExecutePlugin` method performs the actual work of the plugin option. It typically:

1. Handles both single and batch operations
2. Opens file dialogs for import/export
3. Reads or writes asset data
4. Updates the AssetWorkspace with any changes

Example structure from TextAssetPlugin:

```csharp
public async Task<bool> ExecutePlugin(Window win, AssetWorkspace workspace, 
    List<AssetContainer> selection)
{
    if (selection.Count > 1)
        return await BatchExport(win, workspace, selection);
    else
        return await SingleExport(win, workspace, selection);
}
```

Sources: [TextAssetPlugin/Program.cs:151-157](), [AudioClipPlugin/Program.cs:47-53](), [FontPlugin/Program.cs:153-159]()

## Built-in Plugins

UABEA includes several built-in plugins for common asset types:

| Plugin | Asset Type | Functionality |
|--------|------------|---------------|
| TexturePlugin | Texture2D | Import, Export, Edit textures |
| TextAssetPlugin | TextAsset | Import, Export text files |
| AudioClipPlugin | AudioClip | Export audio files |
| FontPlugin | Font | Import, Export font files |

### TexturePlugin

The TexturePlugin provides functionality for importing, exporting, and editing texture assets. It handles various texture formats and includes specialized code for Switch texture swizzling/deswizzling.

```mermaid
flowchart TD
    subgraph "TexturePlugin Structure"
        TP["TexturePlugin"] --> TPI["ImportTextureOption"]
        TP --> TPE["ExportTextureOption"]
        TP --> TPD["EditTextureOption"]
        
        TPI --> TIE["TextureImportExport"]
        TPE --> TIE
        
        TIE --> TED["TextureEncoderDecoder"]
        TIE --> TSD["Texture2DSwitchDeswizzler"]
    end
```

Sources: [TexturePlugin/Program.cs:16-32](), [TexturePlugin/TextureImportExport.cs:1-173](), [TexturePlugin/Texture2DSwitchDeswizzler.cs:1-196]()

### TextAssetPlugin

The TextAssetPlugin handles importing and exporting text-based assets. It provides batch operations and detects container-specific extensions.

```mermaid
flowchart TD
    subgraph "TextAssetPlugin Structure"
        TAP["TextAssetPlugin"] --> TAI["ImportTextAssetOption"]
        TAP --> TAE["ExportTextAssetOption"]
        
        TAI --> TAH["TextAssetHelper"]
        TAE --> TAH
    end
```

Sources: [TextAssetPlugin/Program.cs:11-252]()

### AudioClipPlugin

The AudioClipPlugin provides functionality for exporting audio clips from Unity assets. It handles different audio formats and uses the Fmod5Sharp library for processing.

Sources: [AudioClipPlugin/Program.cs:14-292]()

### FontPlugin

The FontPlugin enables importing and exporting font assets. It supports TTF and OTF formats.

Sources: [FontPlugin/Program.cs:12-252]()

## Deployment and Integration

Plugins are deployed to the `plugins` directory in the UABEA application folder. The build system automatically copies plugins to this directory during build and publish operations.

```mermaid
flowchart LR
    subgraph "Plugin Deployment"
        Build["Build Plugin"] --> Copy["Copy to plugins/ directory"]
        Copy --> Load["UABEA loads on startup"]
    end
```

Sources: [UABEAvalonia/UABEAvalonia.csproj:79-93](), [TexturePlugin/TexturePlugin.csproj:99-128](), [TextAssetPlugin/TextAssetPlugin.csproj:31-48]()

The project build process includes targets that handle plugin deployment:

1. `UABEAAfterBuild` - Creates the `plugins` directory and copies plugins during development builds
2. `UABEAAfterPublish` - Creates the `plugins` directory and copies plugins during publishing
3. `CopyLibrariesBuild` and `CopyLibrariesPublish` - Plugin-specific targets that copy the plugin DLLs

## Creating Custom Plugins

To create a custom plugin for UABEA:

1. Create a new .NET library project
2. Reference the UABEA project and required libraries
3. Implement the `UABEAPlugin` interface
4. Create one or more classes that inherit from `UABEAPluginOption`
5. Return these options from the `Init()` method
6. Build and copy the DLL to the `plugins` directory

### Example Plugin Structure

```csharp
public class MyPlugin : UABEAPlugin
{
    public PluginInfo Init()
    {
        PluginInfo info = new PluginInfo()
        {
            name = "My Custom Plugin",
            options = new List<UABEAPluginOption>
            {
                new MyImportOption(),
                new MyExportOption()
            }
        };
        return info;
    }
}

public class MyImportOption : UABEAPluginOption
{
    public bool SelectionValidForPlugin(AssetsManager am, UABEAPluginAction action, 
        List<AssetContainer> selection, out string name)
    {
        name = "Import My Asset";
        // Implementation
    }
    
    public async Task<bool> ExecutePlugin(Window win, AssetWorkspace workspace, 
        List<AssetContainer> selection)
    {
        // Implementation
    }
}
```

For more details on the architecture of UABEA and how the plugin system fits into the larger application structure, see [Architecture](#2).

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TextAssetPlugin/TextAssetPlugin.csproj](TextAssetPlugin/TextAssetPlugin.csproj)
- [TexturePlugin/TexturePlugin.csproj](TexturePlugin/TexturePlugin.csproj)
- [TexturePluginPreview/TexturePluginPreview.csproj](TexturePluginPreview/TexturePluginPreview.csproj)
- [UABEAvalonia/Forms/GameObjectViewWindow.axaml.cs](UABEAvalonia/Forms/GameObjectViewWindow.axaml.cs)
- [UABEAvalonia/Forms/PluginWindow.axaml](UABEAvalonia/Forms/PluginWindow.axaml)
- [UABEAvalonia/UABEAvalonia.csproj](UABEAvalonia/UABEAvalonia.csproj)

</details>



The UABEA (Unity Asset Bundle Extractor Avalonia) plugin architecture enables extensible functionality for handling different types of Unity assets. This document explains how plugins are loaded, their interface implementation, and integration with the main application. For details about specific plugins like texture handling, see [Texture Plugin](#5.2).

## Overview

The plugin system allows UABEA to support various asset types through modular components that can be loaded dynamically. Plugins implement a common interface to provide import, export, and manipulation capabilities for specific asset types such as textures, text assets, audio clips, and fonts.

```mermaid
graph TD
    subgraph "UABEAvalonia Host Application"
        PluginLoader["Plugin Loader"]
        PluginInterface["UABEAPlugin Interface"]
        AssetWorkspace["Asset Workspace"]
        InfoWindow["Info Window"]
    end
    
    subgraph "Plugin Implementations"
        TexturePlugin["TexturePlugin"]
        TextAssetPlugin["TextAssetPlugin"]
        AudioClipPlugin["AudioClipPlugin"]
        FontPlugin["FontPlugin"]
    end
    
    PluginLoader -->|"loads at runtime"| TexturePlugin
    PluginLoader -->|"loads at runtime"| TextAssetPlugin
    PluginLoader -->|"loads at runtime"| AudioClipPlugin
    PluginLoader -->|"loads at runtime"| FontPlugin
    
    TexturePlugin -.->|"implements"| PluginInterface
    TextAssetPlugin -.->|"implements"| PluginInterface
    AudioClipPlugin -.->|"implements"| PluginInterface
    FontPlugin -.->|"implements"| PluginInterface
    
    InfoWindow -->|"provides asset data to"| PluginInterface
    PluginInterface -->|"modifies"| AssetWorkspace
```

Sources: [UABEAvalonia/UABEAvalonia.csproj:84-85](), [TexturePlugin/TexturePlugin.csproj:110-112](), [TextAssetPlugin/TextAssetPlugin.csproj:36-38]()

## Plugin Loading Mechanism

UABEA loads plugins from the `plugins` directory in the application's root folder. This directory is created during the build process as specified in the project files.

```mermaid
sequenceDiagram
    participant App as "UABEAvalonia"
    participant Loader as "Plugin Loader"
    participant FS as "File System"
    participant Plugin as "Plugin DLL"
    
    App->>Loader: Initialize
    Loader->>FS: Scan plugins directory
    FS-->>Loader: List of plugin DLLs
    loop For each plugin DLL
        Loader->>Plugin: Load assembly
        Loader->>Plugin: Find types implementing UABEAPlugin
        Loader->>Plugin: Create instance
        Plugin-->>Loader: Plugin instance
        Loader->>Plugin: Initialize plugin
    end
    Loader-->>App: Loaded plugins
```

Sources: [UABEAvalonia/UABEAvalonia.csproj:84-85](), [UABEAvalonia/UABEAvalonia.csproj:92]()

## Plugin Interface

All plugins must implement the `UABEAPlugin` interface, which defines the contract between the main application and plugin extensions.

```mermaid
classDiagram
    class UABEAPlugin {
        <<interface>>
        +string Name
        +void Initialize()
        +bool IsAccessory()
        +List~PluginOption~ GetPluginOptions(AssetContainer container, AssetsManager am)
    }
    
    class PluginOption {
        +string Name
        +Action Execute
        +bool IsVisible(AssetContainer container)
    }
    
    class AssetContainer {
        +AssetsFileInstance FileInstance
        +long PathId
        +int ClassId
        +string ClassName
    }
    
    UABEAPlugin -- PluginOption : returns
    PluginOption -- AssetContainer : operates on
```

Sources: [TexturePlugin/TexturePlugin.csproj:24](), [TextAssetPlugin/TextAssetPlugin.csproj:18]()

## Plugin Registration and Option Handling

Plugins register options that appear in the context menu when users select assets in the Info Window. These options provide actions such as import, export, or edit functionality specific to certain asset types.

```mermaid
graph TD
    subgraph "Plugin Option Registration Flow"
        InfoWindow["Info Window"]
        AssetSelection["Asset Selection"]
        UABEAPlugin["UABEAPlugin Interface"]
        PluginOptions["Plugin Options"]
        ContextMenu["Context Menu"]
        OptionExecution["Option Execution"]
    end
    
    InfoWindow -->|"1. user selects"| AssetSelection
    AssetSelection -->|"2. provides container to"| UABEAPlugin
    UABEAPlugin -->|"3. returns"| PluginOptions
    PluginOptions -->|"4. displayed in"| ContextMenu
    ContextMenu -->|"5. user selects"| OptionExecution
    OptionExecution -->|"6. modifies"| AssetSelection
```

Sources: [UABEAvalonia/Forms/PluginWindow.axaml:11-22](), [UABEAvalonia/Forms/GameObjectViewWindow.axaml.cs:87-94]()

## Standard Plugin Types

UABEA includes several built-in plugins, each responsible for handling specific asset types:

| Plugin | Primary Asset Types | Key Functionality |
|--------|---------------------|------------------|
| TexturePlugin | Texture2D, Sprite | Import/export images, texture format conversion |
| TextAssetPlugin | TextAsset | Import/export text files |
| AudioClipPlugin | AudioClip | Export audio files |
| FontPlugin | Font | Import/export font assets |

Sources: [TexturePlugin/TexturePlugin.csproj:110-112](), [TextAssetPlugin/TextAssetPlugin.csproj:36-38]()

## Building and Deploying Plugins

Plugins are built as separate projects and automatically deployed to the main application's plugins directory during the build process through MSBuild targets.

```mermaid
flowchart TD
    subgraph "Plugin Development"
        PluginProject["Plugin Project"]
        BuildProcess["Build Process"]
        PluginDLL["Plugin DLL"]
    end
    
    subgraph "Deployment"
        CopyTarget["MSBuild Copy Target"]
        PluginsDir["plugins Directory"]
        UABEAApplication["UABEA Application"]
    end
    
    PluginProject -->|"compiles to"| BuildProcess
    BuildProcess -->|"generates"| PluginDLL
    PluginDLL -->|"copied by"| CopyTarget
    CopyTarget -->|"places in"| PluginsDir
    PluginsDir -->|"loaded by"| UABEAApplication
```

Sources: [UABEAvalonia/UABEAvalonia.csproj:79-93](), [TexturePlugin/TexturePlugin.csproj:98-112](), [TextAssetPlugin/TextAssetPlugin.csproj:30-48]()

## Plugin Implementation Example: Texture Plugin

The Texture Plugin demonstrates a comprehensive implementation of the plugin architecture, including native library integration for texture processing.

```mermaid
graph TD
    subgraph "Texture Plugin Implementation"
        TPlugin["TexturePlugin Class"]
        ImportOption["Import Texture Option"]
        ExportOption["Export Texture Option"]
        AssetsTools["AssetsTools.NET.Texture"]
    end
    
    subgraph "Native Components"
        TexToolWrap["TexToolWrap"]
        PVRTexLib["PVRTexLib"]
        ISPC["ISPC Texture Compressor"]
        Crnlib["Crunch Library"]
    end
    
    TPlugin -->|"registers"| ImportOption
    TPlugin -->|"registers"| ExportOption
    ImportOption -->|"uses"| AssetsTools
    ExportOption -->|"uses"| AssetsTools
    AssetsTools -->|"calls"| TexToolWrap
    TexToolWrap -->|"uses"| PVRTexLib
    TexToolWrap -->|"uses"| ISPC
    TexToolWrap -->|"uses"| Crnlib
```

Sources: [TexturePlugin/TexturePlugin.csproj:23-33](), [TexturePlugin/TexturePlugin.csproj:67-76]()

## Plugin Window Interface

UABEA provides a dedicated Plugin Window that displays available plugin options for a selected asset.

```mermaid
graph LR
    subgraph "Plugin Window UI"
        PluginWindow["Plugin Window"]
        ListBox["Plugin List Box"]
        OkButton["OK Button"]
        CancelButton["Cancel Button"]
    end
    
    subgraph "Plugin System"
        PluginOptions["Plugin Options"]
        SelectedAsset["Selected Asset"]
        OptionExecution["Option Execution"]
    end
    
    SelectedAsset -->|"filters available"| PluginOptions
    PluginOptions -->|"displayed in"| ListBox
    ListBox -->|"item selected"| OptionExecution
    OkButton -->|"confirms"| OptionExecution
    CancelButton -->|"cancels"| PluginWindow
```

Sources: [UABEAvalonia/Forms/PluginWindow.axaml:1-22]()

## Creating Custom Plugins

To create a custom plugin for UABEA:

1. Create a new .NET class library project
2. Reference the UABEAvalonia project
3. Implement the UABEAPlugin interface
4. Register options for specific asset types
5. Build and copy the resulting DLL to the plugins directory

Example project structure for a custom plugin:

```
CustomPlugin/
  ├── CustomPlugin.csproj        # Reference UABEAvalonia and required libraries
  ├── CustomPlugin.cs            # Main plugin class implementing UABEAPlugin
  ├── ImportOption.cs            # Import functionality implementation
  └── ExportOption.cs            # Export functionality implementation
```

Sources: [TexturePlugin/TexturePlugin.csproj:1-33](), [TextAssetPlugin/TextAssetPlugin.csproj:1-26]()

## Conclusion

The plugin architecture in UABEA provides a flexible and extensible framework for handling various Unity asset types. By implementing the UABEAPlugin interface, developers can create custom plugins that integrate seamlessly with the main application to provide specialized functionality for specific asset types.

---

# Page: Texture Plugin

# Texture Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TexToolWrap/Makefile](TexToolWrap/Makefile)
- [TexToolWrap/TexToolWrap.vcxproj](TexToolWrap/TexToolWrap.vcxproj)
- [TexToolWrap/textoolwrap.cpp](TexToolWrap/textoolwrap.cpp)
- [TexturePlugin/EditDialog.axaml.cs](TexturePlugin/EditDialog.axaml.cs)
- [TexturePlugin/ExportTextureOption.cs](TexturePlugin/ExportTextureOption.cs)
- [TexturePlugin/ImportTextureOption.cs](TexturePlugin/ImportTextureOption.cs)
- [TexturePlugin/PInvoke.cs](TexturePlugin/PInvoke.cs)
- [TexturePlugin/Program.cs](TexturePlugin/Program.cs)
- [TexturePlugin/Texture2DSwitchDeswizzler.cs](TexturePlugin/Texture2DSwitchDeswizzler.cs)
- [TexturePlugin/TextureEncoderDecoder.cs](TexturePlugin/TextureEncoderDecoder.cs)
- [TexturePlugin/TextureImportExport.cs](TexturePlugin/TextureImportExport.cs)

</details>



## Purpose and Overview

The Texture Plugin for UABEA (Unity Asset Bundle Extractor Avalonia) provides functionality for importing, exporting, and editing Unity texture assets. It handles various texture formats used by Unity, including platform-specific formats, and supports conversion between these formats and standard image formats like PNG and TGA.

This plugin serves as a bridge between Unity's proprietary texture formats and common image formats, enabling users to extract textures from Unity games for analysis or modification, and to import modified textures back into Unity asset bundles.

For more general information about the plugin architecture, see [Plugin Architecture](#5.1).

Sources: [TexturePlugin/Program.cs:16-32]()

## Architecture and Components

The Texture Plugin consists of several key components that work together to provide texture manipulation capabilities. These components include the core plugin class, import/export/edit options, texture processing utilities, and native library wrappers.

```mermaid
flowchart TB
    subgraph "TexturePlugin Main Components"
        TexturePlugin["TexturePlugin<br>(Main Plugin Class)"]
        ImportOption["ImportTextureOption<br>(Import Processing)"]
        ExportOption["ExportTextureOption<br>(Export Processing)"]
        EditOption["EditTextureOption<br>(Edit Processing)"]
        
        TextureImportExport["TextureImportExport<br>(High-level Import/Export)"]
        TextureEncoderDecoder["TextureEncoderDecoder<br>(Format Conversion)"]
        SwitchDeswizzler["Texture2DSwitchDeswizzler<br>(Switch-specific Processing)"]
    end
    
    subgraph "Native Components"
        PInvoke["PInvoke<br>(Native Method Declarations)"]
        TexToolWrap["TexToolWrap<br>(C++ Native Library)"]
        
        PVRTexLib["PVRTexLib<br>(PowerVR Texture Library)"]
        ISPC["ISPC<br>(Texture Compressor)"]
        Crunch["Crunch<br>(Compression Library)"]
    end
    
    TexturePlugin --> ImportOption
    TexturePlugin --> ExportOption
    TexturePlugin --> EditOption
    
    ImportOption --> TextureImportExport
    ExportOption --> TextureImportExport
    EditOption --> TextureImportExport
    
    TextureImportExport --> TextureEncoderDecoder
    TextureImportExport --> SwitchDeswizzler
    
    TextureEncoderDecoder --> PInvoke
    SwitchDeswizzler --> TextureEncoderDecoder
    
    PInvoke --> TexToolWrap
    TexToolWrap --> PVRTexLib
    TexToolWrap --> ISPC
    TexToolWrap --> Crunch
```

Sources: [TexturePlugin/Program.cs:16-32](), [TexturePlugin/TextureImportExport.cs:10-172](), [TexturePlugin/TextureEncoderDecoder.cs:9-557](), [TexturePlugin/Texture2DSwitchDeswizzler.cs:10-195](), [TexturePlugin/PInvoke.cs:10-30](), [TexToolWrap/textoolwrap.cpp:1-334]()

## Plugin Initialization and Options

The Texture Plugin initializes by registering three main options in the UABEA plugin system:

1. **Import Texture Option**: Allows importing external image files into Unity texture assets
2. **Export Texture Option**: Enables extracting Unity texture assets as standard image files
3. **Edit Texture Option**: Provides a UI for editing texture properties and content

```mermaid
sequenceDiagram
    participant UABEAvalonia as "UABEA Main Application"
    participant TexturePlugin as "TexturePlugin"
    participant Options as "Plugin Options"
    participant Handlers as "Import/Export/Edit Handlers"
    
    UABEAvalonia->>TexturePlugin: Load plugin
    TexturePlugin->>TexturePlugin: Init()
    TexturePlugin->>Options: Create ImportTextureOption
    TexturePlugin->>Options: Create ExportTextureOption
    TexturePlugin->>Options: Create EditTextureOption
    TexturePlugin->>UABEAvalonia: Return PluginInfo with options
    
    UABEAvalonia->>Options: User selects option
    Options->>Handlers: Execute selected handler
    Handlers->>UABEAvalonia: Return result
```

Sources: [TexturePlugin/Program.cs:16-32]()

## Texture Format Support

The plugin supports a wide range of Unity texture formats through various encoding and decoding libraries:

### Format Support Matrix

| Format Category | Examples | Decoder | Encoder |
|-----------------|----------|---------|---------|
| Basic Formats | RGBA32, ARGB32, RGB24 | PVRTexLib | PVRTexLib |
| Compressed DXT | DXT1, DXT5 | AssetRipper.TextureDecoder | ISPC |
| Compressed BC | BC4, BC5, BC6H, BC7 | AssetRipper.TextureDecoder | ISPC |
| ETC/ETC2 | ETC_RGB4, ETC2_RGBA8 | PVRTexLib | PVRTexLib |
| ASTC | ASTC_RGB_4x4, ASTC_RGBA_4x4 | PVRTexLib | PVRTexLib |
| PVRTC | PVRTC_RGB2, PVRTC_RGBA4 | PVRTexLib | PVRTexLib |
| Crunch | DXT1Crunched, DXT5Crunched, ETC_RGB4Crunched | Crunch | Crunch |
| Platform-specific | Switch swizzled formats | Custom + Base decoders | Custom + Base encoders |

Sources: [TexturePlugin/TextureEncoderDecoder.cs:339-436](), [TexturePlugin/TextureEncoderDecoder.cs:438-517]()

## Texture Import Process

The texture import process converts standard image formats (PNG, TGA) into Unity's texture formats, handling platform-specific requirements and features like mipmaps.

```mermaid
flowchart TD
    Start["User Selects Image File"] --> CheckPlatform{"Platform-specific?"}
    
    CheckPlatform -->|"Yes (e.g., Switch)"| PlatformImport["Platform-specific Import<br>(e.g., Switch Swizzling)"]
    CheckPlatform -->|"No"| StandardImport["Standard Import"]
    
    PlatformImport --> SelectEncoder["Select Appropriate Encoder"]
    StandardImport --> MipmapCheck{"Mipmaps Needed?"}
    
    MipmapCheck -->|"Yes"| GenerateMips["Generate Mipmaps"]
    MipmapCheck -->|"No"| SelectEncoder
    
    GenerateMips --> SelectEncoder
    
    SelectEncoder --> EncoderType{"Encoder Type"}
    
    EncoderType -->|"PVRTexLib"| PVREncode["Encode with PVRTexLib<br>(ASTC, ETC, etc.)"]
    EncoderType -->|"ISPC"| ISPCEncode["Encode with ISPC<br>(DXT/BC formats)"]
    EncoderType -->|"Crunch"| CrunchEncode["Encode with Crunch<br>(Crunch formats)"]
    
    PVREncode --> UpdateAsset["Update Asset Fields"]
    ISPCEncode --> UpdateAsset
    CrunchEncode --> UpdateAsset
    
    UpdateAsset --> End["Complete"]
```

Key processing steps:

1. **Platform detection**: Special handling for platforms like Nintendo Switch
2. **Mipmap generation**: Creating downscaled versions if required
3. **Format encoding**: Using the appropriate library for the target texture format
4. **Asset field updates**: Setting necessary Unity asset properties

Sources: [TexturePlugin/ImportTextureOption.cs:36-148](), [TexturePlugin/TextureImportExport.cs:12-45](), [TexturePlugin/TextureEncoderDecoder.cs:438-556]()

## Texture Export Process

The export process extracts texture data from Unity assets and converts it to standard image formats:

```mermaid
flowchart TD
    Start["User Selects Texture Asset"] --> CheckResSData{"Resource Stream Data?"}
    
    CheckResSData -->|"Yes"| LoadResSData["Load External ResourceStream Data"]
    CheckResSData -->|"No"| ExtractData["Extract Embedded Texture Data"]
    
    LoadResSData --> CheckPlatform{"Platform-specific?"}
    ExtractData --> CheckPlatform
    
    CheckPlatform -->|"Yes (e.g., Switch)"| PlatformExport["Platform-specific Export<br>(e.g., Switch Deswizzling)"]
    CheckPlatform -->|"No"| StandardExport["Standard Export Process"]
    
    PlatformExport --> SelectDecoder["Select Appropriate Decoder"]
    StandardExport --> SelectDecoder
    
    SelectDecoder --> DecoderType{"Decoder Type"}
    
    DecoderType -->|"Crunch"| CrunchDecode["Decode with Crunch<br>then secondary format"]
    DecoderType -->|"PVRTexLib"| PVRDecode["Decode with PVRTexLib"]
    DecoderType -->|"AssetRipper"| ARDecode["Decode with AssetRipper.TextureDecoder"]
    
    CrunchDecode --> ConvertRGBA["Convert to RGBA"]
    PVRDecode --> ConvertRGBA
    ARDecode --> ConvertRGBA
    
    ConvertRGBA --> SaveImage["Save to PNG/TGA"]
    SaveImage --> End["Complete"]
```

Key processing steps:

1. **Resource stream handling**: Loading external data if needed
2. **Platform-specific processing**: Deswizzling for platforms like Nintendo Switch
3. **Format decoding**: Using the appropriate library based on the texture format
4. **Image saving**: Writing the processed data to a standard image format

Sources: [TexturePlugin/ExportTextureOption.cs:36-184](), [TexturePlugin/TextureImportExport.cs:79-156](), [TexturePlugin/TextureEncoderDecoder.cs:339-436]()

## Native Library Integration

The plugin uses several native libraries for texture processing, accessed through a C++ wrapper (TexToolWrap) and P/Invoke:

```mermaid
flowchart LR
    subgraph "C# Code"
        TextureEncoderDecoder["TextureEncoderDecoder"]
        PInvoke["PInvoke<br>(P/Invoke Declarations)"]
    end
    
    subgraph "Native Libraries"
        TexToolWrap["TexToolWrap<br>(C++ Wrapper)"]
        
        subgraph "Third-party Libraries"
            PVRTexLib["PVRTexLib<br>(PowerVR Texture)"]
            ISPC["ISPC Texture Compressor"]
            Crunch["Crunch Library"]
        end
    end
    
    TextureEncoderDecoder -->|"Calls"| PInvoke
    PInvoke -->|"Marshals calls to"| TexToolWrap
    TexToolWrap -->|"Wraps"| PVRTexLib
    TexToolWrap -->|"Wraps"| ISPC
    TexToolWrap -->|"Wraps"| Crunch
```

### Library Functions

| Library | Primary Purpose | Formats Handled |
|---------|----------------|-----------------|
| PVRTexLib | General texture processing, mobile formats | PVRTC, ETC, ASTC, basic formats |
| ISPC | High-performance texture compression | DXT1, DXT5, BC4-BC7 |
| Crunch | Unity's Crunch compression | DXT1Crunched, DXT5Crunched, ETC_RGB4Crunched |

Sources: [TexturePlugin/PInvoke.cs:10-30](), [TexToolWrap/textoolwrap.cpp:130-244](), [TexToolWrap/textoolwrap.cpp:174-214](), [TexToolWrap/textoolwrap.cpp:248-324]()

## Platform-Specific Processing

### Nintendo Switch Texture Swizzling

Nintendo Switch textures use a special swizzled layout where pixels are rearranged in memory for more efficient GPU access. The plugin includes special handling for these formats:

```mermaid
flowchart TD
    subgraph "Switch Texture Processing"
        direction TB
        Image["Original Image"] --> PaddingCalc["Calculate Padding Requirements"]
        PaddingCalc --> GobCalc["Calculate GOBs per Block"]
        GobCalc --> BlockSizeGet["Get Block Size for Format"]
        BlockSizeGet --> SwizzleProcess["Swizzle/Deswizzle Process"]
        SwizzleProcess --> Finalizing["Finalize Image Data"]
    end
    
    subgraph "Switch GOB Structure"
        direction TB
        Explanation["GOB: Graphics Object Block<br>Special memory layout used by<br>Nintendo Switch GPU"]
        GobStructure["4x8 blocks arranged in<br>specific pattern"]
    end
```

The swizzling process reorganizes pixel data according to the Nintendo Switch's Graphics Object Block (GOB) structure, which arranges blocks in a specific pattern for more efficient memory access patterns on the GPU.

Sources: [TexturePlugin/Texture2DSwitchDeswizzler.cs:10-195](), [TexturePlugin/TextureImportExport.cs:47-77](), [TexturePlugin/TextureImportExport.cs:112-141]()

## Texture Editing

The plugin provides a dialog for editing texture properties, allowing users to modify various aspects of a texture:

### Editable Properties

| Property Category | Properties |
|------------------|------------|
| Basic | Name, Format, Width, Height |
| Mipmaps | Enable/Disable, Count |
| Rendering | Filter Mode, Anisotropic Filtering |
| Wrapping | U & V Wrap Modes |
| Color Space | Gamma vs Linear |
| Other | Read/Write Enabled, Lightmap Format |

The editing process enables users to:
1. Load a new image to replace the texture content
2. Modify texture metadata and properties
3. Preview changes before saving
4. Encode the modified texture in the appropriate format

Sources: [TexturePlugin/EditDialog.axaml.cs:17-257]()

## Batch Processing

Both texture import and export support batch operations, allowing users to process multiple textures at once:

### Batch Export
- Extract multiple textures to a specified directory
- Apply consistent naming conventions
- Handle errors gracefully with detailed reporting

### Batch Import
- Import multiple images into texture assets
- Match images with assets using naming patterns
- Apply consistent format settings

Sources: [TexturePlugin/ExportTextureOption.cs:44-121](), [TexturePlugin/ImportTextureOption.cs:36-148]()

## Integration with UABEA

The Texture Plugin integrates with the main UABEA application through the plugin interface, providing options that appear in the asset context menu:

```mermaid
sequenceDiagram
    participant User
    participant UABEA as "UABEA Main Window"
    participant AssetView as "Asset View"
    participant PluginSys as "Plugin System"
    participant TexPlugin as "Texture Plugin"
    participant Dialog as "Import/Export/Edit Dialog"
    
    User->>UABEA: Open Asset Bundle
    UABEA->>AssetView: Show Assets
    User->>AssetView: Right-click Texture Asset
    AssetView->>PluginSys: Get Context Menu Options
    PluginSys->>TexPlugin: Query Valid Options
    TexPlugin-->>PluginSys: Return Available Options
    PluginSys-->>AssetView: Display Menu with Options
    User->>AssetView: Select Plugin Option
    AssetView->>TexPlugin: Execute Selected Option
    TexPlugin->>Dialog: Open Appropriate Dialog
    User->>Dialog: Configure Operation
    Dialog->>TexPlugin: Process Texture
    TexPlugin-->>UABEA: Update Asset Data
    UABEA-->>User: Confirm Operation Complete
```

Sources: [TexturePlugin/Program.cs:16-32](), [TexturePlugin/ImportTextureOption.cs:18-33](), [TexturePlugin/ExportTextureOption.cs:18-34]()

---

# Page: Text and Audio Plugins

# Text and Audio Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AudioClipPlugin/Program.cs](AudioClipPlugin/Program.cs)
- [FontPlugin/Program.cs](FontPlugin/Program.cs)
- [TextAssetPlugin/Program.cs](TextAssetPlugin/Program.cs)

</details>



## Overview

This page documents the plugins that handle text assets, audio clips, and fonts in UABEA (Unity Asset Bundle Extractor Avalonia). These plugins extend the core functionality of UABEA, allowing users to import and export common asset formats found in Unity games. For information about texture handling, see [Texture Plugin](#5.2).

## Plugin Architecture

The text, audio, and font plugins follow the standard plugin architecture of UABEA, implementing the UABEAPlugin interface and registering various import/export options.

```mermaid
classDiagram
    class UABEAPlugin {
        <<interface>>
        +PluginInfo Init()
    }
    
    class PluginInfo {
        +string name
        +List~UABEAPluginOption~ options
    }
    
    class UABEAPluginOption {
        <<interface>>
        +bool SelectionValidForPlugin(AssetsManager, UABEAPluginAction, List~AssetContainer~, out string)
        +Task~bool~ ExecutePlugin(Window, AssetWorkspace, List~AssetContainer~)
    }
    
    class TextAssetPlugin {
        +PluginInfo Init()
    }
    
    class ImportTextAssetOption {
        +bool SelectionValidForPlugin()
        +Task~bool~ ExecutePlugin()
        -Task~bool~ BatchImport()
        -Task~bool~ SingleImport()
    }
    
    class ExportTextAssetOption {
        +bool SelectionValidForPlugin()
        +Task~bool~ ExecutePlugin()
        -Task~bool~ BatchExport()
        -Task~bool~ SingleExport()
    }
    
    class AudioClipPlugin {
        +PluginInfo Init()
    }
    
    class ExportAudioClipOption {
        +bool SelectionValidForPlugin()
        +Task~bool~ ExecutePlugin()
        -Task~bool~ BatchExport()
        -Task~bool~ SingleExport()
        -bool GetAudioBytes()
        -void FixWAV()
        -string GetExtension()
    }
    
    class FontPlugin {
        +PluginInfo Init()
    }
    
    class ImportFontOption {
        +bool SelectionValidForPlugin()
        +Task~bool~ ExecutePlugin()
        -Task~bool~ BatchImport()
        -Task~bool~ SingleImport()
    }
    
    class ExportFontOption {
        +bool SelectionValidForPlugin()
        +Task~bool~ ExecutePlugin()
        -Task~bool~ BatchExport()
        -Task~bool~ SingleExport()
    }
    
    UABEAPlugin <|-- TextAssetPlugin
    UABEAPlugin <|-- AudioClipPlugin
    UABEAPlugin <|-- FontPlugin
    
    TextAssetPlugin --> ImportTextAssetOption
    TextAssetPlugin --> ExportTextAssetOption
    
    AudioClipPlugin --> ExportAudioClipOption
    
    FontPlugin --> ImportFontOption
    FontPlugin --> ExportFontOption
    
    UABEAPluginOption <|-- ImportTextAssetOption
    UABEAPluginOption <|-- ExportTextAssetOption
    UABEAPluginOption <|-- ExportAudioClipOption
    UABEAPluginOption <|-- ImportFontOption
    UABEAPluginOption <|-- ExportFontOption
    
    TextAssetPlugin ..> PluginInfo
    AudioClipPlugin ..> PluginInfo
    FontPlugin ..> PluginInfo
    PluginInfo o-- UABEAPluginOption
```

Sources: [TextAssetPlugin/Program.cs:27-250](), [AudioClipPlugin/Program.cs:30-290](), [FontPlugin/Program.cs:39-250]()

## Plugin Types and Capabilities

The following table compares the capabilities of each plugin:

| Plugin Type | Asset Class ID | Import Support | Export Support | Supported Formats |
|-------------|---------------|----------------|----------------|-------------------|
| TextAsset | `AssetClassID.TextAsset` | ✓ | ✓ | .txt and other text formats |
| AudioClip | `AssetClassID.AudioClip` | ✗ | ✓ | .wav, .ogg, .mp3, .aac, etc. |
| Font | `AssetClassID.Font` | ✓ | ✓ | .ttf, .otf |

Sources: [TextAssetPlugin/Program.cs:27-250](), [AudioClipPlugin/Program.cs:30-290](), [FontPlugin/Program.cs:39-250]()

## TextAsset Plugin

The TextAsset plugin handles text files within Unity, enabling import and export operations for `.txt` files and other text-based formats.

### TextAsset Plugin Components

```mermaid
flowchart TD
    subgraph "TextAssetPlugin"
        TextAssetPlugin["TextAssetPlugin"]
        TextAssetHelper["TextAssetHelper"]
        ImportTextAssetOption["ImportTextAssetOption"]
        ExportTextAssetOption["ExportTextAssetOption"]
    end
    
    TextAssetPlugin -->|"creates"| ImportTextAssetOption
    TextAssetPlugin -->|"creates"| ExportTextAssetOption
    
    ImportTextAssetOption -->|"uses"| TextAssetHelper
    ExportTextAssetOption -->|"uses"| TextAssetHelper
    
    subgraph "Unity Assets"
        TextAsset["Text Asset (m_Script)"]
    end
    
    ImportTextAssetOption -->|"modifies"| TextAsset
    ExportTextAssetOption -->|"reads"| TextAsset
    
    subgraph "File System"
        TextFiles["Text Files (.txt, etc)"]
    end
    
    ImportTextAssetOption -->|"reads from"| TextFiles
    ExportTextAssetOption -->|"writes to"| TextFiles
```

Sources: [TextAssetPlugin/Program.cs:13-252]()

### TextAsset Import Workflow

The import process includes:

1. User selects TextAsset(s) and triggers import
2. Validates that selections are TextAssets
3. Opens a file or folder picker dialog
4. Reads the text file content as byte array
5. Updates the `m_Script` field of the TextAsset
6. Creates a replacer to update the asset in the workspace

For batch operations, the plugin shows an import batch dialog to match files with assets.

Sources: [TextAssetPlugin/Program.cs:27-131]()

### TextAsset Export Workflow

The export process includes:

1. User selects TextAsset(s) and triggers export
2. Validates that selections are TextAssets
3. Opens a save file or folder picker dialog
4. Gets the asset name and byte data from `m_Script` field
5. Determines the file extension (if specified in container)
6. Writes the byte data to the file system

The plugin also handles UContainer extensions to maintain the original file format.

Sources: [TextAssetPlugin/Program.cs:134-236]()

## AudioClip Plugin

The AudioClip plugin provides functionality for exporting audio assets from Unity to standard audio formats.

### Audio Compression Formats

The plugin supports various compression formats defined in the `CompressionFormat` enum:

```
CompressionFormat.PCM → .wav
CompressionFormat.Vorbis → .ogg
CompressionFormat.ADPCM → .wav
CompressionFormat.MP3 → .mp3
CompressionFormat.VAG → .dat (proprietary)
CompressionFormat.HEVAG → .dat (proprietary)
CompressionFormat.XMA → .dat (proprietary)
CompressionFormat.AAC → .aac
CompressionFormat.GCADPCM → .wav (Nintendo ADPCM)
CompressionFormat.ATRAC9 → .dat (proprietary)
```

Sources: [AudioClipPlugin/Program.cs:16-28](), [AudioClipPlugin/Program.cs:193-209]()

### AudioClip Export Process

```mermaid
flowchart TD
    Start["User selects AudioClip(s)"] --> Validate["Validate selection"]
    Validate --> SelectFolder["Select export folder"]
    SelectFolder --> ProcessAudio["Process each AudioClip"]
    
    ProcessAudio --> GetFields["Get fields from asset:
    - m_Name
    - m_CompressionFormat
    - m_Resource.m_Source
    - m_Resource.m_Offset
    - m_Resource.m_Size"]
    
    GetFields --> GetFormat["Determine output format"]
    GetFormat --> GetData["Get audio bytes from:
    1. Parent bundle
    2. Resource file
    3. Current directory"]
    
    GetData --> ParseFSB["Parse FMOD Sound Bank"]
    ParseFSB --> ExtractSample["Extract audio sample"]
    ExtractSample --> FixWAV{"Is WAV format?"}
    
    FixWAV -->|"Yes"| ApplyFix["Fix malformed WAV data"]
    FixWAV -->|"No"| SaveFile["Save audio file"]
    ApplyFix --> SaveFile
    
    SaveFile --> End["Export complete"]
```

Sources: [AudioClipPlugin/Program.cs:30-159](), [AudioClipPlugin/Program.cs:161-191](), [AudioClipPlugin/Program.cs:211-277]()

### AudioClip Resource Location Strategy

The plugin implements a sophisticated strategy to locate audio data, looking in multiple locations:

1. Inside parent bundle (for archived assets)
2. In the original resource file path
3. In the assets file directory
4. In the current directory with the same filename

This ensures audio resources can be found regardless of file organization.

Sources: [AudioClipPlugin/Program.cs:211-277]()

## Font Plugin

The Font plugin enables import and export of font assets between Unity's font format and standard TTF/OTF font files.

### Font Plugin Components

```mermaid
flowchart TD
    subgraph "FontPlugin"
        FontPlugin["FontPlugin"]
        FontHelper["FontHelper"]
        ImportFontOption["ImportFontOption"]
        ExportFontOption["ExportFontOption"]
    end
    
    FontPlugin -->|"creates"| ImportFontOption
    FontPlugin -->|"creates"| ExportFontOption
    
    ImportFontOption -->|"uses"| FontHelper
    ExportFontOption -->|"uses"| FontHelper
    
    subgraph "Unity Assets"
        FontAsset["Font Asset (m_FontData)"]
    end
    
    ImportFontOption -->|"modifies"| FontAsset
    ExportFontOption -->|"reads"| FontAsset
    
    subgraph "File System"
        FontFiles["Font Files (.ttf, .otf)"]
    end
    
    ImportFontOption -->|"reads from"| FontFiles
    ExportFontOption -->|"writes to"| FontFiles
```

Sources: [FontPlugin/Program.cs:12-252]()

### Font Helper Utilities

The `FontHelper` class provides two key functions:

1. `GetByteArrayFont` - Prepares the asset template for accessing the font data as a byte array
2. `IsDataOtf` - Detects whether the font data is in OTF (OpenType Font) format by checking for the "OTTO" signature

These utilities ensure proper handling of different font types during import and export operations.

Sources: [FontPlugin/Program.cs:14-37]()

### Font Import/Export Process

The font plugin follows a similar workflow to the TextAsset plugin, but with specific handling for TTF and OTF formats:

1. For import:
   - Reads TTF/OTF file content as byte array
   - Updates the `m_FontData.Array` field of the Font asset
   - Creates a replacer to update the asset in the workspace

2. For export:
   - Gets font data from the `m_FontData.Array` field
   - Determines if the font is TTF or OTF
   - Writes the font data to the file system with the appropriate extension

Sources: [FontPlugin/Program.cs:39-134](), [FontPlugin/Program.cs:136-236]()

## Common Design Patterns

All three plugins share common design patterns:

1. **Plugin Initialization**: Each plugin implements the `UABEAPlugin` interface with an `Init()` method that returns plugin information and registers plugin options.

2. **Option Validation**: Each plugin option implements the `SelectionValidForPlugin()` method to validate if the selection is appropriate for the option.

3. **Single vs. Batch Operations**: All plugins support both single and batch operations with separate methods for each.

4. **File Dialog Handling**: All plugins use the `StorageProvider` to handle file and folder dialogs in a cross-platform manner.

5. **Asset Field Access**: All plugins access asset fields using the AssetsTools.NET field system, typically through the workspace's `GetBaseField()` or custom field access methods.

6. **Asset Replacement**: All plugins create replacers using `AssetsReplacerFromMemory` to update assets in the workspace.

Sources: [TextAssetPlugin/Program.cs:27-250](), [AudioClipPlugin/Program.cs:30-290](), [FontPlugin/Program.cs:39-250]()

## Usage Examples

### Exporting a Text Asset

1. Select a TextAsset in the asset list
2. Right-click and choose "Export .txt"
3. Select a save location
4. The text content is saved to the specified file

### Importing a Text Asset

1. Select a TextAsset in the asset list
2. Right-click and choose "Import .txt"
3. Select a text file
4. The text content replaces the asset's content

### Exporting an Audio Clip

1. Select an AudioClip in the asset list
2. Right-click and choose "Export audio file"
3. Select a save location
4. The audio is converted to the appropriate format and saved

### Importing/Exporting a Font

1. Select a Font in the asset list
2. Right-click and choose "Import .ttf/.otf" or "Export .ttf/.otf"
3. Select a file to import or a location to save
4. The font data is imported or exported accordingly

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/dotnet-desktop.yml](.github/workflows/dotnet-desktop.yml)
- [.github/workflows/dotnet-ubuntu.yml](.github/workflows/dotnet-ubuntu.yml)
- [AudioClipPlugin/AudioClipPlugin.csproj](AudioClipPlugin/AudioClipPlugin.csproj)
- [FontPlugin/FontPlugin.csproj](FontPlugin/FontPlugin.csproj)
- [UABEAvalonia.sln](UABEAvalonia.sln)

</details>



## Purpose and Scope

This guide is intended for developers who want to build, modify, or contribute to UABEA (Unity Asset Bundle Extractor Avalonia). It covers environment setup, building the application, plugin development, and contribution guidelines. For information about the overall architecture and design of UABEA, see [Architecture](#2).

## Project Structure

UABEA is a multi-project solution with a main application and several plugin projects. Understanding this structure is essential for development.

```mermaid
graph TD
    subgraph "Solution Structure"
        UABEAvalonia["UABEAvalonia<br>(Main Application)"]
        TexturePlugin["TexturePlugin<br>(Texture handling)"]
        TexturePluginPreview["TexturePluginPreview<br>(Texture preview)"]
        TexToolWrap["TexToolWrap<br>(C++ Texture libraries)"]
        TextAssetPlugin["TextAssetPlugin<br>(Text asset handling)"]
        AudioClipPlugin["AudioClipPlugin<br>(Audio clip handling)"]
        FontPlugin["FontPlugin<br>(Font handling)"]
    end

    UABEAvalonia --- TexturePlugin
    UABEAvalonia --- TexturePluginPreview
    UABEAvalonia --- TextAssetPlugin
    UABEAvalonia --- AudioClipPlugin
    UABEAvalonia --- FontPlugin
    TexturePlugin --- TexToolWrap
```

Sources: [UABEAvalonia.sln:6-18]()

## Development Environment Setup

### Prerequisites

To develop UABEA, you need the following tools:

- **Visual Studio 2022** or **Visual Studio Code**
- **.NET 6.0 SDK**
- **MSBuild** (included with Visual Studio)
- **C++ build tools** (for TexToolWrap project)

### Setting Up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/nesrak1/UABEA.git
   cd UABEA
   ```

2. Open the solution in Visual Studio:
   ```bash
   devenv UABEAvalonia.sln
   ```

3. Restore NuGet packages:
   - In Visual Studio: Right-click on the solution > Restore NuGet Packages
   - From command line: `dotnet restore`

## Building UABEA

UABEA can be built for different platforms, with Windows providing the most complete feature set due to native C++ components.

### Building for Windows

Build the solution with all components, including the native TexToolWrap library:

```bash
msbuild UABEAvalonia.sln /restore /p:Configuration=Release
```

This builds the full Windows version with all plugins and native texture processing capabilities.

Sources: [.github/workflows/dotnet-desktop.yml:27-28]()

### Building for Linux

Linux builds exclude the TexToolWrap project, which is Windows-specific:

```bash
dotnet sln UABEAvalonia.sln remove TexToolWrap/TexToolWrap.vcxproj
dotnet restore
dotnet build --configuration Release
```

The Linux build requires an additional step to fix the libonigwrap library path:

```bash
cp UABEAvalonia/bin/Release/net6.0/runtimes/linux/native/libonigwrap.so \
   UABEAvalonia/bin/Release/net6.0/runtimes/linux-x64/native/libonigwrap.so
```

Sources: [.github/workflows/dotnet-ubuntu.yml:24-34]()

### Build and Deployment Flow

```mermaid
flowchart TD
    subgraph "Windows Build"
        WinCheckout["Checkout repository"]
        WinSetupDotNet["Setup .NET 6.0"]
        WinSetupMSBuild["Setup MSBuild"]
        WinBuild["Build with MSBuild"]
        WinCleanup["Remove unused platforms"]
        WinArtifact["Upload Windows artifact"]
    end

    subgraph "Linux Build"
        LinCheckout["Checkout repository"]
        LinSetupDotNet["Setup .NET 6.0"]
        LinRemoveTexTool["Remove TexToolWrap project"]
        LinRestore["dotnet restore"]
        LinBuild["dotnet build"]
        LinFixOnig["Fix libonigwrap directory"]
        LinCleanup["Remove unused platforms"]
        LinArtifact["Upload Linux artifact"]
    end

    WinCheckout --> WinSetupDotNet --> WinSetupMSBuild --> WinBuild --> WinCleanup --> WinArtifact
    LinCheckout --> LinSetupDotNet --> LinRemoveTexTool --> LinRestore --> LinBuild --> LinFixOnig --> LinCleanup --> LinArtifact
```

Sources: [.github/workflows/dotnet-desktop.yml:10-37](), [.github/workflows/dotnet-ubuntu.yml:10-43]()

## Plugin Development

UABEA uses a plugin system to extend functionality. Plugins are loaded dynamically at runtime from the `plugins` directory.

### Plugin Project Structure

A typical plugin project references:
- UABEAvalonia project
- AssetsTools.NET library
- Avalonia UI framework packages

```mermaid
graph TD
    subgraph "Plugin Project Structure"
        PluginProject["Plugin Project<br>(e.g., AudioClipPlugin)"]
        UABEAReference["Reference to UABEAvalonia"]
        AssetsToolsReference["Reference to AssetsTools.NET"]
        AvaloniaPackages["Avalonia UI Packages"]
        BuildTargets["Build/Publish Targets"]
    end

    PluginProject --> UABEAReference
    PluginProject --> AssetsToolsReference
    PluginProject --> AvaloniaPackages
    PluginProject --> BuildTargets
```

### Plugin Integration

Plugins are automatically copied to the main application's `plugins` directory during build and publish operations through MSBuild targets:

```xml
<Target Name="CopyLibrariesBuild" AfterTargets="AfterBuild">
  <PropertyGroup>
    <UABEABinDir>$(SolutionDir)UABEAvalonia\$(OutputPath)</UABEABinDir>
  </PropertyGroup>
  <Copy SourceFiles="$(OutputPath)PluginName.dll" 
        DestinationFolder="$(UABEABinDir)plugins" 
        ContinueOnError="true" />
</Target>
```

Sources: [AudioClipPlugin/AudioClipPlugin.csproj:11-18](), [FontPlugin/FontPlugin.csproj:30-38]()

### Creating a New Plugin

To create a new plugin:

1. Create a new .NET 6.0 class library project
2. Add references to UABEAvalonia and AssetsTools.NET
3. Implement the `UABEAPlugin` interface
4. Add build targets to copy the plugin DLL to the main application's plugins directory
5. Create import/export options that implement the appropriate interfaces

Plugin implementation example:

```
namespace YourPluginNamespace
{
    public class YourPlugin : UABEAPlugin
    {
        public PluginInfo Init()
        {
            // Initialize plugin and return info
        }

        public List<IUABEAPluginOption> GetPluginOptions(AssetsManager am, 
                                                       AssetWorkspace workspace,
                                                       AssetsFileInstance file, 
                                                       AssetTypeValueField baseField,
                                                       List<AssetContainer> selection)
        {
            // Return list of options for this plugin
        }
    }
}
```

## Automated Builds and CI/CD

UABEA uses GitHub Actions for automated builds on Windows and Ubuntu platforms.

### GitHub Actions Workflows

Two main workflows are defined:
- `dotnet-desktop.yml` - Builds the Windows version
- `dotnet-ubuntu.yml` - Builds the Linux version

These workflows are triggered on push and pull request events to the master branch.

```mermaid
flowchart TD
    subgraph "GitHub Actions CI/CD"
        Push["Push to master or<br>Pull Request"]
        WinWorkflow["Windows Build Workflow"]
        LinuxWorkflow["Ubuntu Build Workflow"]
        WinArtifact["Windows Artifact<br>(uabea-windows)"]
        LinuxArtifact["Linux Artifact<br>(uabea-ubuntu)"]
    end

    Push --> WinWorkflow
    Push --> LinuxWorkflow
    WinWorkflow --> WinArtifact
    LinuxWorkflow --> LinuxArtifact
```

Sources: [.github/workflows/dotnet-desktop.yml:3-7](), [.github/workflows/dotnet-ubuntu.yml:3-7]()

### Nightly Builds

Nightly builds are available from the GitHub Actions artifacts and can be accessed at:
`https://nightly.link/nesrak1/UABEA/workflows/dotnet-desktop/master/uabea-windows.zip`

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-11]()

## Contributing Guidelines

### Issue Reporting

When reporting bugs:

1. **Use the latest nightly build** before reporting
2. Provide clear steps to reproduce the issue
3. Include screenshots if applicable
4. Describe expected vs. actual behavior

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-32]()

### Feature Requests

When requesting features:

1. Describe the problem your feature would solve
2. Explain your proposed solution
3. Provide context and potential use cases

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:10-17]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make your changes
4. Run the build process to ensure compatibility
5. Submit a pull request to the master branch
6. Reference any related issues

### Code Style and Standards

- Use consistent naming conventions
- Add comments for complex operations
- Keep functions small and focused
- Write unit tests for new functionality when possible

## Troubleshooting Common Issues

### Build Issues

- **MSBuild errors**: Ensure you have the correct Visual Studio components installed
- **TexToolWrap build failures**: Verify C++ build tools are installed
- **Missing references**: Restore NuGet packages before building

### Runtime Issues

- **Missing plugins**: Check that plugin DLLs are correctly copied to the plugins directory
- **Platform-specific errors**: Ensure native libraries for your platform are included
- **AssetsTools.NET errors**: Verify you're using the correct version from the Libs directory

## Additional Resources

- The core architecture and functionality is documented in [Architecture](#2)
- For specific information on the plugin system, refer to [Plugin System](#5)
- Details on texture processing are available in [Texture Plugin](#5.2)

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-11](), [.github/ISSUE_TEMPLATE/feature_request.md:10-17](), [.github/workflows/dotnet-desktop.yml:3-37](), [.github/workflows/dotnet-ubuntu.yml:3-43](), [UABEAvalonia.sln:6-18](), [AudioClipPlugin/AudioClipPlugin.csproj:11-18](), [FontPlugin/FontPlugin.csproj:30-38]()

---

# Page: Building and Deploying

# Building and Deploying

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet-desktop.yml](.github/workflows/dotnet-desktop.yml)
- [.github/workflows/dotnet-ubuntu.yml](.github/workflows/dotnet-ubuntu.yml)
- [AudioClipPlugin/AudioClipPlugin.csproj](AudioClipPlugin/AudioClipPlugin.csproj)
- [FontPlugin/FontPlugin.csproj](FontPlugin/FontPlugin.csproj)
- [UABEAvalonia.sln](UABEAvalonia.sln)

</details>



This page provides detailed instructions for building UABEA (Unity Asset Bundle Extractor Avalonia) from source code and deploying it on different platforms. It covers the prerequisites, build process, and deployment considerations for both Windows and Linux environments. For information about contributing to the project, see [Contributing Guidelines](#6.2).

## Prerequisites

Before building UABEA, ensure you have the following tools installed:

| Requirement | Windows | Linux |
|-------------|---------|-------|
| .NET SDK    | 6.0 or later | 6.0 or later |
| IDE         | Visual Studio 2022 (recommended) | Visual Studio Code or JetBrains Rider |
| Build Tools | MSBuild | dotnet CLI |
| Git         | Required | Required |

## Solution Structure

UABEA is composed of multiple projects organized in a Visual Studio solution. Understanding this structure is essential for building the application successfully.

```mermaid
graph TD
    subgraph "UABEAvalonia.sln"
        UABEAvalonia["UABEAvalonia<br>(Main Application)"]
        TexturePlugin["TexturePlugin"]
        TexturePluginPreview["TexturePluginPreview"]
        TexToolWrap["TexToolWrap<br>(C++ Native Library)"]
        TextAssetPlugin["TextAssetPlugin"]
        AudioClipPlugin["AudioClipPlugin"]
        FontPlugin["FontPlugin"]
    end

    UABEAvalonia --> TexturePlugin
    UABEAvalonia --> TextAssetPlugin
    UABEAvalonia --> AudioClipPlugin
    UABEAvalonia --> FontPlugin
    TexturePlugin --> TexToolWrap
    TexturePlugin --> TexturePluginPreview
```

Sources: [UABEAvalonia.sln:1-121]()

## Building UABEA

### Building on Windows

1. **Clone the repository**:
   ```
   git clone https://github.com/nesrak1/UABEA.git
   cd UABEA
   ```

2. **Build using Visual Studio**:
   - Open `UABEAvalonia.sln` in Visual Studio
   - Select the desired configuration (Debug/Release) and platform (Any CPU/x64/x86)
   - Build the solution (Build → Build Solution or F6)

3. **Build using MSBuild command line**:
   ```
   msbuild UABEAvalonia.sln /restore /p:Configuration=Release
   ```

The build output will be located in `UABEAvalonia\bin\Release\net6.0\`.

### Building on Linux

Linux builds require a slightly different approach due to the native libraries:

1. **Clone the repository**:
   ```
   git clone https://github.com/nesrak1/UABEA.git
   cd UABEA
   ```

2. **Remove TexToolWrap project from the solution** (it's Windows-only):
   ```
   dotnet sln UABEAvalonia.sln remove TexToolWrap/TexToolWrap.vcxproj
   ```

3. **Build the solution**:
   ```
   dotnet restore
   dotnet build --configuration Release
   ```

4. **Fix the libonigwrap library path** (if needed):
   ```
   cp UABEAvalonia/bin/Release/net6.0/runtimes/linux/native/libonigwrap.so \
      UABEAvalonia/bin/Release/net6.0/runtimes/linux-x64/native/libonigwrap.so
   ```

The build output will be located in `UABEAvalonia/bin/Release/net6.0/`.

Sources: [.github/workflows/dotnet-ubuntu.yml:1-43]()

## Plugin System Build Process

Plugins are automatically copied to the main application's output directory during the build process. This is handled by custom MSBuild targets in each plugin project file.

```mermaid
flowchart LR
    subgraph "Build Process"
        Plugin["Plugin Build"] -->|"AfterBuild Target"| CopyToBin["Copy to UABEAvalonia/bin/plugins"]
        PublishPlugin["Plugin Publish"] -->|"AfterPublish Target"| CopyToPublish["Copy to UABEAvalonia/publish/plugins"]
    end
```

For example, the AudioClipPlugin project defines targets to copy its DLL and dependencies:

Sources: [AudioClipPlugin/AudioClipPlugin.csproj:12-26]()

Similar approaches are used for other plugins:

Sources: [FontPlugin/FontPlugin.csproj:30-48]()

## Automated Builds with GitHub Actions

UABEA uses GitHub Actions for continuous integration and automated builds for both Windows and Linux.

### Windows Build Workflow

```mermaid
flowchart TD
    Checkout["Checkout Repository"] --> InstallDotNet["Install .NET 6.0"]
    InstallDotNet --> SetupMSBuild["Setup MSBuild"]
    SetupMSBuild --> Build["Build Solution"]
    Build --> RemoveUnused["Remove Unused Platform Runtimes"]
    RemoveUnused --> Upload["Upload Artifact<br>uabea-windows"]
```

The Windows build process:
1. Uses Windows Server 2022 as the build environment
2. Sets up .NET 6.0 runtime
3. Configures MSBuild
4. Builds the entire solution including the native TexToolWrap component
5. Removes unused platform runtimes (keeps only Windows-related ones)
6. Uploads the build artifact named "uabea-windows"

Sources: [.github/workflows/dotnet-desktop.yml:1-37]()

### Linux Build Workflow

```mermaid
flowchart TD
    Checkout["Checkout Repository"] --> InstallDotNet["Install .NET 6.0"]
    InstallDotNet --> RemoveTexTool["Remove TexToolWrap Project"]
    RemoveTexTool --> Restore["Restore Dependencies"]
    Restore --> Build["Build Solution"]
    Build --> FixLibPath["Fix libonigwrap Path"]
    FixLibPath --> RemoveUnused["Remove Unused Platform Runtimes"]
    RemoveUnused --> Upload["Upload Artifact<br>uabea-ubuntu"]
```

The Linux build process:
1. Uses Ubuntu 20.04 as the build environment
2. Sets up .NET 6.0 runtime
3. Removes the Windows-only TexToolWrap project from the solution
4. Builds the solution without the native component
5. Fixes the path for libonigwrap.so
6. Removes unused platform runtimes (keeps only Linux-x64)
7. Uploads the build artifact named "uabea-ubuntu"

Sources: [.github/workflows/dotnet-ubuntu.yml:1-43]()

## Deployment Considerations

When deploying UABEA, consider the following:

1. **Required Folders Structure**:
   - Main application executables and libraries
   - `plugins/` directory containing all plugin DLLs
   - `runtimes/` directory with platform-specific native libraries

2. **Platform-Specific Dependencies**:
   - Windows: Ensure all required Visual C++ runtime libraries are available
   - Linux: Verify required shared libraries are installed (typically handled by .NET runtime dependencies)

3. **Plugin Dependencies**:
   - Each plugin may have its own dependencies that need to be included
   - The build process automatically copies required DLLs to the plugins folder

## Running the Built Application

After building UABEA, you can run it using:

- **Windows**: Execute `UABEAvalonia.exe` in the build output directory
- **Linux**: Run `./UABEAvalonia` or `dotnet UABEAvalonia.dll` in the build output directory

## Troubleshooting Common Build Issues

| Issue | Solution |
|-------|----------|
| Missing native libraries | Ensure the appropriate runtimes directory exists for your platform |
| Plugin loading failures | Check that all plugin DLLs are in the plugins directory |
| MSBuild errors on Windows | Verify Visual Studio installation is complete with required components |
| Build errors on Linux | Make sure TexToolWrap is removed from the solution before building |

Sources: [.github/workflows/dotnet-desktop.yml:1-37](), [.github/workflows/dotnet-ubuntu.yml:1-43]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [UABEAvalonia/Assets/logo.png](UABEAvalonia/Assets/logo.png)
- [readme.md](readme.md)

</details>



This document provides guidelines for developers who want to contribute to UABEA (Unity Asset Bundle Extractor Avalonia). It covers how to report issues, submit feature requests, and contribute code to the project. For information on building the application from source, see [Building and Deploying](#6.1).

## Getting Started with Contributing

Before contributing to UABEA, it's important to understand the project's architecture and purpose. UABEA is a cross-platform tool for reading, modifying, and writing Unity asset bundles and serialized files.

```mermaid
flowchart TD
    subgraph "Contribution Process"
        Issue["Create Issue<br>(Bug or Feature)"]
        Fork["Fork Repository"]
        Branch["Create Branch"]
        Change["Make Changes"]
        Test["Test Changes"]
        PR["Submit Pull Request"]
        Review["Code Review"]
        Merge["Merge to Master"]
    end

    Issue --> Fork
    Fork --> Branch
    Branch --> Change
    Change --> Test
    Test --> PR
    PR --> Review
    Review -->|Approved| Merge
    Review -->|Changes Requested| Change
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md](), [readme.md]()

## Reporting Issues

### Bug Reports

When reporting bugs, please follow these guidelines:

1. Always use the latest nightly build before reporting a bug
2. Provide detailed steps to reproduce the issue
3. Include screenshots if applicable
4. Describe the expected behavior

The project uses GitHub issue templates to standardize bug reports. When submitting a bug, use the bug report template which includes the following sections:

- Description of the bug
- Steps to reproduce
- Expected behavior
- Screenshots
- Additional context

**Important**: Before reporting bugs, verify the issue with the nightly build, which can be downloaded from the links provided in the readme.

Sources: [.github/ISSUE_TEMPLATE/bug_report.md]()

### Feature Requests

Feature requests should clearly state the problem you're trying to solve and the solution you'd like to see implemented. The feature request template includes:

- Description of the problem related to your feature request
- Description of the solution you'd like
- Additional context

Sources: [.github/ISSUE_TEMPLATE/feature_request.md]()

## Code Contribution Process

```mermaid
flowchart LR
    subgraph "New Contributor"
        direction TB
        Setup["Setup Development<br>Environment"]
        UnderstandArch["Understand<br>Architecture"]
        PickIssue["Pick Issue<br>to Work On"]
    end

    subgraph "Development Process"
        direction TB
        Fork["Fork Repository"]
        Branch["Create Branch"]
        Code["Write Code"]
        Test["Test Changes"]
        PR["Create Pull Request"]
    end

    subgraph "Code Standards"
        direction TB
        Structure["Follow Project<br>Structure"]
        Style["Follow Coding<br>Style"]
        Doc["Document Code"]
        Tests["Write Tests"]
    end

    UnderstandArch --> PickIssue
    Setup --> UnderstandArch
    PickIssue --> Fork
    Fork --> Branch
    Branch --> Code
    Structure --> Code
    Style --> Code
    Code --> Test
    Test --> Doc
    Doc --> PR
    Tests --> PR
```

Sources: [readme.md]()

## Plugin Development Guidelines

UABEA has a plugin system that allows extending its functionality. When developing plugins, follow these guidelines to ensure compatibility:

```mermaid
flowchart TD
    subgraph "Plugin Development Process"
        direction TB
        Interface["Implement UABEAPlugin<br>Interface"]
        Options["Create Plugin Options"]
        Register["Register Options<br>with Main App"]
        Process["Implement Asset<br>Processing Logic"]
        Package["Package Plugin"]
    end

    subgraph "Plugin Integration"
        direction TB
        Deploy["Place in Plugins<br>Directory"]
        Load["Plugin Loaded by<br>Application"]
        Use["Plugin Options<br>Available in UI"]
    end

    Interface --> Options
    Options --> Process
    Process --> Register
    Register --> Package
    Package --> Deploy
    Deploy --> Load
    Load --> Use
```

Sources: [readme.md]()

### Plugin Interface Implementation

When creating a new plugin for UABEA, you need to implement the `UABEAPlugin` interface which defines how your plugin interacts with the main application.

Example plugin structure:
- Implement the `UABEAPlugin` interface
- Create option classes (e.g., `ImportOption`, `ExportOption`)
- Register options with the main application
- Implement asset processing logic

### Guidelines for Plugin Options

Plugin options should:
- Be clearly named to indicate their purpose
- Handle errors gracefully
- Provide user feedback for operations
- Support the appropriate asset types

## Coding Standards

While there isn't an explicit coding style guide in the provided files, contributors should follow these general guidelines:

1. Match the existing code style in the project
2. Use meaningful variable and function names
3. Add comments for complex logic
4. Keep functions focused on single responsibilities
5. Document public APIs and interfaces

## Testing Your Changes

Before submitting a pull request, ensure your changes are tested:

1. Build the application successfully
2. Test your changes with various Unity asset bundles
3. Verify the application works on your target platform (Windows/Linux)
4. Check that existing functionality is not broken

## Communication Channels

For discussions about the project:

- Use GitHub issues for bug reports and feature requests
- Join the Discord server mentioned in the readme for community discussions

```mermaid
flowchart LR
    subgraph "Communication Channels"
        GH["GitHub Issues"]
        Discord["Discord Server"]
    end

    subgraph "Issue Types"
        Bugs["Bug Reports"]
        Features["Feature Requests"]
        Questions["Questions"]
        Discussions["General Discussions"]
    end

    Bugs --> GH
    Features --> GH
    Questions --> Discord
    Discussions --> Discord
```

Sources: [readme.md]()

## Project Dependencies

When contributing, be aware of the project's dependencies and their licenses:

| Library | Purpose | License |
|---------|---------|---------|
| Avalonia | UI Framework | MIT |
| Dock.Avalonia | Docking Framework | MIT |
| AvaloniaEdit | Text Editor Component | MIT |
| AssetsTools.NET | Core Asset Manipulation | MIT |
| Cpp2IL | C++ to IL Processing | MIT |
| Mono.Cecil | Assembly Handling | MIT |
| AssetRipper.TextureDecoder | Texture Decoding | MIT |
| ISPC Texture Compressor | Texture Compression | MIT |
| Unity crnlib | Crunch Compression | zlib |
| PVRTexLib | Texture Processing | PVRTexTool |
| ImageSharp | Image Processing | Apache 2.0 |
| Fsb5Sharp | FMOD Sound Bank Processing | MIT |
| Font Awesome | Icons | CC BY 4.0 |

Sources: [readme.md:21-36]()

## Building for Development

To build the project for development:

1. Clone the repository
2. Open the solution in your IDE of choice
3. Restore NuGet packages
4. Build the solution

For more detailed build instructions, refer to the [Building and Deploying](#6.1) page.

Sources: [readme.md]()