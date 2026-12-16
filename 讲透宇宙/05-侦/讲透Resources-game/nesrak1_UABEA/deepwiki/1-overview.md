<!-- source: DeepWiki mcp.deepwiki.com · repo nesrak1/UABEA · page 1 Overview · fetched 2026-11-16 -->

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

