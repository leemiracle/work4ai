<!-- source: DeepWiki mcp.deepwiki.com · repo morkt/GARbro · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/packages.config](ArcFormats/packages.config)
- [Experimental/Experimental.csproj](Experimental/Experimental.csproj)
- [Experimental/packages.config](Experimental/packages.config)
- [GUI/GARbro.GUI.csproj](GUI/GARbro.GUI.csproj)
- [GUI/packages.config](GUI/packages.config)
- [GameRes/GameRes.csproj](GameRes/GameRes.csproj)
- [GameRes/packages.config](GameRes/packages.config)

</details>



This document covers the fundamental systems that underpin the entire GARbro application. It focuses on the foundational libraries, plugin architecture, and core abstractions that enable the application's extensible format support. For detailed coverage of specific format implementations, see [Major Format Systems](#5). For user interface components, see [Main Application](#3).

## Architectural Overview

GARbro follows a layered architecture with clear separation between core infrastructure, format handling, and user interface concerns. The system is built around three main libraries that work together to provide comprehensive game resource browsing capabilities.

### System Layer Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        GUI["GARbro.GUI.exe"]
        CLI["Command Line Tools"]
    end
    
    subgraph "Format Handler Layer"
        ArcFormats["ArcFormats.dll<br/>Primary Format Library"]
        Legacy["Legacy.dll<br/>Historical Formats"]
        Experimental["Experimental.dll<br/>Experimental Formats"]
    end
    
    subgraph "Core Infrastructure Layer"
        GameRes["GameRes.dll<br/>Core Library"]
        VFS["Virtual File System"]
        FormatCatalog["Format Discovery & MEF"]
        ResourceTypes["Resource Abstractions"]
    end
    
    subgraph "Foundation Layer"
        BinaryOps["Binary Operations"]
        Compression["Compression Systems"]
        FileAccess["Memory-Mapped File Access"]
    end
    
    GUI --> ArcFormats
    GUI --> Legacy
    GUI --> Experimental
    CLI --> ArcFormats
    
    ArcFormats --> GameRes
    Legacy --> GameRes
    Experimental --> GameRes
    
    GameRes --> VFS
    GameRes --> FormatCatalog
    GameRes --> ResourceTypes
    
    VFS --> FileAccess
    ResourceTypes --> BinaryOps
    ResourceTypes --> Compression
```

Sources: [GameRes/GameRes.csproj:1-144](), [ArcFormats/ArcFormats.csproj](), [GUI/GARbro.GUI.csproj:1-361](), [Experimental/Experimental.csproj:1-230]()

## Core Library Structure

The `GameRes.dll` library serves as the foundational component providing core abstractions, utilities, and infrastructure. It defines the contract that all format handlers must implement while providing common functionality for file operations, resource management, and format discovery.

### Core Library Components

```mermaid
graph TB
    subgraph "GameRes Core Library"
        subgraph "Resource Abstractions"
            ArchiveFormat["ArchiveFormat<br/>Base class for archive handlers"]
            ImageFormat["ImageFormat<br/>Base class for image decoders"]
            AudioFormat["AudioFormat<br/>Base class for audio decoders"]
            ScriptFormat["ScriptFormat<br/>Base class for script handlers"]
        end
        
        subgraph "File System Layer"
            ArcFile["ArcFile<br/>Archive file representation"]
            ArcView["ArcView<br/>Memory-mapped file access"]
            FileSystem["FileSystem<br/>Virtual file system"]
            Entry["Entry<br/>File entry metadata"]
        end
        
        subgraph "Format Discovery"
            FormatCatalog["FormatCatalog<br/>MEF-based format registry"]
            ResourceSettings["ResourceSettings<br/>Configuration management"]
        end
        
        subgraph "Utility Systems"
            BinaryStream["BinaryStream<br/>Binary data operations"]
            ImageDecoder["ImageDecoder<br/>Image processing utilities"]
            Checksum["Checksum<br/>Data validation"]
            ZLibStream["ZLibStream<br/>Compression support"]
        end
    end
    
    ArchiveFormat --> ArcFile
    ArcFile --> ArcView
    ArcView --> FileSystem
    FormatCatalog --> ArchiveFormat
    FormatCatalog --> ImageFormat
    FormatCatalog --> AudioFormat
    BinaryStream --> ArcView
    ImageDecoder --> ImageFormat
```

Sources: [GameRes/GameRes.csproj:66-102]()

## Plugin Architecture

GARbro uses the Managed Extensibility Framework (MEF) to implement a plugin-based architecture. Format handlers are discovered automatically at runtime through MEF exports, allowing the system to be extended with new format support without modifying core components.

### MEF Plugin Discovery System

```mermaid
graph LR
    subgraph "MEF Container"
        Container["CompositionContainer<br/>MEF Runtime"]
        Catalog["DirectoryCatalog<br/>Assembly Discovery"]
    end
    
    subgraph "Format Libraries"
        ArcFormats_Assembly["ArcFormats.dll"]
        Legacy_Assembly["Legacy.dll"] 
        Experimental_Assembly["Experimental.dll"]
    end
    
    subgraph "Exported Components"
        ArchiveExports["[Export(typeof(ArchiveFormat))]<br/>Archive Format Handlers"]
        ImageExports["[Export(typeof(ImageFormat))]<br/>Image Format Handlers"] 
        AudioExports["[Export(typeof(AudioFormat))]<br/>Audio Format Handlers"]
    end
    
    subgraph "Runtime Usage"
        FormatCatalog_Runtime["FormatCatalog.Instance<br/>Singleton Access"]
        Formats["Available Format Handlers"]
    end
    
    Catalog --> ArcFormats_Assembly
    Catalog --> Legacy_Assembly
    Catalog --> Experimental_Assembly
    Container --> Catalog
    
    ArcFormats_Assembly --> ArchiveExports
    ArcFormats_Assembly --> ImageExports
    ArcFormats_Assembly --> AudioExports
    
    Container --> FormatCatalog_Runtime
    FormatCatalog_Runtime --> Formats
    ArchiveExports --> Formats
    ImageExports --> Formats
    AudioExports --> Formats
```

Sources: [GameRes/FormatCatalog.cs](), [GameRes/GameRes.csproj:54]()

## Resource Abstraction System

The core library defines abstract base classes that establish the contract for all format handlers. This abstraction layer enables uniform handling of diverse game resource formats while allowing specialized implementations for specific formats.

### Format Handler Hierarchy

| Base Class | Purpose | Key Methods | Metadata Type |
|------------|---------|-------------|---------------|
| `ArchiveFormat` | Archive file handling | `TryOpen()`, `OpenEntry()` | `Entry` |
| `ImageFormat` | Image file decoding | `ReadMetaData()`, `Read()` | `ImageMetaData` |
| `AudioFormat` | Audio file processing | `TryOpen()`, `Read()` | `SoundInput` |
| `ScriptFormat` | Script file parsing | `Read()` | `ScriptData` |

### Resource Processing Pipeline

```mermaid
flowchart TD
    Input["Raw File Data"] --> Detection["Format Detection<br/>FormatCatalog.FindFormats()"]
    Detection --> Handler["Format Handler Selection"]
    
    Handler --> ArchivePath["Archive Format"]
    Handler --> ImagePath["Image Format"] 
    Handler --> AudioPath["Audio Format"]
    
    ArchivePath --> ArchiveOpen["ArchiveFormat.TryOpen()"]
    ArchiveOpen --> ArcFile["ArcFile + Entry Collection"]
    
    ImagePath --> ImageMeta["ImageFormat.ReadMetaData()"]
    ImageMeta --> ImageData["ImageFormat.Read()"]
    ImageData --> BitmapSource["BitmapSource Output"]
    
    AudioPath --> AudioOpen["AudioFormat.TryOpen()"]
    AudioOpen --> SoundInput["SoundInput Stream"]
    
    ArcFile --> VFS["Virtual File System"]
    BitmapSource --> Preview["Preview System"]
    SoundInput --> AudioPreview["Audio Preview"]
```

Sources: [GameRes/ArchiveFormat.cs](), [GameRes/Image.cs](), [GameRes/Audio.cs](), [GameRes/ScriptText.cs]()

## Configuration and Extension Points

The core architecture provides several extension points and configuration mechanisms that allow format handlers to integrate seamlessly with the application.

### Configuration Systems

```mermaid
graph TB
    subgraph "Configuration Management"
        Settings["Properties.Settings<br/>Application Settings"]
        ResourceSettings["ResourceSettings<br/>Format-specific Configuration"]
        Schemes["Encryption Schemes<br/>Game-specific Parameters"]
    end
    
    subgraph "Localization"
        garStrings["garStrings.resx<br/>Localized String Resources"]
        CultureSupport["Multi-language Support<br/>ja-JP, ko-KR, ru-RU, zh-Hans"]
    end
    
    subgraph "Format Integration"
        FormatParameters["Format-specific Parameters"]
        SchemeSelection["Encryption Scheme Selection"]
        UserPrompts["User Input Dialogs"]
    end
    
    Settings --> ResourceSettings
    ResourceSettings --> Schemes
    Schemes --> FormatParameters
    
    garStrings --> CultureSupport
    CultureSupport --> UserPrompts
    
    FormatParameters --> SchemeSelection
```

Sources: [GameRes/Properties/Settings.Designer.cs](), [GameRes/ResourceSettings.cs](), [GameRes/Strings/garStrings.resx]()

The core architecture establishes a robust foundation that enables GARbro's extensive format support while maintaining clean separation of concerns. The plugin-based design allows format handlers to be developed independently while benefiting from shared infrastructure for file access, compression, and user interaction.

---

