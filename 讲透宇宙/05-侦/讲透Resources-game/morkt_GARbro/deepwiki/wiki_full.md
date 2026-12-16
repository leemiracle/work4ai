# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/Properties/AssemblyInfo.cs](ArcFormats/Properties/AssemblyInfo.cs)
- [ArcFormats/Resources/Formats.dat](ArcFormats/Resources/Formats.dat)
- [Experimental/Properties/AssemblyInfo.cs](Experimental/Properties/AssemblyInfo.cs)
- [GARbro.nsi](GARbro.nsi)
- [GARbro.sln](GARbro.sln)
- [GUI/Properties/AssemblyInfo.cs](GUI/Properties/AssemblyInfo.cs)
- [GameRes/Properties/AssemblyInfo.cs](GameRes/Properties/AssemblyInfo.cs)
- [Legacy/Properties/AssemblyInfo.cs](Legacy/Properties/AssemblyInfo.cs)
- [README.md](README.md)
- [docs/supported.html](docs/supported.html)
- [docs/version.xml](docs/version.xml)

</details>



GARbro is a comprehensive game resource browser designed for extracting, browsing, and converting assets from visual novels and other games. This document provides a high-level overview of the system architecture, core components, and supported format systems that enable GARbro to handle over 50 different game engines and archive formats.

For detailed information about specific format implementations, see [Major Format Systems](#5). For GUI application functionality, see [Main Application](#3). For core infrastructure details, see [Core Architecture](#2).

## Purpose and Scope

GARbro serves as a unified tool for accessing game resources that are typically stored in proprietary archive formats with custom compression and encryption schemes. The system provides:

- **Archive browsing**: Navigate archive contents like a file system
- **Resource extraction**: Extract files with automatic format conversion
- **Format detection**: Automatically identify and handle various archive types
- **Decryption support**: Handle encrypted archives with game-specific schemes
- **Multi-format conversion**: Convert proprietary formats to standard formats (PNG, WAV, etc.)

## System Architecture Overview

The following diagram illustrates the overall system architecture and component relationships:

```mermaid
graph TB
    subgraph "User Interface Layer"
        GUI[GARbro.GUI.exe<br/>"Main WPF Application"]
        MainWindow["MainWindow"]
        FileOps["File Operations"]
        Preview["Preview System"]
    end
    
    subgraph "Core Framework"
        GameRes[GameRes.dll<br/>"Core Resource Library"]
        VFS["Virtual File System<br/>ArcView, Entry"]
        FormatCatalog["FormatCatalog<br/>MEF Plugin Discovery"]
        ResourceTypes["Resource Abstractions<br/>ArchiveFormat<br/>ImageFormat<br/>AudioFormat"]
    end
    
    subgraph "Format Libraries"
        ArcFormats[ArcFormats.dll<br/>"Primary Format Library"]
        Legacy[Legacy.dll<br/>"Historical Formats"]
        Experimental[Experimental.dll<br/>"Experimental Formats"]
    end
    
    subgraph "Configuration & Data"
        FormatsDat[Formats.dat<br/>"Binary Format Registry"]
        VersionXML[version.xml<br/>"Version Metadata"]
        Schemes["Encryption Schemes<br/>Game-Specific Keys"]
    end
    
    GUI --> GameRes
    GUI --> ArcFormats
    GameRes --> VFS
    GameRes --> FormatCatalog
    GameRes --> ResourceTypes
    
    FormatCatalog --> ArcFormats
    FormatCatalog --> Legacy
    FormatCatalog --> Experimental
    
    ArcFormats -.-> FormatsDat
    ArcFormats -.-> Schemes
    
    ResourceTypes --> ArcFormats
    ResourceTypes --> Legacy
    ResourceTypes --> Experimental
    
    style GUI fill:#e3f2fd
    style GameRes fill:#f3e5f5
    style ArcFormats fill:#e8f5e8
```

**System Architecture Diagram**

Sources: [GARbro.sln:1-90](), [ArcFormats/Properties/AssemblyInfo.cs:1-37](), [GameRes/Properties/AssemblyInfo.cs:1-37](), [GUI/Properties/AssemblyInfo.cs:1-56]()

## Core Components

### Application Layer

| Component | Assembly | Purpose |
|-----------|----------|---------|
| `GARbro.GUI.exe` | GUI v1.5.44.2938 | Main WPF application providing file browser interface |
| `GARbro.Console` | Console | Command-line interface for batch operations |

### Framework Layer 

| Component | Assembly | Purpose |
|-----------|----------|---------|
| `GameRes.dll` | GameRes v1.5.44.321 | Core resource abstraction library |
| `ArcFormats.dll` | ArcFormats v1.2.48.2200 | Primary format implementation library |
| `Legacy.dll` | Legacy v1.0.10.212 | Historical and PC-98 era formats |
| `Experimental.dll` | Experimental v1.0.16.42 | Experimental format implementations |

Sources: [GUI/Properties/AssemblyInfo.cs:10-11](), [GameRes/Properties/AssemblyInfo.cs:8-9](), [ArcFormats/Properties/AssemblyInfo.cs:8-9](), [Legacy/Properties/AssemblyInfo.cs:8-9](), [Experimental/Properties/AssemblyInfo.cs:8-9]()

## Plugin Architecture and Format Discovery

GARbro uses the Managed Extensibility Framework (MEF) to discover and load format handlers dynamically:

```mermaid
graph LR
    subgraph "MEF Container"
        MEF["MEF CompositionContainer<br/>Plugin Discovery"]
    end
    
    subgraph "Export Categories"
        ArchiveExports["[Export typeof(ArchiveFormat)]<br/>Archive Handlers"]
        ImageExports["[Export typeof(ImageFormat)]<br/>Image Decoders"]
        AudioExports["[Export typeof(AudioFormat)]<br/>Audio Decoders"]
        ScriptExports["[Export typeof(ScriptFormat)]<br/>Script Parsers"]
    end
    
    subgraph "Format Libraries"
        ArcFormats["ArcFormats.dll<br/>755+ formats"]
        Legacy["Legacy.dll<br/>90+ formats"]
        Experimental["Experimental.dll<br/>Experimental formats"]
    end
    
    subgraph "Specific Handlers"
        KiriKiri["KiriKiri XP3<br/>Complex Encryption"]
        Unity["Unity Assets<br/>UnityFS Bundles"]
        Cyberworks["Cyberworks DAT<br/>TinkerBell Schemes"]
        NSAPAK["NSA/PAK Archives<br/>NScripter Engine"]
    end
    
    MEF --> ArcFormats
    MEF --> Legacy
    MEF --> Experimental
    
    ArcFormats --> ArchiveExports
    ArcFormats --> ImageExports
    ArcFormats --> AudioExports
    ArcFormats --> ScriptExports
    
    ArchiveExports --> KiriKiri
    ArchiveExports --> Unity
    ArchiveExports --> Cyberworks
    ArchiveExports --> NSAPAK
    
    ImageExports --> Unity
    ImageExports --> Cyberworks
```

**Plugin Architecture and Format Discovery**

Sources: [ArcFormats/Properties/AssemblyInfo.cs:8-9](), [Legacy/Properties/AssemblyInfo.cs:8-9](), [Experimental/Properties/AssemblyInfo.cs:8-9]()

## Data Flow and Operation

The following diagram shows how GARbro processes game resource files from detection through extraction:

```mermaid
flowchart TD
    Input["Game Resource Files<br/>(*.pak, *.arc, *.xp3, etc.)"]
    
    subgraph "Detection Phase"
        FileAccess["File System Access<br/>or Archive Entry"]
        FormatDetection["FormatCatalog.FindFormats()<br/>Signature-based Detection"]
        SchemeSelection["Encryption Scheme<br/>Selection (if needed)"]
    end
    
    subgraph "Processing Phase"  
        ArchiveOpen["ArchiveFormat.TryOpen()<br/>Parse Archive Structure"]
        VFSCreation["ArcFile + Entry Collection<br/>Virtual File System"]
        Decryption["Decryption/Decompression<br/>(Format-specific)"]
    end
    
    subgraph "Output Operations"
        Browse["File Browser Display<br/>MainWindow ListView"]
        Extract["GarExtract<br/>Batch Extraction"]
        Convert["GarConvert<br/>Format Conversion"]
        Preview["Preview Display<br/>Image/Audio Preview"]
    end
    
    Input --> FileAccess
    FileAccess --> FormatDetection
    FormatDetection --> SchemeSelection
    SchemeSelection --> ArchiveOpen
    ArchiveOpen --> VFSCreation
    VFSCreation --> Decryption
    
    Decryption --> Browse
    Decryption --> Extract
    Decryption --> Convert
    Decryption --> Preview
    
    Extract --> Output["Extracted Files<br/>(Converted to Standard Formats)"]
    Convert --> Output
    Preview --> Display["UI Preview Pane"]
```

**Data Flow and Processing Pipeline**

Sources: [README.md:15-29]()

## Configuration and Localization

GARbro maintains configuration through several key files:

| File | Purpose | Location |
|------|---------|----------|
| `Formats.dat` | Binary format definition database | [ArcFormats/Resources/Formats.dat:1]() |
| `version.xml` | Version metadata and compatibility matrix | [docs/version.xml:1-38]() |
| `*.resx` files | Localized string resources | GUI/Properties/ |
| `app.config` | Application settings | Runtime configuration |

The system supports multiple languages including English, Russian, Korean, Chinese, and Japanese, with localized string resources managed through standard .NET resource files.

```mermaid
graph LR
    subgraph "Configuration Sources"
        FormatsDat["Formats.dat<br/>FileVersion: 148<br/>Binary Format Registry"]
        VersionXML["version.xml<br/>Version: 1.5.44<br/>Compatibility Info"]
        LocaleFiles["*.resx Files<br/>Localized Strings"]
    end
    
    subgraph "Runtime Usage"
        FormatHandlers["Format Handler Classes<br/>Use Binary Definitions"]
        UIComponents["WPF UI Components<br/>Use Localized Strings"]
        UpdateSystem["Version Check System<br/>Uses Version Metadata"]
    end
    
    FormatsDat --> FormatHandlers
    VersionXML --> UpdateSystem
    LocaleFiles --> UIComponents
```

**Configuration and Localization System**

Sources: [docs/version.xml:21-27](), [ArcFormats/Resources/Formats.dat:1](), [GARbro.nsi:80-83]()

## Supported Format Coverage

GARbro provides extensive support for game engines and formats, with over 50 major game engines supported. The coverage includes:

- **Archive formats**: Custom game-specific archive containers
- **Image formats**: Proprietary image formats with custom compression
- **Audio formats**: Game-specific audio encoding and containers  
- **Script formats**: Game script and scenario files
- **Encryption schemes**: Engine-specific encryption and obfuscation

The complete list of supported formats is maintained in [docs/supported.html:1]() and covers major visual novel engines including KiriKiri, Unity, NScripter, YU-RIS, and many others.

Sources: [docs/supported.html:26-27](), [README.md:4](), [README.md:8]()

---

# Page: Core Architecture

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

# Page: GameRes Core Library

# GameRes Core Library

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



The GameRes Core Library provides the foundational abstractions, interfaces, and core functionality that underlies the entire GARbro game resource browser system. This library defines the basic resource types (archives, images, audio, scripts), implements essential data structures for file system access, and establishes the plugin architecture framework used by format-specific handlers.

For information about the Virtual File System implementation details, see [Virtual File System](#2.2). For the memory-mapped file access system, see [Archive View System](#2.3). For details on the primary format handling implementations, see [ArcFormats Main Library](#4.1).

## Core Resource Abstractions

The GameRes library establishes the fundamental type hierarchy for all resource handling through a set of abstract base classes and interfaces. These abstractions define the contract that all format-specific implementations must follow.

### Resource Format Base Classes

```mermaid
classDiagram
    class IResource {
        <<interface>>
        +string Name
        +string Type
        +uint Offset
        +uint Size
    }
    
    class Entry {
        +string Name
        +string Type
        +uint Offset
        +uint Size
        +bool IsPacked
        +uint UnpackedSize
    }
    
    class ArchiveFormat {
        <<abstract>>
        +string Tag
        +string Description
        +uint Signature
        +bool IsHierarchic
        +bool CanWrite
        +ArcFile TryOpen(ArcView)
        +void Create(Stream, IEnumerable~Entry~)
    }
    
    class ImageFormat {
        <<abstract>>
        +string Tag
        +string Description
        +uint Signature
        +ImageMetaData ReadMetaData(IBinaryStream)
        +ImageData Read(IBinaryStream, ImageMetaData)
        +void Write(Stream, ImageData)
    }
    
    class AudioFormat {
        <<abstract>>
        +string Tag
        +string Description
        +uint Signature
        +SoundInput TryOpen(IBinaryStream)
    }
    
    class ScriptFormat {
        <<abstract>>
        +string Tag
        +string Description
        +uint Signature
        +ScriptData Read(string, IBinaryStream)
    }
    
    IResource <|-- Entry
    Entry --> ArchiveFormat : "opened by"
    Entry --> ImageFormat : "decoded by"
    Entry --> AudioFormat : "played by"
    Entry --> ScriptFormat : "parsed by"
```

**Sources:** [GameRes/ArchiveFormat.cs](), [GameRes/Image.cs](), [GameRes/Audio.cs](), [GameRes/ScriptText.cs]()

### Format Catalog and MEF Integration

The `FormatCatalog` class serves as the central registry and discovery mechanism for all format handlers, utilizing the Managed Extensibility Framework (MEF) for plugin discovery and composition.

```mermaid
flowchart TD
    MEF["System.ComponentModel.Composition<br/>MEF Container"] --> FormatCatalog["FormatCatalog<br/>.Instance"]
    
    FormatCatalog --> ArcFormats["[ImportMany]<br/>IEnumerable&lt;ArchiveFormat&gt;<br/>m_arc_formats"]
    FormatCatalog --> ImageFormats["[ImportMany]<br/>IEnumerable&lt;ImageFormat&gt;<br/>m_image_formats"]
    FormatCatalog --> AudioFormats["[ImportMany]<br/>IEnumerable&lt;AudioFormat&gt;<br/>m_audio_formats"]
    FormatCatalog --> ScriptFormats["[ImportMany]<br/>IEnumerable&lt;ScriptFormat&gt;<br/>m_script_formats"]
    
    ArcFormats --> FindFormat["FindFormats(filename, signature)<br/>AutoDetection Logic"]
    ImageFormats --> LookupSignature["LookupSignature(signature)<br/>Signature Matching"]
    AudioFormats --> FindAudio["FindAudio(filename, signature)<br/>Audio Detection"]
    
    FindFormat --> TryOpen["format.TryOpen(ArcView)<br/>Format Validation"]
    
    subgraph "Format Libraries"
        ArcFormats_dll["ArcFormats.dll<br/>[Export(typeof(ArchiveFormat))]"]
        Legacy_dll["Legacy.dll<br/>[Export(typeof(ArchiveFormat))]"]
        Experimental_dll["Experimental.dll<br/>[Export(typeof(ArchiveFormat))]"]
    end
    
    MEF --> ArcFormats_dll
    MEF --> Legacy_dll  
    MEF --> Experimental_dll
```

**Sources:** [GameRes/FormatCatalog.cs](), [GameRes/GameRes.csproj:54]()

## File System and Stream Abstractions

The GameRes library provides a unified abstraction layer for accessing both physical files and archive contents through consistent stream-based interfaces.

### Binary Stream Infrastructure

```mermaid
classDiagram
    class IBinaryStream {
        <<interface>>
        +string Name
        +Stream AsStream
        +BinaryReader ReadHeader(uint)
        +uint ReadSignature()
        +int ReadByte()
        +byte[] ReadBytes(int)
    }
    
    class BinaryStream {
        +Stream Source
        +BinaryReader Reader
        +string Name
        +long Position
        +long Length
        +ReadHeader(uint) byte[]
        +ReadSignature() uint
        +ReadCString() string
    }
    
    class ArcView {
        +string Name
        +long MaxOffset  
        +byte[] ReadBytes(long, uint)
        +uint ReadUInt32(long)
        +string ReadString(long, uint)
        +ArcViewFrame View
        +CreateStream() Stream
        +CreateStream(long, uint) Stream
    }
    
    class ArcStream {
        +ArcFile File
        +Entry Entry
        +long BasePosition
        +long Position
        +long Length
        +int Read(byte[], int, int)
        +long Seek(long, SeekOrigin)
    }
    
    IBinaryStream <|.. BinaryStream
    Stream <|-- ArcStream
    ArcView --> ArcStream : "creates"
    BinaryStream --> ArcView : "wraps"
```

**Sources:** [GameRes/BinaryStream.cs](), [GameRes/ArcView.cs](), [GameRes/ArcStream.cs]()

### Archive File Structure

The `ArcFile` class represents an opened archive with its collection of entries, providing the bridge between the format detection system and the virtual file system.

```mermaid
graph TB
    ArcFile["ArcFile<br/>+ICollection&lt;Entry&gt; Dir<br/>+ArcView File<br/>+ArchiveFormat Format"] --> Dir["Dir: ICollection&lt;Entry&gt;<br/>Archive Directory"]
    
    ArcFile --> ArcView["ArcView<br/>Memory-mapped file access<br/>+ReadBytes(offset, count)<br/>+CreateStream(offset, count)"]
    
    Dir --> Entry1["Entry<br/>+Name: string<br/>+Offset: uint<br/>+Size: uint<br/>+Type: string"]
    Dir --> Entry2["Entry<br/>+IsPacked: bool<br/>+UnpackedSize: uint"]
    Dir --> EntryN["..."]
    
    Entry1 --> OpenEntry["OpenEntry(Entry)<br/>Returns Stream"]
    OpenEntry --> ArcStream["ArcStream<br/>Stream implementation<br/>for archive entries"]
    
    ArcFile --> Format["ArchiveFormat<br/>Format-specific handler<br/>+TryOpen(ArcView)<br/>+Create(Stream, entries)"]
```

**Sources:** [GameRes/ArcFile.cs](), [GameRes/FileSystem.cs]()

## Image Processing Framework

The GameRes library includes a comprehensive image processing framework that handles metadata extraction, format conversion, and rendering for both standard formats and game-specific image types.

### Image Data Pipeline

```mermaid
flowchart LR
    RawData["Raw Image Data<br/>IBinaryStream"] --> ReadMetaData["ImageFormat.ReadMetaData()<br/>Returns ImageMetaData"]
    ReadMetaData --> ImageMetaData["ImageMetaData<br/>+Width: uint<br/>+Height: uint<br/>+BPP: int<br/>+OffsetX: int<br/>+OffsetY: int"]
    
    RawData --> ReadImage["ImageFormat.Read()<br/>IBinaryStream + ImageMetaData"]
    ReadImage --> ImageData["ImageData<br/>+Bitmap: BitmapSource<br/>+PixelFormat<br/>+Palette"]
    
    ImageData --> Conversion["Format Conversion<br/>BMP, PNG, TGA, JPEG, TIFF"]
    
    subgraph "Standard Format Support" 
        BmpFormat["BmpFormat<br/>Windows Bitmap"]
        PngFormat["PngFormat<br/>PNG with transparency"]
        TgaFormat["TgaFormat<br/>Truevision TGA"]
        JpegFormat["JpegFormat<br/>JPEG/JFIF"]
        TiffFormat["TiffFormat<br/>Tagged Image"]
    end
    
    Conversion --> BmpFormat
    Conversion --> PngFormat
    Conversion --> TgaFormat
    Conversion --> JpegFormat
    Conversion --> TiffFormat
```

**Sources:** [GameRes/Image.cs](), [GameRes/ImageDecoder.cs](), [GameRes/ImageBMP.cs](), [GameRes/ImagePNG.cs](), [GameRes/ImageTGA.cs](), [GameRes/ImageJPEG.cs](), [GameRes/ImageTIFF.cs]()

## Audio Processing Infrastructure

The audio system provides format detection, decoding, and playback capabilities with support for both standard and game-specific audio formats through the NAudio framework.

### Audio Format Architecture

| Component | Description | File |
|-----------|-------------|------|
| `AudioFormat` | Abstract base for audio format handlers | [GameRes/Audio.cs]() |
| `SoundInput` | Base class for audio stream readers | [GameRes/Audio.cs]() |
| `WaveInput` | WAV format decoder implementation | [GameRes/AudioWAV.cs]() |
| `AudioDecoder` | Generic audio decoding interface | [GameRes/Audio.cs]() |

**Sources:** [GameRes/Audio.cs](), [GameRes/AudioWAV.cs](), [GameRes/GameRes.csproj:49-50]()

## Utility Systems and Infrastructure

The GameRes library includes several utility systems that provide common functionality across all format handlers.

### Binary Operations and Serialization

```mermaid
classDiagram
    class Binary {
        <<static>>
        +RotByteR(byte, int) byte
        +RotByteL(byte, int) byte  
        +BigEndian(ushort) ushort
        +LittleEndian(uint) uint
        +CopyOverlapped(byte[], int, int, int)
    }
    
    class LittleEndian {
        <<static>>
        +ToUInt16(byte[], int) ushort
        +ToUInt32(byte[], int) uint
        +ToInt32(byte[], int) int
        +Pack(ushort) byte[]
        +Pack(uint) byte[]
    }
    
    class BigEndian {
        <<static>>
        +ToUInt16(byte[], int) ushort
        +ToUInt32(byte[], int) uint
        +ToInt64(byte[], int) long
        +Pack(ushort) byte[]
        +Pack(uint) byte[]
    }
    
    class Crc32 {
        +uint Value
        +Update(byte[], int, int)
        +Update(byte)
        +Compute(byte[], int, int) uint
    }
    
    Binary --> LittleEndian
    Binary --> BigEndian
    Binary --> Crc32
```

**Sources:** [GameRes/Utility.cs](), [GameRes/Checksum.cs](), [GameRes/ByteArray.cs]()

### Compression and Encoding Support

The library provides built-in support for common compression algorithms and encoding operations used across many game formats.

```mermaid
graph TB
    ZLibStream["ZLibStream<br/>Deflate/ZLib compression<br/>+Unpack(byte[]) byte[]<br/>+Compress(byte[]) byte[]"] --> SystemIOCompression["System.IO.Compression<br/>.NET Framework ZLib"]
    
    StructSerialization["StructSerialization<br/>+Deserialize&lt;T&gt;(byte[]) T<br/>+Marshal&lt;T&gt;(T) byte[]<br/>Binary struct conversion"] --> MarshalCopy["Marshal.Copy operations<br/>Unsafe pointer access"]
    
    MultiDict["MultiDict&lt;TKey, TValue&gt;<br/>Dictionary with multiple values<br/>+Add(TKey, TValue)<br/>+GetValues(TKey) IEnumerable&lt;TValue&gt;"] --> ResourceSettings["ResourceSettings<br/>Configuration management<br/>Format-specific options"]
```

**Sources:** [GameRes/ZLibStream.cs](), [GameRes/StructSerialization.cs](), [GameRes/MultiDict.cs](), [GameRes/ResourceSettings.cs](), [GameRes/GameRes.csproj:56]()

---

# Page: Virtual File System

# Virtual File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/AudioOGG.cs](ArcFormats/AudioOGG.cs)
- [GUI/GarOperation.cs](GUI/GarOperation.cs)
- [GUI/Images/64x64/actions.png](GUI/Images/64x64/actions.png)
- [GUI/Images/64x64/alert.png](GUI/Images/64x64/alert.png)
- [GameRes/ArcFile.cs](GameRes/ArcFile.cs)
- [GameRes/ArchiveFormat.cs](GameRes/ArchiveFormat.cs)
- [GameRes/Audio.cs](GameRes/Audio.cs)
- [GameRes/AudioWAV.cs](GameRes/AudioWAV.cs)
- [GameRes/FileSystem.cs](GameRes/FileSystem.cs)
- [GameRes/FormatCatalog.cs](GameRes/FormatCatalog.cs)
- [GameRes/GameRes.cs](GameRes/GameRes.cs)
- [GameRes/Image.cs](GameRes/Image.cs)

</details>



The Virtual File System (VFS) provides a unified abstraction layer for accessing files from both the physical filesystem and archive contents. It enables GARbro to navigate seamlessly between regular directories and opened archive files, presenting a consistent interface regardless of the underlying storage mechanism.

For information about the memory-mapped file access system used by the VFS, see [Archive View System](#2.3). For details about the core resource abstractions, see [GameRes Core Library](#2.1).

## Core Architecture

The VFS implements a layered architecture with multiple filesystem implementations managed through a stack-based approach. The system provides transparent access to files whether they exist on disk or within archive files.

### Core Interfaces and Abstractions

```mermaid
classDiagram
    class IFileSystem {
        <<interface>>
        +FindFile(filename) Entry
        +FileExists(filename) bool
        +OpenStream(entry) Stream
        +OpenBinaryStream(entry) IBinaryStream
        +OpenView(entry) ArcView
        +GetFiles() IEnumerable~Entry~
        +CurrentDirectory string
    }
    
    class PhysicalFileSystem {
        +FindFile(filename) Entry
        +FileExists(filename) bool
        +OpenStream(entry) Stream
        +GetFiles() IEnumerable~Entry~
        +CreateFile(filename) Stream
        +CreatePath(filename) string
    }
    
    class ArchiveFileSystem {
        <<abstract>>
        #m_arc ArcFile
        #m_dir Dictionary~string,Entry~
        +Source ArcFile
        +OpenStream(entry) Stream
        +OpenBinaryStream(entry) IBinaryStream
        +OpenView(entry) ArcView
    }
    
    class FlatArchiveFileSystem {
        +FindFile(filename) Entry
        +GetFiles() IEnumerable~Entry~
        +CurrentDirectory string
    }
    
    class TreeArchiveFileSystem {
        -m_cwd string
        -PathDelimiter string
        +FindFile(filename) Entry
        +GetFiles() IEnumerable~Entry~
        +CombinePath(path1, path2) string
    }
    
    IFileSystem <|-- PhysicalFileSystem
    IFileSystem <|-- ArchiveFileSystem
    ArchiveFileSystem <|-- FlatArchiveFileSystem
    ArchiveFileSystem <|-- TreeArchiveFileSystem
```

The `IFileSystem` interface defines the contract for all filesystem implementations, providing methods for file discovery, access, and navigation. Each implementation handles its specific storage mechanism while presenting the same interface.

Sources: [GameRes/FileSystem.cs:36-91]()

### VFS Stack Management

```mermaid
sequenceDiagram
    participant Client
    participant VFS
    participant FileSystemStack
    participant PhysicalFileSystem
    participant ArchiveFileSystem
    
    Client->>VFS: ChDir(archive_entry)
    VFS->>FileSystemStack: ChDir(entry)
    FileSystemStack->>PhysicalFileSystem: FindFile(entry.Name)
    PhysicalFileSystem-->>FileSystemStack: Entry
    FileSystemStack->>FileSystemStack: ArcFile.TryOpen(entry)
    FileSystemStack->>ArchiveFileSystem: CreateFileSystem()
    FileSystemStack->>FileSystemStack: Push(path, fs)
    FileSystemStack-->>VFS: Success
    
    Client->>VFS: GetFiles()
    VFS->>FileSystemStack: Top.GetFiles()
    FileSystemStack->>ArchiveFileSystem: GetFiles()
    ArchiveFileSystem-->>FileSystemStack: IEnumerable<Entry>
    FileSystemStack-->>VFS: Files
    VFS-->>Client: Archive contents
```

The `FileSystemStack` manages a stack of filesystem instances, with the physical filesystem at the bottom and archive filesystems layered on top. When navigating into an archive, a new filesystem is pushed onto the stack.

Sources: [GameRes/FileSystem.cs:553-662](), [GameRes/FileSystem.cs:664-849]()

## File System Implementations

### Physical File System

The `PhysicalFileSystem` class provides direct access to the operating system's filesystem. It implements standard file operations and includes utilities for safe file creation with directory path handling.

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `FindFile` | Locate file/directory | Uses `File.GetAttributes` to determine type |
| `OpenStream` | Open for reading | Delegates to `File.OpenRead` |
| `OpenView` | Memory-mapped access | Creates `ArcView` from filename |
| `CreateFile` | Safe file creation | Handles path creation and security validation |

The `CreatePath` method includes security checks to prevent files from being created outside the current working directory, stripping root paths and validating the final location.

Sources: [GameRes/FileSystem.cs:104-242]()

### Archive File Systems

Archive file systems provide access to files within archive containers. Two implementations handle different archive organization patterns:

#### Flat Archive File System

```mermaid
graph TB
    FlatFS["FlatArchiveFileSystem"] --> ArcDir["m_arc.Dir"]
    ArcDir --> Entry1["file1.txt"]
    ArcDir --> Entry2["image.png"]
    ArcDir --> Entry3["data.bin"]
    
    FlatFS --> GetFiles["GetFiles()"]
    GetFiles --> AllEntries["Returns all entries"]
    
    FlatFS --> CurrentDir["CurrentDirectory = \"\""]
    CurrentDir --> NoSubdirs["No subdirectory support"]
```

The `FlatArchiveFileSystem` treats all archive entries as existing in a single directory level, regardless of path separators in entry names. The `CurrentDirectory` property always returns an empty string and cannot be changed.

Sources: [GameRes/FileSystem.cs:321-375]()

#### Tree Archive File System

```mermaid
graph TB
    TreeFS["TreeArchiveFileSystem"] --> CWD["m_cwd (current working directory)"]
    TreeFS --> PathDel["PathDelimiter (\"/\" or \"\\\")"]
    
    TreeFS --> ChDir["ChDir(path)"]
    ChDir --> ParsePath["Parse path components"]
    ParsePath --> ValidateDir["Validate directory exists"]
    ValidateDir --> UpdateCWD["Update m_cwd"]
    
    TreeFS --> GetFiles2["GetFiles()"]
    GetFiles2 --> FilterEntries["Filter by current directory"]
    FilterEntries --> ExtractSubdirs["Extract subdirectories"]
    ExtractSubdirs --> ReturnEntries["Return files + SubDirEntry"]
```

The `TreeArchiveFileSystem` maintains directory hierarchy by parsing entry names and managing a current working directory. It dynamically generates directory entries by analyzing the path structure of archive contents.

Sources: [GameRes/FileSystem.cs:377-551]()

## VFS Global Interface

The static `VFS` class provides the primary interface for filesystem operations throughout GARbro. It manages the global filesystem stack and exposes simplified methods for common operations.

### Path Management

```mermaid
flowchart TD
    FullPath["VFS.FullPath"] --> StackCount{"Count > 1?"}
    StackCount -->|Yes| BuildPath["ArcStack.Reverse() + CurrentDirectory"]
    StackCount -->|No| SinglePath["[CurrentDirectory]"]
    
    BuildPath --> PathArray["string[] path components"]
    SinglePath --> PathArray
    
    SetPath["VFS.FullPath = desired_path"] --> ParseDesired["Parse desired components"]
    ParseDesired --> CompareStack["Compare with current stack"]
    CompareStack --> PopExtra["Pop excess levels"]
    PopExtra --> PushNew["Push new archives"]
    PushNew --> SetCurrent["Set final directory"]
```

The `FullPath` property provides a way to get and set the complete navigation path, including all opened archives and the current directory within the topmost filesystem.

Sources: [GameRes/FileSystem.cs:692-729]()

### File Access Methods

The VFS provides multiple ways to access file contents, each optimized for different use cases:

| Method | Return Type | Use Case |
|--------|-------------|----------|
| `OpenStream` | `Stream` | Sequential reading, basic access |
| `OpenBinaryStream` | `IBinaryStream` | Binary data with seeking, endian conversion |
| `OpenView` | `ArcView` | Memory-mapped access, efficient for large files |
| `OpenImage` | `IImageDecoder` | Image-specific decoding with metadata |

The `OpenImage` method includes special handling for archive filesystems, delegating to the archive's image opening logic which may include format-specific processing.

Sources: [GameRes/FileSystem.cs:753-777]()

## Integration with Archive Processing

```mermaid
flowchart LR
    Archive["Archive File"] --> TryOpen["ArcFile.TryOpen()"]
    TryOpen --> ArcFile["ArcFile instance"]
    ArcFile --> CreateFS["CreateFileSystem()"]
    CreateFS --> FSType{"IsHierarchic?"}
    
    FSType -->|true| TreeFS["TreeArchiveFileSystem"]
    FSType -->|false| FlatFS["FlatArchiveFileSystem"]
    
    TreeFS --> VFSStack["FileSystemStack.Push()"]
    FlatFS --> VFSStack
    
    VFSStack --> TopFS["VFS.Top = new filesystem"]
    TopFS --> Navigate["Navigate archive contents"]
```

When the VFS encounters an archive file during navigation, it attempts to open it using the format detection system. Successfully opened archives have their filesystem representation pushed onto the VFS stack, making their contents immediately accessible through the same interface used for physical files.

The filesystem type selection depends on the `IsHierarchic` property of the archive format, determining whether the archive supports directory structures or presents a flat file list.

Sources: [GameRes/FileSystem.cs:572-618](), [GameRes/ArcFile.cs:212-218]()

---

# Page: Archive View System

# Archive View System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/Ethornell/ArcBGI.cs](ArcFormats/Ethornell/ArcBGI.cs)
- [GameRes/ArcStream.cs](GameRes/ArcStream.cs)
- [GameRes/ArcView.cs](GameRes/ArcView.cs)
- [GameRes/BinaryStream.cs](GameRes/BinaryStream.cs)
- [GameRes/ByteArray.cs](GameRes/ByteArray.cs)

</details>



The Archive View System provides efficient memory-mapped file access for reading game archive files. This system enables GARbro to handle large archive files without loading entire files into memory, using sliding window buffers and direct memory access for optimal performance.

For information about the higher-level virtual file system abstractions, see [Virtual File System](#2.2). For details about the main application's file browsing interface, see [GUI Application](#3.1).

## System Architecture

The Archive View System is built around three core classes that work together to provide memory-mapped file access:

```mermaid
classDiagram
    class ArcView {
        +MemoryMappedFile m_map
        +Frame View
        +string Name
        +long MaxOffset
        +CreateFrame() Frame
        +CreateStream() ArcViewStream
        +CreateViewAccessor() MemoryMappedViewAccessor
    }
    
    class Frame {
        +ArcView m_arc
        +MemoryMappedViewAccessor m_view
        +long m_offset
        +uint m_size
        +byte* m_mem
        +Reserve(offset, size) uint
        +ReadBytes(offset, count) byte[]
        +ReadUInt32(offset) uint
        +BytesEqual(offset, data) bool
    }
    
    class ArcViewStream {
        +ArcView.Frame m_view
        +long m_start
        +long m_size
        +long m_position
        +byte[] m_buffer
        +ReadHeader(size) CowArray~byte~
        +ReadCString() string
        +IBinaryStream interface
    }
    
    class ViewPointer {
        +MemoryMappedViewAccessor m_view
        +byte* m_ptr
        +byte* Value
    }

    ArcView --> Frame : "creates"
    ArcView --> ArcViewStream : "creates"
    Frame --> ViewPointer : "uses"
    ArcViewStream --> Frame : "wraps"
```

**Sources:** [GameRes/ArcView.cs:122-254](), [GameRes/ArcView.cs:256-511](), [GameRes/ArcStream.cs:35-448](), [GameRes/ArcView.cs:524-567]()

## Memory-Mapped File Management

The `ArcView` class manages the underlying memory-mapped file and provides factory methods for creating access objects:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ArcView` | Main memory-mapped file wrapper | `CreateFrame()`, `CreateStream()`, `CreateViewAccessor()` |
| Constructor variants | Handle different input sources | File path, FileStream, generic Stream |
| Resource cleanup | IDisposable implementation | Automatic cleanup of memory-mapped resources |

The system supports initialization from multiple sources:

```mermaid
flowchart TD
    Input[/"Input Source"/] --> FileCheck{{"Source Type"}}
    FileCheck -->|"File Path"| FilePath["ArcView(string name)"]
    FileCheck -->|"FileStream"| FileStream["InitFromFileStream()"]
    FileCheck -->|"Generic Stream"| GenericStream["InitFromStream()"]
    
    FilePath --> MMF["MemoryMappedFile.CreateFromFile()"]
    FileStream --> MMF
    GenericStream --> MMFNew["MemoryMappedFile.CreateNew()"]
    MMFNew --> CopyData["Copy stream data to MMF"]
    
    MMF --> CreateFrame["Create initial Frame"]
    CopyData --> CreateFrame
    CreateFrame --> Ready[/"Ready for Access"/]
```

**Sources:** [GameRes/ArcView.cs:131-148](), [GameRes/ArcView.cs:151-161](), [GameRes/ArcView.cs:163-202]()

## Frame-Based Window Management

The `Frame` class provides windowed access to the memory-mapped file, implementing a sliding window mechanism for efficient large file handling:

```mermaid
flowchart LR
    subgraph "Memory-Mapped File"
        MMF[/"Large Archive File"/]
    end
    
    subgraph "Frame Window Management"
        CurrentFrame["Current Frame Window<br/>Offset: m_offset<br/>Size: m_size<br/>Pointer: m_mem"]
        
        ReserveCheck{{"Requested data<br/>within window?"}}
        ReserveCheck -->|"Yes"| DirectAccess["Direct Memory Access<br/>m_mem + (offset - m_offset)"]
        ReserveCheck -->|"No"| NewWindow["Create New Window<br/>Reserve(offset, size)"]
        
        NewWindow --> UpdatePointer["Update m_view, m_offset, m_size<br/>Get new m_mem pointer"]
        UpdatePointer --> DirectAccess
    end
    
    MMF --> CurrentFrame
    DirectAccess --> DataAccess[/"Read Operations<br/>ReadUInt32, ReadBytes, etc."/]
```

The `Reserve` method dynamically adjusts the window when requested data falls outside the current frame:

**Sources:** [GameRes/ArcView.cs:294-315](), [GameRes/ArcView.cs:317-321](), [GameRes/ArcView.cs:355-391]()

## Stream Interface Integration

The `ArcViewStream` class bridges the memory-mapped access with .NET's `Stream` and `IBinaryStream` interfaces:

| Feature | Implementation | Benefits |
|---------|---------------|----------|
| Buffered Reading | Internal `m_buffer` with `RefillBuffer()` | Efficient small reads |
| Header Caching | `ReadHeader()` with `m_header` cache | Fast signature/metadata access |
| String Operations | `ReadCString()` variants with encoding support | Text parsing from archives |
| Position Management | Virtual position tracking over Frame windows | Standard Stream semantics |

```mermaid
sequenceDiagram
    participant Client
    participant ArcViewStream
    participant Frame
    participant MemoryMappedFile
    
    Client->>ArcViewStream: ReadHeader(size)
    ArcViewStream->>ArcViewStream: Check m_header_size cache
    alt Cache miss
        ArcViewStream->>Frame: Read(position, buffer, size)
        Frame->>Frame: Reserve(offset, size)
        Frame->>MemoryMappedFile: Access memory window
        MemoryMappedFile-->>Frame: Direct memory pointer
        Frame-->>ArcViewStream: Cached header data
    end
    ArcViewStream-->>Client: CowArray<byte> header
```

**Sources:** [GameRes/ArcStream.cs:122-138](), [GameRes/ArcStream.cs:140-148](), [GameRes/ArcStream.cs:258-296]()

## Memory Safety and Resource Management

The system implements several safety mechanisms for handling unsafe memory operations:

### Unsafe Pointer Management
The `ViewPointer` class wraps unsafe memory access with proper resource cleanup:

```mermaid
graph TB
    subgraph "Safe Wrapper"
        ViewPointer["ViewPointer<br/>+MemoryMappedViewAccessor m_view<br/>+byte* m_ptr<br/>+IDisposable"]
    end
    
    subgraph "Unsafe Operations"
        DirectAccess["Direct Memory Access<br/>ptr.Value + offset"]
        UnsafeCopy["Marshal.Copy operations"]
    end
    
    subgraph "Resource Cleanup"
        AutoDispose["Automatic cleanup<br/>SafeMemoryMappedViewHandle.ReleasePointer()"]
    end
    
    ViewPointer --> DirectAccess
    ViewPointer --> UnsafeCopy
    ViewPointer --> AutoDispose
    
    DirectAccess -.->|"Exception safety"| AutoDispose
    UnsafeCopy -.->|"Memory safety"| AutoDispose
```

### Extension Methods for System Integration
The system provides platform-specific extensions for pointer arithmetic:

**Sources:** [GameRes/ArcView.cs:85-120](), [GameRes/ArcView.cs:524-567](), [GameRes/ArcView.cs:474-477]()

## Performance Optimizations

The Archive View System includes several performance optimizations:

- **Page-aligned access**: Default `PageSize = 4096` for optimal memory management
- **Lazy signature reading**: `Lazy<uint> m_signature` for deferred file header parsing  
- **Copy-on-write arrays**: `CowArray<byte>` for efficient header sharing
- **Buffered stream operations**: Internal buffering in `ArcViewStream` for small reads
- **Direct memory comparison**: `BytesEqual()` and `AsciiEqual()` methods for fast signature checking

**Sources:** [GameRes/ArcView.cs:126](), [GameRes/BinaryStream.cs:139](), [GameRes/ArcView.cs:323-337](), [GameRes/ArcView.cs:339-353]()

---

# Page: Main Application

# Main Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/CreateArchive.xaml.cs](GUI/CreateArchive.xaml.cs)
- [GUI/GarConvert.cs](GUI/GarConvert.cs)
- [GUI/GarExtract.cs](GUI/GarExtract.cs)
- [GUI/ImagePreview.cs](GUI/ImagePreview.cs)
- [GUI/MainWindow.xaml](GUI/MainWindow.xaml)
- [GUI/MainWindow.xaml.cs](GUI/MainWindow.xaml.cs)
- [GUI/Shell.cs](GUI/Shell.cs)
- [GUI/Strings/guiStrings.Designer.cs](GUI/Strings/guiStrings.Designer.cs)
- [GUI/Strings/guiStrings.ja-JP.resx](GUI/Strings/guiStrings.ja-JP.resx)
- [GUI/Strings/guiStrings.ko-KR.resx](GUI/Strings/guiStrings.ko-KR.resx)
- [GUI/Strings/guiStrings.resx](GUI/Strings/guiStrings.resx)
- [GUI/Strings/guiStrings.ru-RU.resx](GUI/Strings/guiStrings.ru-RU.resx)
- [GUI/Strings/guiStrings.zh-Hans.resx](GUI/Strings/guiStrings.zh-Hans.resx)

</details>



This document covers the user-facing components and application configuration of GARbro, including the main user interface, file operations, preview system, and user interaction patterns. For information about the core resource handling abstractions, see [GameRes Core Library](#2.1). For details about format detection and processing, see [ArcFormats Main Library](#4.1).

## Main Window Architecture

The GARbro application is built around a central `MainWindow` class that orchestrates all user interactions. The window provides a dual-pane interface with file browsing on the left and content preview on the right.

### Core Window Components

```mermaid
graph TD
    MainWindow["MainWindow"] --> ViewModel["DirectoryViewModel"]
    MainWindow --> CurrentDirectory["CurrentDirectory (ListView)"]
    MainWindow --> PreviewPane["PreviewPane (Grid)"]
    MainWindow --> ToolBar["MainToolBar (DockPanel)"]
    MainWindow --> StatusBar["AppStatusBar (StackPanel)"]
    
    ViewModel --> VFS["Virtual File System"]
    CurrentDirectory --> EntryViewModel["EntryViewModel items"]
    
    PreviewPane --> ImageView["ImageView (ScrollViewer)"]
    PreviewPane --> TextView["TextView (TextViewer)"]
    PreviewPane --> ActiveViewer["ActiveViewer (UIElement)"]
    
    ToolBar --> pathLine["pathLine (ExtAutoCompleteBox)"]
    ToolBar --> EncodingChoice["EncodingChoice (ComboBox)"]
    ToolBar --> NavigationButtons["Back/Forward Buttons"]
    
    StatusBar --> appStatusText["appStatusText"]
    StatusBar --> appResourceText["appResourceText"]
    StatusBar --> appPlaybackControl["appPlaybackControl"]
```

The `MainWindow` maintains a `DirectoryViewModel` that represents the current location in either the file system or within an archive. The view model is updated through the `ViewModel` property setter which handles UI updates and file system watching.

Sources: [GUI/MainWindow.xaml.cs:275-306](), [GUI/MainWindow.xaml:271-370]()

### Application State Management

The application manages several key state components:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DirectoryViewModel` | Current directory/archive contents | `GetNewViewModel()`, `PushViewModel()` |
| Navigation History | Back/forward navigation | `SaveCurrentPosition()`, `ChangePosition()` |
| File System Watcher | Auto-refresh on file changes | `WatchDirectoryChanges()`, `StopWatchDirectoryChanges()` |
| Preview State | Current preview content | `PreviewEntry()`, `UpdatePreviewPane()` |

Sources: [GUI/MainWindow.xaml.cs:317-376](), [GUI/MainWindow.xaml.cs:761-832](), [GUI/MainWindow.xaml.cs:377-416]()

## File Operations System

GARbro provides three primary file operations through specialized classes that handle complex workflows with progress tracking and error handling.

### File Operations Architecture

```mermaid
graph TD
    MainWindow --> GarExtract["GarExtract"]
    MainWindow --> GarConvertMedia["GarConvertMedia"] 
    MainWindow --> CreateArchiveDialog["CreateArchiveDialog"]
    
    GarExtract --> ProgressDialog1["ProgressDialog"]
    GarConvertMedia --> ProgressDialog2["ProgressDialog"]
    CreateArchiveDialog --> ArchiveFormat["ArchiveFormat"]
    
    GarExtract --> ExtractWorker["ExtractWorker()"]
    ExtractWorker --> ExtractEntryAsIs["ExtractEntryAsIs()"]
    ExtractWorker --> ExtractImage["ExtractImage()"]
    ExtractWorker --> ExtractAudio["ExtractAudio()"]
    
    GarConvertMedia --> ConvertWorker["ConvertWorker()"]
    ConvertWorker --> ConvertImage["ConvertImage()"]
    ConvertWorker --> ConvertAudio["ConvertAudio()"]
    
    subgraph "Error Handling"
        FileErrorDialog["FileErrorDialog"]
        FileExistsDialog["FileExistsDialog"]
        SkipExistingFileException["SkipExistingFileException"]
    end
    
    ExtractWorker --> FileErrorDialog
    ConvertWorker --> FileErrorDialog
    ExtractWorker --> FileExistsDialog
```

### Extract Operations

The `GarExtract` class handles file extraction with support for format conversion during extraction. It can extract entire archives or selected files, with options to skip certain file types and convert images to different formats.

Key extraction workflow:
1. `ExtractItemExec()` - Command handler that initiates extraction
2. `GarExtract` constructor - Sets up extraction context 
3. `ExtractAll()` or `Extract()` - Prepares file list and shows dialog
4. `ExtractWorker()` - Background thread that processes files
5. `OnExtractComplete()` - Cleanup and status reporting

Sources: [GUI/GarExtract.cs:47-102](), [GUI/GarExtract.cs:164-194](), [GUI/GarExtract.cs:275-321]()

### Convert Operations

The `GarConvertMedia` class provides media conversion functionality, supporting both image and audio format conversion with batch processing capabilities.

Sources: [GUI/GarConvert.cs:46-90](), [GUI/GarConvert.cs:109-289]()

## Preview System

The preview system provides real-time content viewing for images, text files, and other supported formats. It uses a background worker pattern to avoid blocking the UI during preview generation.

### Preview Architecture

```mermaid
graph TD
    PreviewEntry["PreviewEntry(Entry)"] --> UpdatePreviewPane["UpdatePreviewPane()"]
    UpdatePreviewPane --> IsPreviewPossible{"IsPreviewPossible()"}
    
    IsPreviewPossible -->|Image| PreviewWorker["m_preview_worker"]
    IsPreviewPossible -->|Text/Script| LoadPreviewText["LoadPreviewText()"]
    IsPreviewPossible -->|Not Supported| ResetPreviewPane["ResetPreviewPane()"]
    
    PreviewWorker --> LoadPreviewImage["LoadPreviewImage()"]
    LoadPreviewImage --> SetPreviewImage["SetPreviewImage()"]
    SetPreviewImage --> ImageCanvas["ImageCanvas.Source"]
    
    LoadPreviewText --> TextViewDisplayStream["TextView.DisplayStream()"]
    TextViewDisplayStream --> ActiveViewer["ActiveViewer = TextView"]
    
    SetPreviewImage --> ActiveViewerImage["ActiveViewer = ImageView"]
    ActiveViewerImage --> ApplyDownScaleSetting["ApplyDownScaleSetting()"]
```

The preview system maintains a `PreviewFile` cache to avoid redundant processing and uses the `ActiveViewer` property to switch between different viewer controls.

Sources: [GUI/ImagePreview.cs:88-97](), [GUI/ImagePreview.cs:140-187](), [GUI/ImagePreview.cs:237-277]()

### Text Encoding Support

The preview system supports multiple text encodings with automatic detection:

```mermaid
graph LR
    EncodingChoice["EncodingChoice ComboBox"] --> GetEncodingList["GetEncodingList()"]
    GetEncodingList --> Encodings["System.Default, OEM, UTF-8, UTF-16, etc."]
    OnEncodingSelect["OnEncodingSelect()"] --> TextViewCurrentEncoding["TextView.CurrentEncoding"]
    GuessEncoding["TextView.GuessEncoding()"] --> AutoDetection["Automatic Encoding Detection"]
```

Sources: [GUI/ImagePreview.cs:99-127](), [GUI/ImagePreview.cs:129-135]()

## User Interaction Components

The application provides rich user interaction through keyboard shortcuts, context menus, and mouse operations.

### Command System

GARbro uses WPF's command pattern with custom commands defined in the `Commands` class:

| Command | Gesture | Handler Method |
|---------|---------|----------------|
| `OpenFile` | Ctrl+O | `OpenFileExec()` |
| `ExtractItem` | F4 | `ExtractItemExec()` |
| `ConvertMedia` | F6 | `ConvertMediaExec()` |
| `CreateArchive` | F3 | (CreateArchive dialog) |
| `GoBack` | Alt+Left | `GoBackExec()` |
| `GoForward` | Alt+Right | `GoForwardExec()` |

### List View Interactions

The main file list supports sophisticated interaction patterns:

- **Type-ahead search**: `LookupItem()` method provides incremental filename searching
- **Sorting**: Column header clicks trigger `lv_ColumnHeaderClicked()` 
- **Context menus**: Right-click provides format-specific operations
- **Drag and drop**: Files can be dropped onto the window

Sources: [GUI/MainWindow.xaml.cs:494-498](), [GUI/MainWindow.xaml.cs:694-733](), [GUI/MainWindow.xaml.cs:557-594]()

### Navigation History

The application maintains a navigation history using a `HistoryStack<DirectoryPosition>`:

```mermaid
graph LR
    DirectoryPosition["DirectoryPosition"] --> Path["Path (IEnumerable<string>)"]
    DirectoryPosition --> Item["Item (EntryViewModel)"]
    
    HistoryStack["HistoryStack<DirectoryPosition>"] --> Push["Push()"]
    HistoryStack --> Undo["Undo()"]
    HistoryStack --> Redo["Redo()"]
    
    GetCurrentPosition["GetCurrentPosition()"] --> SaveCurrentPosition["SaveCurrentPosition()"]
    SaveCurrentPosition --> Push
    SetCurrentPosition["SetCurrentPosition()"] --> VFSFullPath["VFS.FullPath"]
```

Sources: [GUI/MainWindow.xaml.cs:767-807](), [GUI/MainWindow.xaml.cs:809-831]()

## Application Lifecycle

### Initialization Sequence

The application startup follows this sequence:

1. `WindowLoaded()` - Sets up sorting and DPI settings
2. `WindowRendered()` - Creates initial ViewModel from command line or current directory  
3. `InitPreviewPane()` - Sets up preview worker and default viewer
4. `InitDirectoryChangesWatcher()` - Configures file system monitoring

### Settings Persistence

The application uses `Settings.Default` for persistent configuration:

| Setting | Purpose |
|---------|---------|
| `winTop`, `winLeft`, `winWidth`, `winHeight` | Window position and size |
| `lvSortColumn`, `lvSortDirection` | List view sorting preferences |
| `appLastDirectory` | Last accessed directory |
| `appRecentFiles` | Recent file list (max 9 items) |
| `appTextEncoding` | Default text encoding for preview |

The `SaveSettings()` method is called during window close to persist user preferences.

Sources: [GUI/MainWindow.xaml.cs:91-117](), [GUI/MainWindow.xaml.cs:140-182](), [GUI/MainWindow.xaml.cs:239-269]()

### Resource Management

The application properly manages resources through:
- `IDisposable` implementation for operation classes
- Audio device cleanup in `OnClosing()`
- File stream disposal in preview operations
- Background worker cancellation support

Sources: [GUI/MainWindow.xaml.cs:140-154](), [GUI/GarExtract.cs:431-446](), [GUI/ImagePreview.cs:189-201]()

---

# Page: GUI Application

# GUI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/CreateArchive.xaml.cs](GUI/CreateArchive.xaml.cs)
- [GUI/GarConvert.cs](GUI/GarConvert.cs)
- [GUI/GarExtract.cs](GUI/GarExtract.cs)
- [GUI/ImagePreview.cs](GUI/ImagePreview.cs)
- [GUI/MainWindow.xaml](GUI/MainWindow.xaml)
- [GUI/MainWindow.xaml.cs](GUI/MainWindow.xaml.cs)
- [GUI/Shell.cs](GUI/Shell.cs)
- [GUI/Strings/guiStrings.Designer.cs](GUI/Strings/guiStrings.Designer.cs)
- [GUI/Strings/guiStrings.ja-JP.resx](GUI/Strings/guiStrings.ja-JP.resx)
- [GUI/Strings/guiStrings.ko-KR.resx](GUI/Strings/guiStrings.ko-KR.resx)
- [GUI/Strings/guiStrings.resx](GUI/Strings/guiStrings.resx)
- [GUI/Strings/guiStrings.ru-RU.resx](GUI/Strings/guiStrings.ru-RU.resx)
- [GUI/Strings/guiStrings.zh-Hans.resx](GUI/Strings/guiStrings.zh-Hans.resx)

</details>



This page documents the main user interface application for GARbro, implemented as a WPF (Windows Presentation Foundation) desktop application. It covers the primary window structure, file operations, preview systems, and user interaction patterns. For configuration and localization details, see [Configuration and Localization](#3.2).

## Main Window Architecture

The GUI application is built around the `MainWindow` class which serves as the primary interface for browsing and manipulating game resource files. The window integrates with the Virtual File System to provide seamless access to both physical directories and archive contents.

```mermaid
graph TB
    MainWindow["MainWindow.xaml.cs<br/>Primary UI Controller"]
    XAML["MainWindow.xaml<br/>UI Layout Definition"]
    ViewModel["DirectoryViewModel<br/>Data Binding Layer"]
    VFS["Virtual File System<br/>File Access Abstraction"]
    
    subgraph "UI Components"
        ListView["CurrentDirectory ListView<br/>File Browser"]
        PreviewPane["PreviewPane Grid<br/>Content Display"]
        Toolbar["MainToolBar<br/>Navigation & Actions"]
        StatusBar["AppStatusBar<br/>Status Information"]
    end
    
    subgraph "View Models"
        EntryViewModel["EntryViewModel<br/>File Entry Wrapper"]
        DirectoryPosition["DirectoryPosition<br/>Navigation State"]
    end
    
    MainWindow --> XAML
    MainWindow --> ViewModel
    MainWindow --> VFS
    ViewModel --> EntryViewModel
    ListView --> EntryViewModel
    MainWindow --> DirectoryPosition
    
    XAML --> ListView
    XAML --> PreviewPane
    XAML --> Toolbar
    XAML --> StatusBar
```

Sources: [GUI/MainWindow.xaml.cs:53-89](), [GUI/MainWindow.xaml:1-16](), [GUI/MainWindow.xaml.cs:274-306]()

### Core Window Properties

The `MainWindow` class maintains several key properties for application state:

| Property | Type | Purpose |
|----------|------|---------|
| `ViewModel` | `DirectoryViewModel` | Current directory contents and metadata |
| `ActiveViewer` | `UIElement` | Currently active preview component |
| `CurrentPath` | `string` | Path to currently viewed location |
| `SortMode` | `string` | Current file sorting criteria |

Sources: [GUI/MainWindow.xaml.cs:275-306](), [GUI/MainWindow.xaml.cs:515-522](), [GUI/MainWindow.xaml.cs:763]()

## File Operations System

The GUI provides comprehensive file operation capabilities through specialized operation classes that handle extraction, conversion, and archive creation.

```mermaid
graph LR
    subgraph "Operation Commands"
        ExtractCmd["ExtractItemExec<br/>F4 Key Binding"]
        ConvertCmd["ConvertMediaExec<br/>F6 Key Binding"]
        CreateCmd["CreateArchiveExec<br/>F3 Key Binding"]
    end
    
    subgraph "Operation Handlers"
        GarExtract["GarExtract<br/>File Extraction Engine"]
        GarConvert["GarConvertMedia<br/>Media Conversion Engine"]
        CreateArchive["CreateArchiveDialog<br/>Archive Creation UI"]
    end
    
    subgraph "Progress Tracking"
        ProgressDialog["ProgressDialog<br/>Operation Progress UI"]
        ErrorDialogs["FileErrorDialog<br/>FileExistsDialog<br/>Error Handling"]
    end
    
    ExtractCmd --> GarExtract
    ConvertCmd --> GarConvert
    CreateCmd --> CreateArchive
    
    GarExtract --> ProgressDialog
    GarConvert --> ProgressDialog
    GarExtract --> ErrorDialogs
    GarConvert --> ErrorDialogs
```

Sources: [GUI/MainWindow.xaml.cs:889-905](), [GUI/GarExtract.cs:105-144](), [GUI/GarConvert.cs:109-137]()

### Extraction Operations

The `GarExtract` class handles file extraction from archives with support for format conversion and selective extraction:

```mermaid
graph TD
    ExtractStart["ExtractItemExec<br/>Command Handler"]
    
    subgraph "Extraction Types"
        ExtractAll["ExtractAll()<br/>Complete Archive"]
        ExtractSelected["Extract(entry)<br/>Selected Files"]
    end
    
    subgraph "Processing Pipeline"
        FilterFiles["File Type Filtering<br/>Images/Audio/Scripts"]
        ConvertImages["Image Format Conversion<br/>Target Format Selection"]
        ConvertAudio["Audio Format Conversion<br/>WAV/MP3/OGG Output"]
        ExtractRaw["Raw File Extraction<br/>Direct Copy"]
    end
    
    subgraph "Error Handling"
        ErrorDialog["Error Dialog Display"]
        SkipContinue["Skip/Continue Options"]
        IgnoreErrors["Ignore Errors Flag"]
    end
    
    ExtractStart --> ExtractAll
    ExtractStart --> ExtractSelected
    
    ExtractAll --> FilterFiles
    ExtractSelected --> FilterFiles
    
    FilterFiles --> ConvertImages
    FilterFiles --> ConvertAudio
    FilterFiles --> ExtractRaw
    
    ConvertImages --> ErrorDialog
    ConvertAudio --> ErrorDialog
    ExtractRaw --> ErrorDialog
    
    ErrorDialog --> SkipContinue
    ErrorDialog --> IgnoreErrors
```

Sources: [GUI/GarExtract.cs:164-194](), [GUI/GarExtract.cs:275-321](), [GUI/GarExtract.cs:330-354]()

## Preview System

The preview system provides real-time content viewing for images, text files, and audio files through a modular viewer architecture.

```mermaid
graph TB
    PreviewEntry["PreviewEntry(entry)<br/>Preview Trigger"]
    
    subgraph "Preview Components"
        ImageView["ImageView ScrollViewer<br/>Image Display"]
        TextView["TextView RichTextBox<br/>Text Display"]
        AudioDevice["AudioDevice WaveOutEvent<br/>Audio Playback"]
    end
    
    subgraph "Content Processors"
        ImageLoader["LoadPreviewImage()<br/>Background Worker"]
        TextLoader["LoadPreviewText()<br/>Encoding Detection"]
        AudioProcessor["PlayFile()<br/>Audio Format Handler"]
    end
    
    subgraph "Format Detection"
        ImageFormats["VFS.OpenImage()<br/>Image Format Catalog"]
        TextDetection["TextView.IsTextFile()<br/>Text File Detection"]
        AudioFormats["AudioFormat.Read()<br/>Audio Format Catalog"]
    end
    
    PreviewEntry --> ImageLoader
    PreviewEntry --> TextLoader
    PreviewEntry --> AudioProcessor
    
    ImageLoader --> ImageFormats
    TextLoader --> TextDetection
    AudioProcessor --> AudioFormats
    
    ImageFormats --> ImageView
    TextDetection --> TextView
    AudioFormats --> AudioDevice
```

Sources: [GUI/ImagePreview.cs:140-187](), [GUI/ImagePreview.cs:203-235](), [GUI/MainWindow.xaml.cs:984-1033]()

### Image Preview Processing

The image preview system handles format conversion, DPI normalization, and scaling:

```mermaid
graph LR
    ImageEntry["Image Entry Selected"]
    
    subgraph "Image Processing Pipeline"
        OpenImage["VFS.OpenImage(entry)<br/>Format Detection & Load"]
        DPIFix["DPI Normalization<br/>Desktop.DpiX/DpiY"]
        Scaling["Image Scaling<br/>DownScaleImage Setting"]
        Display["ImageCanvas.Source<br/>WPF Image Display"]
    end
    
    subgraph "Scaling Options"
        FitWindow["Fit to Window<br/>Stretch.Uniform"]
        ActualSize["Actual Size<br/>Stretch.None"]
        AutoScale["Auto Scale<br/>Size-based Decision"]
    end
    
    ImageEntry --> OpenImage
    OpenImage --> DPIFix
    DPIFix --> Scaling
    Scaling --> Display
    
    Scaling --> FitWindow
    Scaling --> ActualSize
    Scaling --> AutoScale
```

Sources: [GUI/ImagePreview.cs:237-277](), [GUI/ImagePreview.cs:322-339](), [GUI/ImagePreview.cs:304-320]()

## Navigation and History System

The application implements a comprehensive navigation system with history tracking and breadcrumb navigation.

```mermaid
graph TB
    subgraph "Navigation State"
        CurrentPos["GetCurrentPosition()<br/>Current Directory State"]
        HistoryStack["HistoryStack<DirectoryPosition><br/>Navigation History"]
        DirectoryPos["DirectoryPosition<br/>Path + Selected Item"]
    end
    
    subgraph "Navigation Commands"
        GoBack["GoBackExec<br/>History Backward"]
        GoForward["GoForwardExec<br/>History Forward"]
        OpenItem["OpenItemExec<br/>Enter Directory/File"]
        PathInput["PathLine AutoCompleteBox<br/>Direct Path Entry"]
    end
    
    subgraph "Path Management"
        VFSPath["VFS.FullPath<br/>Virtual File System Path"]
        ViewModel["DirectoryViewModel.Path<br/>Display Path Components"]
        Breadcrumb["Path Breadcrumb Display<br/>Toolbar Navigation"]
    end
    
    CurrentPos --> HistoryStack
    HistoryStack --> DirectoryPos
    
    GoBack --> HistoryStack
    GoForward --> HistoryStack
    OpenItem --> CurrentPos
    PathInput --> VFSPath
    
    VFSPath --> ViewModel
    ViewModel --> Breadcrumb
```

Sources: [GUI/MainWindow.xaml.cs:761-831](), [GUI/MainWindow.xaml.cs:796-807](), [GUI/MainWindow.xaml.cs:737-759]()

## Audio Playback System

The GUI includes integrated audio playback capabilities using NAudio for various game audio formats.

```mermaid
graph LR
    AudioEntry["Audio File Selected"]
    
    subgraph "Audio Pipeline"
        AudioRead["AudioFormat.Read()<br/>Format Detection"]
        WaveStream["WaveStreamImpl<br/>Audio Stream Wrapper"]
        AudioDevice["WaveOutEvent<br/>NAudio Playback Device"]
        PlaybackUI["Playback Control UI<br/>Stop Button in Status Bar"]
    end
    
    subgraph "Format Handling"
        FormatCatalog["FormatCatalog.Instance<br/>Audio Format Registry"]
        SampleProvider["ToSampleProvider()<br/>Sample Rate Conversion"]
        DirectPlay["Direct Audio Stream<br/>Native Format"]
    end
    
    AudioEntry --> AudioRead
    AudioRead --> FormatCatalog
    AudioRead --> WaveStream
    
    WaveStream --> SampleProvider
    WaveStream --> DirectPlay
    
    SampleProvider --> AudioDevice
    DirectPlay --> AudioDevice
    AudioDevice --> PlaybackUI
```

Sources: [GUI/MainWindow.xaml.cs:984-1033](), [GUI/MainWindow.xaml.cs:958-982](), [GUI/MainWindow.xaml.cs:1035-1053]()

## User Interface Components

The main window consists of several key UI components that provide file browsing, preview, and operation capabilities.

### ListView File Browser

The primary file browser uses a `ListViewEx` with custom sorting and selection capabilities:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `CurrentDirectory` | File listing display | Multi-select, alternating row colors, context menus |
| `GridView` columns | File information display | Name, Type, Size with custom sorting |
| `FileSystemComparer` | Custom sorting logic | Handles mixed file/directory sorting |

Sources: [GUI/MainWindow.xaml:278-362](), [GUI/MainWindow.xaml.cs:548-594]()

### Toolbar and Status Bar

```mermaid
graph LR
    subgraph "MainToolBar Components"
        BackButton["ButtonBack<br/>Navigation History"]
        ForwardButton["ButtonForward<br/>Navigation History"]
        PathLine["pathLine AutoCompleteBox<br/>Path Input"]
        RefreshButton["Refresh Button<br/>View Update"]
        EncodingChoice["EncodingChoice ComboBox<br/>Text Encoding Selection"]
    end
    
    subgraph "AppStatusBar Components"
        StatusText["appStatusText<br/>Operation Messages"]
        PlaybackControl["appPlaybackControl<br/>Audio Stop Button"]
        ResourceText["appResourceText<br/>File Information"]
    end
    
    subgraph "Context Menus"
        FileMenu["lvDirContextMenu<br/>File Operations"]
        SortMenu["sortByMenu<br/>Sorting Options"]
        TypeMenu["File Type Assignment<br/>Manual Type Override"]
    end
```

Sources: [GUI/MainWindow.xaml:217-249](), [GUI/MainWindow.xaml:252-269](), [GUI/MainWindow.xaml:74-112]()

## Localization System

The GUI supports multiple languages through a resource-based localization system with strongly-typed string access.

```mermaid
graph TB
    subgraph "Resource Files"
        BaseStrings["guiStrings.resx<br/>English Base Strings"]
        RussianStrings["guiStrings.ru-RU.resx<br/>Russian Localization"]
        ChineseStrings["guiStrings.zh-Hans.resx<br/>Chinese Localization"]
        KoreanStrings["guiStrings.ko-KR.resx<br/>Korean Localization"]
        JapaneseStrings["guiStrings.ja-JP.resx<br/>Japanese Localization"]
    end
    
    subgraph "Generated Access Layer"
        StringsDesigner["guiStrings.Designer.cs<br/>Strongly-Typed String Access"]
        ResourceManager["ResourceManager<br/>Runtime String Resolution"]
    end
    
    subgraph "UI Integration"
        XAMLBindings["XAML String Bindings<br/>{x:Static s:guiStrings.Property}"]
        CodeReferences["C# String References<br/>guiStrings.PropertyName"]
    end
    
    BaseStrings --> StringsDesigner
    RussianStrings --> ResourceManager
    ChineseStrings --> ResourceManager
    KoreanStrings --> ResourceManager
    JapaneseStrings --> ResourceManager
    
    StringsDesigner --> ResourceManager
    ResourceManager --> XAMLBindings
    ResourceManager --> CodeReferences
```

Sources: [GUI/Strings/guiStrings.Designer.cs:25-62](), [GUI/MainWindow.xaml:119-136](), [GUI/Strings/guiStrings.resx:120-600]()

The localization system provides over 200 localized strings covering all UI elements, messages, and dialogs, with automatic culture detection and fallback to English for missing translations.

Sources: [GUI/Strings/guiStrings.ko-KR.resx:120-566](), [GUI/Strings/guiStrings.zh-Hans.resx:120-563](), [GUI/Strings/guiStrings.ru-RU.resx:120-500]()

---

# Page: Configuration and Localization

# Configuration and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/ArcFormats.csproj](ArcFormats/ArcFormats.csproj)
- [ArcFormats/Properties/Settings.Designer.cs](ArcFormats/Properties/Settings.Designer.cs)
- [ArcFormats/Properties/Settings.settings](ArcFormats/Properties/Settings.settings)
- [ArcFormats/Strings/arcStrings.Designer.cs](ArcFormats/Strings/arcStrings.Designer.cs)
- [ArcFormats/Strings/arcStrings.ja-JP.resx](ArcFormats/Strings/arcStrings.ja-JP.resx)
- [ArcFormats/Strings/arcStrings.ko-KR.resx](ArcFormats/Strings/arcStrings.ko-KR.resx)
- [ArcFormats/Strings/arcStrings.resx](ArcFormats/Strings/arcStrings.resx)
- [ArcFormats/Strings/arcStrings.ru-RU.resx](ArcFormats/Strings/arcStrings.ru-RU.resx)
- [ArcFormats/Strings/arcStrings.zh-Hans.resx](ArcFormats/Strings/arcStrings.zh-Hans.resx)
- [ArcFormats/app.config](ArcFormats/app.config)

</details>



This document covers GARbro's configuration management and localization systems, which provide persistent user settings storage and multi-language support across the application. The configuration system manages format-specific encryption schemes, user preferences, and archive creation parameters, while the localization system supports five languages through .NET resource files.

For information about the main application user interface, see [GUI Application](#3.1). For details about format handler implementations that use these settings, see [ArcFormats Main Library](#4.1).

## Configuration Management Architecture

GARbro uses the standard .NET application settings framework to manage user preferences and format-specific parameters. The system persists settings in the user's application data directory and provides strongly-typed access through auto-generated classes.

```mermaid
graph TB
    subgraph "Configuration Files"
        AppConfig["app.config<br/>XML Configuration"]
        SettingsFile["Settings.settings<br/>Designer Definition"]
    end
    
    subgraph "Generated Classes"
        SettingsDesigner["Settings.Designer.cs<br/>Strongly-typed Access"]
        SettingsClass["Settings Class<br/>ApplicationSettingsBase"]
    end
    
    subgraph "Runtime Usage"
        FormatHandlers["Format Handlers<br/>Access Settings via Properties"]
        UserInterface["GUI Components<br/>Bind to Settings"]
    end
    
    AppConfig --> SettingsClass
    SettingsFile --> SettingsDesigner
    SettingsDesigner --> SettingsClass
    SettingsClass --> FormatHandlers
    SettingsClass --> UserInterface
    
    style AppConfig fill:#f9f9f9
    style SettingsDesigner fill:#e8f4fd
    style FormatHandlers fill:#e8f5e8
```

**Configuration System Architecture**

Sources: [ArcFormats/app.config:1-237](), [ArcFormats/Properties/Settings.Designer.cs:1-587](), [ArcFormats/Properties/Settings.settings:1-204]()

## Localization Architecture

The localization system uses .NET resource files (`.resx`) to provide multi-language support. Each supported language has its own resource file, with fallback to the base English resources for untranslated strings.

```mermaid
graph TB
    subgraph "Resource Files"
        BaseResx["arcStrings.resx<br/>English Base Resources"]
        RussianResx["arcStrings.ru-RU.resx<br/>Russian Translations"]
        KoreanResx["arcStrings.ko-KR.resx<br/>Korean Translations"]
        ChineseResx["arcStrings.zh-Hans.resx<br/>Chinese Simplified"]
        JapaneseResx["arcStrings.ja-JP.resx<br/>Japanese Translations"]
    end
    
    subgraph "Generated Access Layer"
        StringsDesigner["arcStrings.Designer.cs<br/>Strongly-typed String Access"]
        ResourceManager["ResourceManager<br/>Runtime String Resolution"]
    end
    
    subgraph "Application Usage"
        UIComponents["UI Components<br/>Display Localized Text"]
        ValidationMessages["Validation Messages<br/>Error/Status Text"]
        FormatDescriptions["Format Descriptions<br/>Archive Type Names"]
    end
    
    BaseResx --> StringsDesigner
    RussianResx --> ResourceManager
    KoreanResx --> ResourceManager
    ChineseResx --> ResourceManager
    JapaneseResx --> ResourceManager
    
    StringsDesigner --> ResourceManager
    ResourceManager --> UIComponents
    ResourceManager --> ValidationMessages
    ResourceManager --> FormatDescriptions
    
    style BaseResx fill:#f9f9f9
    style StringsDesigner fill:#e8f4fd
    style UIComponents fill:#e8f5e8
```

**Localization System Architecture**

Sources: [ArcFormats/Strings/arcStrings.resx:1-404](), [ArcFormats/Strings/arcStrings.Designer.cs:1-700](), [ArcFormats/Strings/arcStrings.ru-RU.resx:1-359]()

## Settings Categories

The configuration system organizes settings into logical categories based on archive formats and application features. Each category contains format-specific encryption schemes, keys, and operational parameters.

| Category | Purpose | Example Settings |
|----------|---------|------------------|
| **Archive Encryption** | Format-specific encryption schemes and keys | `XP3Scheme`, `NPAScheme`, `WARCScheme` |
| **Compression Options** | Archive creation compression settings | `XP3CompressHeader`, `NPACompressContents` |
| **Encoding Settings** | Character encoding for file names | `SGFileNameEncoding`, `ZIPEncodingCP` |
| **Authentication** | Passwords and passphrases for encrypted archives | `NSAPassword`, `KCAPPassPhrase` |
| **Format Versions** | Version numbers for archive creation | `XP3Version`, `YPFVersion` |
| **Application Preferences** | General application behavior settings | `RCTOverlayFrames`, `OGGFixCrc` |

**Settings Organization by Category**

Sources: [ArcFormats/Properties/Settings.settings:5-203]()

## Format-Specific Configuration

Many settings are tied to specific archive formats and their encryption schemes. Format handlers access these settings through the `Settings.Default` singleton to determine how to process archives.

```mermaid
graph LR
    subgraph "KiriKiri XP3 Settings"
        XP3Scheme["XP3Scheme<br/>Encryption Method"]
        XP3Version["XP3Version<br/>Archive Version"]
        XP3Compress["XP3CompressHeader<br/>XP3CompressContents"]
    end
    
    subgraph "Nitro+ NPA Settings"
        NPAScheme["NPAScheme<br/>Encryption Method"]
        NPAKeys["NPAKey1, NPAKey2<br/>Encryption Keys"]
        NPACompress["NPACompressContents<br/>Compression Option"]
    end
    
    subgraph "ShiinaRio WARC Settings"
        WARCScheme["WARCScheme<br/>Encryption Method"]
        ARCNameLength["ARCNameLength<br/>Filename Length Limit"]
    end
    
    subgraph "CatSystem INT Settings"
        INTEncryption["INTEncryption<br/>IntEncryptionInfo Object"]
    end
    
    subgraph "Access Pattern"
        SettingsDefault["Settings.Default<br/>Singleton Instance"]
        FormatHandler["Format Handler<br/>Reads Settings"]
    end
    
    XP3Scheme --> SettingsDefault
    NPAScheme --> SettingsDefault
    WARCScheme --> SettingsDefault
    INTEncryption --> SettingsDefault
    SettingsDefault --> FormatHandler
    
    style SettingsDefault fill:#e8f4fd
    style FormatHandler fill:#e8f5e8
```

**Format-Specific Settings Access Pattern**

Sources: [ArcFormats/Properties/Settings.Designer.cs:29-70](), [ArcFormats/app.config:10-204]()

## Resource String Access Patterns

The localization system provides strongly-typed access to translated strings through the `arcStrings` class. This ensures compile-time safety and IntelliSense support for all localized text.

```mermaid
graph TB
    subgraph "String Categories"
        ErrorMessages["Error Messages<br/>MsgFileNameTooLong<br/>MsgInvalidVersion<br/>MsgEncNotImplemented"]
        UILabels["UI Labels<br/>LabelPassphrase<br/>LabelScheme<br/>LabelEncScheme"]
        FormatDescriptions["Format Descriptions<br/>XP3Description<br/>NPADescription<br/>NSADescription"]
        ValidationText["Validation Text<br/>INTKeyRequirement<br/>TooltipHex<br/>ArcHex32Bit"]
    end
    
    subgraph "Access Methods"
        DirectAccess["arcStrings.PropertyName<br/>Direct Property Access"]
        CultureSpecific["arcStrings.Culture<br/>Set Current Culture"]
        ResourceManager["arcStrings.ResourceManager<br/>Runtime Resolution"]
    end
    
    subgraph "Localized Output"
        EnglishText["English Text<br/>Default Fallback"]
        TranslatedText["Translated Text<br/>Culture-Specific"]
    end
    
    ErrorMessages --> DirectAccess
    UILabels --> DirectAccess
    FormatDescriptions --> DirectAccess
    ValidationText --> DirectAccess
    
    DirectAccess --> ResourceManager
    CultureSpecific --> ResourceManager
    ResourceManager --> EnglishText
    ResourceManager --> TranslatedText
    
    style DirectAccess fill:#e8f4fd
    style ResourceManager fill:#f9f9f9
```

**Resource String Access and Resolution**

Sources: [ArcFormats/Strings/arcStrings.Designer.cs:39-700]()

## Integration with Format Handlers

Format handlers integrate with the configuration system by reading appropriate settings before processing archives. The settings determine encryption schemes, compression options, and other format-specific behaviors.

Example integration patterns:

- **Encryption Scheme Selection**: Format handlers check `Settings.Default.FormatScheme` to determine which encryption method to use
- **Key Management**: Encryption keys are retrieved from settings like `Settings.Default.NPAKey1` and `Settings.Default.NPAKey2`
- **User Preferences**: Operational preferences like `Settings.Default.XP3RetainStructure` affect archive creation behavior
- **Encoding Configuration**: Character encoding settings like `Settings.Default.ZIPEncodingCP` control filename interpretation

The configuration system ensures that user preferences persist across application sessions and that format handlers can access the necessary parameters for proper archive processing.

Sources: [ArcFormats/Properties/Settings.Designer.cs:26-587](), [ArcFormats/app.config:8-206]()

---

# Page: Format Handling Libraries

# Format Handling Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/ArcFormats.csproj](ArcFormats/ArcFormats.csproj)
- [ArcFormats/Properties/Settings.Designer.cs](ArcFormats/Properties/Settings.Designer.cs)
- [ArcFormats/Properties/Settings.settings](ArcFormats/Properties/Settings.settings)
- [ArcFormats/Strings/arcStrings.Designer.cs](ArcFormats/Strings/arcStrings.Designer.cs)
- [ArcFormats/Strings/arcStrings.ja-JP.resx](ArcFormats/Strings/arcStrings.ja-JP.resx)
- [ArcFormats/Strings/arcStrings.ko-KR.resx](ArcFormats/Strings/arcStrings.ko-KR.resx)
- [ArcFormats/Strings/arcStrings.resx](ArcFormats/Strings/arcStrings.resx)
- [ArcFormats/Strings/arcStrings.ru-RU.resx](ArcFormats/Strings/arcStrings.ru-RU.resx)
- [ArcFormats/Strings/arcStrings.zh-Hans.resx](ArcFormats/Strings/arcStrings.zh-Hans.resx)
- [ArcFormats/app.config](ArcFormats/app.config)

</details>



This document covers the modular format support system that enables GARbro to handle game resource files from hundreds of different game engines and companies. The format handling libraries provide a plugin-based architecture for discovering, registering, and implementing support for various archive, image, audio, and script formats.

For information about the core resource abstractions and interfaces, see [GameRes Core Library](#2.1). For details about specific major format implementations, see [Major Format Systems](#5).

## Library Architecture Overview

The format handling system is built on a modular plugin architecture using the Managed Extensibility Framework (MEF) for automatic discovery and composition of format handlers.

```mermaid
graph TB
    subgraph "MEF Container System"
        MEF["System.ComponentModel.Composition"]
        FormatCatalog["FormatCatalog"]
        Composition["CompositionContainer"]
    end
    
    subgraph "Format Libraries"
        ArcFormats["ArcFormats.dll<br/>Main Format Library"]
        Legacy["Legacy.dll<br/>Historical Formats"]
        Experimental["Experimental.dll<br/>Experimental Support"]
    end
    
    subgraph "Format Exports"
        ArchiveFormats["[Export(typeof(ArchiveFormat))]<br/>Archive Handlers"]
        ImageFormats["[Export(typeof(ImageFormat))]<br/>Image Decoders"]
        AudioFormats["[Export(typeof(AudioFormat))]<br/>Audio Decoders"]
        ScriptFormats["[Export(typeof(ScriptFormat))]<br/>Script Processors"]
    end
    
    subgraph "Configuration System"
        Settings["Properties.Settings"]
        AppConfig["app.config"]
        Schemes["Encryption Schemes"]
    end
    
    MEF --> FormatCatalog
    FormatCatalog --> Composition
    
    ArcFormats --> ArchiveFormats
    ArcFormats --> ImageFormats
    ArcFormats --> AudioFormats
    ArcFormats --> ScriptFormats
    
    Legacy --> ArchiveFormats
    Legacy --> ImageFormats
    Legacy --> AudioFormats
    
    Experimental --> ArchiveFormats
    Experimental --> ImageFormats
    
    Settings --> ArcFormats
    AppConfig --> Settings
    Schemes --> ArcFormats
```

Sources: [ArcFormats/ArcFormats.csproj:1-88](), [ArcFormats/app.config:1-237](), [ArcFormats/Properties/Settings.Designer.cs:1-25]()

## Main Format Libraries

The system consists of three primary libraries, each serving different purposes and maturity levels:

| Library | Purpose | Import Level | File Count |
|---------|---------|--------------|------------|
| `ArcFormats.dll` | Production-ready format support | Core | 800+ files |
| `Legacy.dll` | Historical and PC-98 era formats | Secondary | 100+ files |
| `Experimental.dll` | Experimental and unstable formats | Optional | Variable |

### ArcFormats Main Library

The primary format library containing stable implementations for modern game engines. The project structure organizes formats by company or engine:

```mermaid
graph LR
    subgraph "ArcFormats Organization"
        Companies["Company Directories"]
        Abel["Abel/"]
        Cyberworks["Cyberworks/"]
        KiriKiri["KiriKiri/"]
        Unity["Unity/"]
        Many["50+ Other Directories"]
    end
    
    subgraph "Format Types per Directory"
        Archives["ArcXXX.cs<br/>Archive Formats"]
        Images["ImageXXX.cs<br/>Image Formats"]
        Audio["AudioXXX.cs<br/>Audio Formats"]
        Widgets["WidgetXXX.xaml<br/>UI Controls"]
    end
    
    Companies --> Abel
    Companies --> Cyberworks
    Companies --> KiriKiri
    Companies --> Unity
    Companies --> Many
    
    Abel --> Archives
    Cyberworks --> Archives
    KiriKiri --> Archives
    Unity --> Archives
    
    Archives --> Images
    Archives --> Audio
    Archives --> Widgets
```

Sources: [ArcFormats/ArcFormats.csproj:89-1036]()

## Format Discovery and Registration

The MEF-based discovery system automatically finds and registers format handlers at runtime through attribute-based exports:

```mermaid
graph TB
    subgraph "MEF Export Attributes"
        ExportArchive["[Export(typeof(ArchiveFormat))]"]
        ExportImage["[Export(typeof(ImageFormat))]"]
        ExportAudio["[Export(typeof(AudioFormat))]"]
        ExportScript["[Export(typeof(ScriptFormat))]"]
    end
    
    subgraph "Format Implementation Classes"
        XP3Opener["XP3Opener : ArchiveFormat"]
        PngFormat["PngFormat : ImageFormat"]
        OggAudio["OggAudio : AudioFormat"]
        TjsScript["TjsScript : ScriptFormat"]
    end
    
    subgraph "Registration Process"
        Scan["Assembly Scanning"]
        Instantiate["Format Instantiation"]
        Register["FormatCatalog.Register()"]
        Available["Available Formats"]
    end
    
    ExportArchive --> XP3Opener
    ExportImage --> PngFormat
    ExportAudio --> OggAudio
    ExportScript --> TjsScript
    
    XP3Opener --> Scan
    PngFormat --> Scan
    OggAudio --> Scan
    TjsScript --> Scan
    
    Scan --> Instantiate
    Instantiate --> Register
    Register --> Available
```

The discovery process enables automatic format detection through signature matching and priority-based selection of the most appropriate handler for each file type.

Sources: [ArcFormats/ArcFormats.csproj:67](), MEF exports throughout format implementation files

## Configuration System

The format libraries use a comprehensive configuration system to manage encryption schemes, format-specific settings, and user preferences:

### Settings Architecture

```mermaid
graph TB
    subgraph "Configuration Files"
        AppConfig["app.config<br/>XML Configuration"]
        SettingsFile["Settings.settings<br/>Design-time Settings"]
        Designer["Settings.Designer.cs<br/>Generated Code"]
    end
    
    subgraph "Settings Categories"
        Encryption["Encryption Schemes<br/>XP3Scheme, NPAScheme, etc."]
        Compression["Compression Options<br/>XP3CompressHeader, etc."]
        Encoding["Text Encoding<br/>SGFileNameEncoding, etc."]
        GameSpecific["Game-Specific Keys<br/>YPFKey, RPAKey, etc."]
    end
    
    subgraph "Runtime Access"
        Properties["Properties.Settings.Default"]
        TypedAccess["Strongly-typed Properties"]
        Validation["Setting Validation"]
    end
    
    AppConfig --> Designer
    SettingsFile --> Designer
    Designer --> Properties
    
    Properties --> Encryption
    Properties --> Compression
    Properties --> Encoding
    Properties --> GameSpecific
    
    Encryption --> TypedAccess
    Compression --> TypedAccess
    Encoding --> TypedAccess
    GameSpecific --> TypedAccess
    
    TypedAccess --> Validation
```

### Key Configuration Categories

| Category | Example Settings | Purpose |
|----------|------------------|---------|
| Encryption Schemes | `XP3Scheme`, `NPAScheme`, `WARCScheme` | Format-specific encryption methods |
| Compression | `XP3CompressHeader`, `NPACompressContents` | Archive creation options |
| Encoding | `SGFileNameEncoding`, `ZIPEncodingCP` | Text encoding for file names |
| Game Keys | `YPFKey`, `RPAKey`, `DPKKey1`, `DPKKey2` | Numeric encryption keys |

Sources: [ArcFormats/app.config:8-206](), [ArcFormats/Properties/Settings.Designer.cs:26-587](), [ArcFormats/Properties/Settings.settings:4-203]()

## Localization Support

The format libraries include comprehensive localization support for user interface elements and error messages:

### Resource Structure

```mermaid
graph LR
    subgraph "Resource Files"
        Base["arcStrings.resx<br/>English Base"]
        Russian["arcStrings.ru-RU.resx"]
        Korean["arcStrings.ko-KR.resx"]
        Chinese["arcStrings.zh-Hans.resx"]
        Japanese["arcStrings.ja-JP.resx"]
    end
    
    subgraph "Generated Access"
        Designer["arcStrings.Designer.cs<br/>Strongly-typed Access"]
        ResourceManager["ResourceManager"]
        CultureInfo["CultureInfo Support"]
    end
    
    subgraph "Usage Categories"
        Descriptions["Format Descriptions"]
        Messages["User Messages"]
        UILabels["UI Labels"]
        Validation["Validation Messages"]
    end
    
    Base --> Designer
    Russian --> Designer
    Korean --> Designer
    Chinese --> Designer
    Japanese --> Designer
    
    Designer --> ResourceManager
    ResourceManager --> CultureInfo
    
    Designer --> Descriptions
    Designer --> Messages
    Designer --> UILabels
    Designer --> Validation
```

### Localized Content Types

The localization system covers several categories of user-facing content:

- **Format Descriptions**: Human-readable descriptions of archive and image formats
- **Configuration UI**: Labels and tooltips for encryption scheme selection dialogs
- **Error Messages**: User-friendly error messages for common failure scenarios
- **Progress Indicators**: Status messages during archive creation and extraction

Sources: [ArcFormats/Strings/arcStrings.resx:120-404](), [ArcFormats/Strings/arcStrings.Designer.cs:25-700](), [ArcFormats/Strings/arcStrings.ru-RU.resx:120-359](), [ArcFormats/Strings/arcStrings.ko-KR.resx:120-406](), [ArcFormats/Strings/arcStrings.zh-Hans.resx:120-402](), [ArcFormats/Strings/arcStrings.ja-JP.resx:120-504]()

## Format Implementation Structure

Individual format implementations follow consistent patterns for integration with the plugin system:

### Common Implementation Pattern

```mermaid
graph TB
    subgraph "Base Classes"
        ArchiveFormat["ArchiveFormat"]
        ImageFormat["ImageFormat"]
        AudioFormat["AudioFormat"]
    end
    
    subgraph "Implementation Requirements"
        MEFExport["[Export] Attribute"]
        Signature["File Signature Check"]
        TryOpen["TryOpen() Method"]
        Metadata["Format Metadata"]
    end
    
    subgraph "Optional Features"
        Encryption["Encryption Support"]
        Compression["Compression Handling"]
        Creation["Archive Creation"]
        UIWidget["Configuration Widget"]
    end
    
    ArchiveFormat --> MEFExport
    ImageFormat --> MEFExport
    AudioFormat --> MEFExport
    
    MEFExport --> Signature
    Signature --> TryOpen
    TryOpen --> Metadata
    
    Metadata --> Encryption
    Metadata --> Compression
    Metadata --> Creation
    Metadata --> UIWidget
```

Each format implementation provides:
- **MEF Export Attribute**: Enables automatic discovery
- **Signature Detection**: File header pattern matching
- **Format-specific Logic**: Parsing and extraction algorithms
- **Configuration Integration**: Access to user settings and encryption schemes

Sources: Format implementation files throughout [ArcFormats/ArcFormats.csproj:89-1036]()

---

# Page: ArcFormats Main Library

# ArcFormats Main Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/ArcFormats.csproj](ArcFormats/ArcFormats.csproj)
- [ArcFormats/Properties/Settings.Designer.cs](ArcFormats/Properties/Settings.Designer.cs)
- [ArcFormats/Properties/Settings.settings](ArcFormats/Properties/Settings.settings)
- [ArcFormats/Strings/arcStrings.Designer.cs](ArcFormats/Strings/arcStrings.Designer.cs)
- [ArcFormats/Strings/arcStrings.ja-JP.resx](ArcFormats/Strings/arcStrings.ja-JP.resx)
- [ArcFormats/Strings/arcStrings.ko-KR.resx](ArcFormats/Strings/arcStrings.ko-KR.resx)
- [ArcFormats/Strings/arcStrings.resx](ArcFormats/Strings/arcStrings.resx)
- [ArcFormats/Strings/arcStrings.ru-RU.resx](ArcFormats/Strings/arcStrings.ru-RU.resx)
- [ArcFormats/Strings/arcStrings.zh-Hans.resx](ArcFormats/Strings/arcStrings.zh-Hans.resx)
- [ArcFormats/app.config](ArcFormats/app.config)

</details>



The ArcFormats library (`ArcFormats.dll`) serves as the primary format handling engine for GARbro, implementing support for over 50 different game engine archive and resource formats. This library uses the Managed Extensibility Framework (MEF) to provide a modular, extensible plugin architecture for format discovery and handling.

For information about the core resource abstractions and interfaces, see [GameRes Core Library](#2.1). For details about legacy format support, see [Legacy Formats Module](#4.2).

## MEF Plugin Architecture

The ArcFormats library is built around Microsoft's Managed Extensibility Framework (MEF), which enables dynamic discovery and composition of format handlers at runtime. This architecture allows the library to automatically detect and load all available format implementations without requiring explicit registration.

### Plugin Discovery System

```mermaid
graph TD
    MEF["MEF Container"] --> Discovery["Format Discovery"]
    Discovery --> ArchiveExp["[Export(typeof(ArchiveFormat))]"]
    Discovery --> ImageExp["[Export(typeof(ImageFormat))]"] 
    Discovery --> AudioExp["[Export(typeof(AudioFormat))]"]
    Discovery --> ScriptExp["[Export(typeof(ScriptFormat))]"]
    
    ArchiveExp --> ArcImpl["Archive Implementations"]
    ImageExp --> ImgImpl["Image Implementations"]
    AudioExp --> AudioImpl["Audio Implementations"]
    ScriptExp --> ScriptImpl["Script Implementations"]
    
    ArcImpl --> FormatCatalog["FormatCatalog"]
    ImgImpl --> FormatCatalog
    AudioImpl --> FormatCatalog
    ScriptImpl --> FormatCatalog
    
    FormatCatalog --> FindFormats["FindFormats()"]
    FormatCatalog --> TryOpen["TryOpen()"]
```

Sources: [ArcFormats/ArcFormats.csproj:67]()

### Format Export Attributes

Format implementations use MEF export attributes to declare their capabilities:

```mermaid
graph LR
    subgraph "Export Declarations"
        ArchiveAttr["[Export(typeof(ArchiveFormat))]"]
        ImageAttr["[Export(typeof(ImageFormat))]"]
        AudioAttr["[Export(typeof(AudioFormat))]"]
        ScriptAttr["[Export(typeof(ScriptFormat))]"]
    end
    
    subgraph "Format Implementations"
        XP3["Xp3Opener : ArchiveFormat"]
        TGA["TgaFormat : ImageFormat"]
        OGG["OggAudio : AudioFormat"]
        DAT["DatOpener : ArchiveFormat"]
    end
    
    ArchiveAttr --> XP3
    ArchiveAttr --> DAT
    ImageAttr --> TGA
    AudioAttr --> OGG
```

Sources: [ArcFormats/ArcFormats.csproj:89-1000]()

## Format Type Hierarchy

The library implements four primary resource type categories, each with specific responsibilities and interfaces:

### Core Format Types

```mermaid
graph TD
    ResourceFormat["ResourceFormat (Base)"] --> ArchiveFormat["ArchiveFormat"]
    ResourceFormat --> ImageFormat["ImageFormat"]
    ResourceFormat --> AudioFormat["AudioFormat"] 
    ResourceFormat --> ScriptFormat["ScriptFormat"]
    
    ArchiveFormat --> TryOpen["TryOpen(ArcView)"]
    ArchiveFormat --> Create["Create(Stream, options)"]
    
    ImageFormat --> ReadMetaData["ReadMetaData(IBinaryStream)"]
    ImageFormat --> Read["Read(IBinaryStream, ImageMetaData)"]
    
    AudioFormat --> TryOpenAudio["TryOpen(IBinaryStream)"]
    AudioFormat --> ConvertToPCM["ConvertToPCM()"]
    
    ScriptFormat --> Read["Read(IBinaryStream)"]
    ScriptFormat --> Write["Write(Stream, byte[])"]
```

Sources: [ArcFormats/ArcFormats.csproj:89-1000]()

### Major Format Categories by Engine

```mermaid
graph TB
    subgraph "Archive Formats"
        KiriKiri["KiriKiri XP3<br/>Complex Encryption"]
        Unity["Unity Assets<br/>UnityFS, Texture2D"]
        Cyberworks["Cyberworks DAT<br/>TinkerBell Scheme"]
        ShiinaRio["ShiinaRio WARC<br/>Multi-stage Decryption"]
    end
    
    subgraph "Image Formats"
        StandardImg["Standard Formats<br/>BMP, PNG, TGA, JPEG"]
        ProprietaryImg["Proprietary Formats<br/>Engine-specific"]
    end
    
    subgraph "Audio Formats"
        StandardAudio["Standard Audio<br/>OGG, WAV, MP3"]
        GameAudio["Game Audio<br/>Engine-specific"]
    end
    
    subgraph "Script Formats" 
        TextScripts["Text Scripts<br/>Various encodings"]
        BinaryScripts["Binary Scripts<br/>Compiled bytecode"]
    end
```

Sources: [ArcFormats/KiriKiri/](), [ArcFormats/Unity/](), [ArcFormats/Cyberworks/](), [ArcFormats/ShiinaRio/]()

## Configuration Management System

The library provides comprehensive configuration management for format-specific settings, encryption schemes, and user preferences through the .NET configuration system.

### Settings Architecture

```mermaid
graph TD
    AppConfig["app.config"] --> SettingsClass["Settings.Designer.cs"]
    SettingsSettings["Settings.settings"] --> SettingsClass
    
    SettingsClass --> UserSettings["User Settings"]
    UserSettings --> EncryptionSchemes["Encryption Schemes"]
    UserSettings --> FormatOptions["Format Options"]
    UserSettings --> UIPreferences["UI Preferences"]
    
    EncryptionSchemes --> XP3Scheme["XP3Scheme"]
    EncryptionSchemes --> NPAScheme["NPAScheme"] 
    EncryptionSchemes --> WARCScheme["WARCScheme"]
    
    FormatOptions --> CompressionSettings["Compression Settings"]
    FormatOptions --> EncodingSettings["Encoding Settings"]
    FormatOptions --> VersionSettings["Version Settings"]
```

Sources: [ArcFormats/app.config:1-236](), [ArcFormats/Properties/Settings.Designer.cs:1-800](), [ArcFormats/Properties/Settings.settings:1-203]()

### Configuration Categories

| Setting Category | Examples | Purpose |
|------------------|----------|---------|
| Encryption Schemes | `XP3Scheme`, `NPAScheme`, `WARCScheme` | Store user-selected encryption methods |
| Compression Options | `XP3CompressHeader`, `NPACompressContents` | Control archive compression behavior |
| Encoding Settings | `ZIPEncodingCP`, `SGFileNameEncoding` | Manage text encoding for file names |
| Format Versions | `XP3Version`, `YPFVersion` | Specify format version for creation |
| UI Preferences | `RCTOverlayFrames`, `RCTApplyMask` | Control preview and display options |

Sources: [ArcFormats/app.config:10-204]()

## Localization System

The library includes comprehensive multi-language support through .NET resource files, supporting English, Russian, Korean, Chinese, and Japanese localizations.

### Localization Architecture

```mermaid
graph LR
    subgraph "Resource Files"
        BaseStrings["arcStrings.resx<br/>(English Base)"]
        RussianStrings["arcStrings.ru-RU.resx"]
        KoreanStrings["arcStrings.ko-KR.resx"] 
        ChineseStrings["arcStrings.zh-Hans.resx"]
        JapaneseStrings["arcStrings.ja-JP.resx"]
    end
    
    subgraph "Generated Access"
        StringsDesigner["arcStrings.Designer.cs<br/>Generated Access Layer"]
    end
    
    subgraph "Runtime Usage"
        FormatHandlers["Format Handlers"]
        UIComponents["UI Components"]
        ErrorMessages["Error Messages"]
    end
    
    BaseStrings --> StringsDesigner
    RussianStrings --> StringsDesigner
    KoreanStrings --> StringsDesigner
    ChineseStrings --> StringsDesigner
    JapaneseStrings --> StringsDesigner
    
    StringsDesigner --> FormatHandlers
    StringsDesigner --> UIComponents
    StringsDesigner --> ErrorMessages
```

Sources: [ArcFormats/Strings/arcStrings.resx:1-404](), [ArcFormats/Strings/arcStrings.Designer.cs:1-900](), [ArcFormats/Strings/arcStrings.ru-RU.resx:1-359]()

### Localized Content Categories

| Content Type | Example Keys | Usage |
|--------------|--------------|-------|
| Format Descriptions | `XP3Description`, `NPADescription` | Format identification in UI |
| Encryption Messages | `ArcEncryptedNotice`, `XP3EncryptedNotice` | User prompts for encrypted content |
| Creation Messages | `MsgAddingFile`, `MsgWritingIndex` | Progress reporting during operations |
| Error Messages | `MsgInvalidImageFormat`, `MsgFileNameTooLong` | Error reporting and validation |
| UI Labels | `LabelScheme`, `LabelPassphrase` | Form controls and dialogs |

Sources: [ArcFormats/Strings/arcStrings.resx:120-404]()

## Format Implementation Organization

The library organizes format implementations into logical groupings based on game engines, companies, or format families, with each implementation following consistent naming conventions.

### Implementation Structure

```mermaid
graph TD
    ArcFormats["ArcFormats Library"] --> Companies["Company/Engine Folders"]
    
    Companies --> KiriKiri["KiriKiri/"]
    Companies --> Unity["Unity/"]
    Companies --> Cyberworks["Cyberworks/"]
    Companies --> AliceSoft["AliceSoft/"]
    Companies --> NitroPlus["NitroPlus/"]
    
    KiriKiri --> XP3Archive["ArcXP3.cs<br/>XP3 Archive Format"]
    KiriKiri --> CryptAlgorithms["CryptAlgorithms.cs<br/>Encryption Methods"]
    
    Unity --> UnityFS["ArcUnityFS.cs<br/>Unity Asset Bundles"]
    Unity --> Texture2D["Texture2D.cs<br/>Unity Textures"]
    Unity --> AudioClip["AudioClip.cs<br/>Unity Audio"]
    
    Cyberworks --> DatArchive["ArcDAT.cs<br/>DAT Archive Format"]
    Cyberworks --> TinkBell["WidgetBELL.xaml.cs<br/>UI Widget"]
```

Sources: [ArcFormats/ArcFormats.csproj:254-835]()

### Naming Conventions

| File Type | Pattern | Example | Purpose |
|-----------|---------|---------|---------|
| Archive Formats | `Arc{Format}.cs` | `ArcXP3.cs`, `ArcNPA.cs` | Archive handling implementations |
| Image Formats | `Image{Format}.cs` | `ImageTGA.cs`, `ImageBMP.cs` | Image decoder implementations |
| Audio Formats | `Audio{Format}.cs` | `AudioOGG.cs`, `AudioWAV.cs` | Audio decoder implementations |
| UI Widgets | `Widget{Name}.xaml.cs` | `WidgetBELL.xaml.cs` | Configuration dialogs |
| Utilities | `{Purpose}.cs` | `CryptAlgorithms.cs`, `Compression.cs` | Supporting functionality |

Sources: [ArcFormats/ArcFormats.csproj:89-1000]()

### Dependencies and External Libraries

The library leverages several external dependencies to provide comprehensive format support:

| Dependency | Purpose | Usage |
|------------|---------|-------|
| `System.ComponentModel.Composition` | MEF Framework | Plugin discovery and composition |
| `ICSharpCode.SharpZipLib` | Compression | ZIP, GZip, and other compression formats |
| `NAudio` | Audio Processing | Audio format conversion and playback |
| `NVorbis` | Vorbis Decoding | OGG Vorbis audio support |
| `System.IO.Compression` | Built-in Compression | Standard .NET compression APIs |

Sources: [ArcFormats/ArcFormats.csproj:52-87]()

---

# Page: Legacy Formats Module

# Legacy Formats Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Legacy/AyPio/ArcDLB.cs](Legacy/AyPio/ArcDLB.cs)
- [Legacy/AyPio/AudioVOC.cs](Legacy/AyPio/AudioVOC.cs)
- [Legacy/AyPio/ImagePDT.cs](Legacy/AyPio/ImagePDT.cs)
- [Legacy/AyPio/ImagePDT5.cs](Legacy/AyPio/ImagePDT5.cs)
- [Legacy/AyPio/PdtBitmap.cs](Legacy/AyPio/PdtBitmap.cs)
- [Legacy/Desire/ArcDSV.cs](Legacy/Desire/ArcDSV.cs)
- [Legacy/Desire/ImageDES.cs](Legacy/Desire/ImageDES.cs)
- [Legacy/Desire/ImageDPC.cs](Legacy/Desire/ImageDPC.cs)
- [Legacy/Legacy.csproj](Legacy/Legacy.csproj)
- [Legacy/Mapl/ImageMI2.cs](Legacy/Mapl/ImageMI2.cs)
- [Legacy/Neon/ArcAR2.cs](Legacy/Neon/ArcAR2.cs)
- [Legacy/Tiare/ImageGRA.cs](Legacy/Tiare/ImageGRA.cs)

</details>



## Purpose and Scope

The Legacy Formats Module (`Legacy.dll`) provides support for historical and obsolete game resource formats, with a primary focus on PC-98 era games and discontinued game engines. This module contains format handlers that are no longer actively developed but are maintained for compatibility with older games. For modern format support, see [ArcFormats Main Library](#4.1).

The module implements approximately 270 format handlers across 80+ game engines and development studios, organized by company or engine name. These formats typically represent games from the 1990s through early 2000s, including many PC-98 exclusive titles.

## Architecture Overview

The Legacy module follows the same MEF-based plugin architecture as the main ArcFormats library, but is organized as a separate assembly to isolate historical format support from actively maintained formats.

**Legacy Module Architecture**
```mermaid
graph TD
    Legacy["Legacy.dll Assembly<br/>GameRes.Legacy namespace"] --> GameRes["GameRes.dll<br/>Core interfaces"]
    Legacy --> ArcFormats["ArcFormats.dll<br/>Shared utilities"]
    
    Legacy --> PC98["PC-98 Era Formats<br/>~1990-1998"]
    Legacy --> Historical["Historical Engines<br/>~1995-2005"]
    Legacy --> Discontinued["Discontinued Studios<br/>Various eras"]
    
    PC98 --> AyPio["AyPio<br/>UK2 engine"]
    PC98 --> Tiare["Tiare<br/>JAST titles"]
    PC98 --> Desire["Desire<br/>DES98 engine"]
    PC98 --> System98["System98<br/>Generic PC-98"]
    
    Historical --> Neon["Neon<br/>AR2 archives"]
    Historical --> Mapl["Mapl<br/>MI2 images"]
    Historical --> Various["50+ Other engines"]
    
    Discontinued --> Obsolete["Obsolete formats<br/>No longer supported"]
```

Sources: [Legacy/Legacy.csproj:10-11](), [Legacy/Legacy.csproj:64-340]()

## Format Organization by Era

The Legacy module organizes formats into distinct categories based on their historical context and technical characteristics.

**Format Categories and Timeline**
```mermaid
timeline
    title Legacy Format Timeline
    
    section PC-98 Era (1990-1998)
        1994 : Desire DES98 : H+ game
        1995 : Tiare GRA : Tenshi-tachi no Gogo
        1996 : AyPio PDT : Chuushaki
        1997 : AyPio PDT5 : Enhanced format
    
    section Early Windows (1995-2000)
        1998 : Mapl MI2 : Rashin
        1999 : Neon AR2 : Onegai! Maid☆Roid
        
    section Discontinued Engines (2000+)
        2000+ : Various : Multiple obsolete engines
```

Sources: [Legacy/Desire/ImageDES.cs:31](), [Legacy/Tiare/ImageGRA.cs:32-33](), [Legacy/AyPio/ImagePDT.cs:31-32](), [Legacy/Mapl/ImageMI2.cs:32](), [Legacy/Neon/ArcAR2.cs:31]()

## MEF Export Structure

The Legacy module uses the same MEF export pattern as the main ArcFormats library, with format handlers decorated with `[Export]` attributes to enable automatic discovery.

**MEF Export Pattern for Legacy Formats**
```mermaid
graph TB
    subgraph "MEF Container Discovery"
        Catalog["FormatCatalog"] --> Discovery["Auto-discovery"]
    end
    
    subgraph "Legacy Format Exports"
        ArchiveExports["[Export(typeof(ArchiveFormat))]<br/>Archive handlers"]
        ImageExports["[Export(typeof(ImageFormat))]<br/>Image decoders"] 
        AudioExports["[Export(typeof(AudioFormat))]<br/>Audio decoders"]
    end
    
    subgraph "Example Implementations"
        DlbOpener["DlbOpener<br/>AyPio DLB archives"]
        PdtFormat["PdtFormat<br/>AyPio PDT images"]
        VocAudio["VocAudio<br/>AyPio VOC audio"]
        GraFormat["GraFormat<br/>Tiare GRA images"]
        Ar2Opener["Ar2Opener<br/>Neon AR2 archives"]
    end
    
    Discovery --> ArchiveExports
    Discovery --> ImageExports
    Discovery --> AudioExports
    
    ArchiveExports --> DlbOpener
    ArchiveExports --> Ar2Opener
    ImageExports --> PdtFormat
    ImageExports --> GraFormat
    AudioExports --> VocAudio
```

Sources: [Legacy/AyPio/ArcDLB.cs:31](), [Legacy/AyPio/ImagePDT.cs:42](), [Legacy/AyPio/AudioVOC.cs:31](), [Legacy/Tiare/ImageGRA.cs:45](), [Legacy/Neon/ArcAR2.cs:35]()

## PC-98 Format Implementations

The PC-98 formats represent a significant portion of the Legacy module, implementing specialized decoders for the unique graphics and audio capabilities of the PC-98 platform.

**PC-98 Format Structure**
```mermaid
graph TD
    subgraph "AyPio UK2 Engine"
        DLB["DlbOpener<br/>Archive format"] --> PDT["PdtFormat<br/>4-bit planar graphics"]
        DLB --> PDT5["Pdt5Format<br/>8-bit enhanced"]
        DLB --> VOC["VocAudio<br/>ADPCM compressed"]
        DLB --> BMP["PdtBmpFormat<br/>Compressed bitmap"]
    end
    
    subgraph "Tiare Engine"
        GRA["GraFormat<br/>4-bit graphics<br/>with palette"]
    end
    
    subgraph "Desire DES98"
        DSV["D000Opener<br/>Multi-file archives"] --> DES["DesFormat<br/>4-bit graphics"]
        DSV --> DPC["DpcFormat<br/>4-bit with alpha"]
    end
    
    subgraph "Common PC-98 Characteristics"
        Planar["Planar graphics<br/>4-bit color depth"]
        LowRes["Low resolution<br/>640x400 typical"]
        CustomComp["Custom compression<br/>RLE variants"]
    end
    
    PDT --> Planar
    GRA --> Planar
    DES --> Planar
    DPC --> Planar
    
    PDT --> LowRes
    VOC --> CustomComp
```

Sources: [Legacy/AyPio/ArcDLB.cs:32-53](), [Legacy/AyPio/ImagePDT.cs:43-90](), [Legacy/AyPio/ImagePDT5.cs:37-81](), [Legacy/Tiare/ImageGRA.cs:46-94](), [Legacy/Desire/ArcDSV.cs:33-78](), [Legacy/Desire/ImageDES.cs:35-73]()

## Implementation Patterns

Legacy format handlers follow consistent implementation patterns, with specialized handling for historical format characteristics.

| Pattern Type | Description | Examples |
|--------------|-------------|----------|
| **Archive Formats** | Container file handlers with index parsing | `DlbOpener`, `Ar2Opener`, `D000Opener` |
| **Planar Graphics** | PC-98 style multi-plane image decoding | `PdtFormat`, `GraFormat`, `DesFormat` |
| **Custom Compression** | Era-specific compression schemes | `VocAudio` (ADPCM), `PdtBmpDecoder` |
| **Multi-file Archives** | Split archive collections | `D000Opener` (.000/.001/.002) |
| **Signature Detection** | Format identification without magic numbers | Extension-based detection |

### Archive Format Pattern

Legacy archive formats typically implement basic index-based file containers:

```mermaid
graph LR
    subgraph "Archive Implementation Pattern"
        TryOpen["TryOpen(ArcView)"] --> ValidateHeader["Validate header/signature"]
        ValidateHeader --> ReadIndex["Read file index"]
        ReadIndex --> CreateEntries["Create Entry objects"]
        CreateEntries --> ArcFile["Return ArcFile"]
    end
    
    subgraph "Index Structures"
        FixedSize["Fixed-size entries<br/>Name + Offset + Size"]
        VariableSize["Variable-size entries<br/>Length-prefixed names"]
        EndMarker["Null terminator<br/>End of index marker"]
    end
```

Sources: [Legacy/AyPio/ArcDLB.cs:40-53](), [Legacy/Neon/ArcAR2.cs:46-82](), [Legacy/Desire/ArcDSV.cs:42-78]()

### PC-98 Graphics Pattern

PC-98 graphics formats use planar organization with specialized bit manipulation:

```mermaid
graph TD
    subgraph "PC-98 Graphics Decoding"
        ReadHeader["Read image header<br/>dimensions, palette"] 
        ReadPalette["Read color palette<br/>12-bit RGB values"]
        ReadPlanes["Read planar data<br/>4 separate bitplanes"]
        FlattenPlanes["Flatten planes to pixels<br/>Bit interleaving"]
        CreateImage["Create ImageData<br/>Indexed4 format"]
    end
    
    subgraph "Planar Structure"
        Plane0["Plane 0: LSB"]
        Plane1["Plane 1"]  
        Plane2["Plane 2"]
        Plane3["Plane 3: MSB"]
    end
    
    ReadPlanes --> Plane0
    ReadPlanes --> Plane1  
    ReadPlanes --> Plane2
    ReadPlanes --> Plane3
    
    Plane0 --> FlattenPlanes
    Plane1 --> FlattenPlanes
    Plane2 --> FlattenPlanes  
    Plane3 --> FlattenPlanes
```

Sources: [Legacy/AyPio/ImagePDT.cs:106-124](), [Legacy/AyPio/ImagePDT.cs:165-188](), [Legacy/Tiare/ImageGRA.cs:82-94]()

## Integration with Main System

The Legacy module integrates seamlessly with the main GARbro system through the MEF plugin architecture, appearing as additional format options alongside modern formats.

**System Integration Flow**
```mermaid
sequenceDiagram
    participant User as "User Interface"
    participant Catalog as "FormatCatalog"
    participant Legacy as "Legacy.dll"
    participant Core as "GameRes Core"
    
    User->>Catalog: Open legacy file
    Catalog->>Legacy: Query format handlers
    Legacy->>Catalog: Return available formats
    Catalog->>Legacy: TryOpen with best match
    Legacy->>Core: Use core interfaces
    Legacy->>Catalog: Return ArcFile/ImageData
    Catalog->>User: Display content
```

The Legacy module maintains full compatibility with the core system interfaces while providing specialized handling for historical formats that would otherwise be inaccessible to modern users.

Sources: [Legacy/Legacy.csproj:342-349](), [Legacy/Legacy.csproj:46-62]()

---

# Page: Major Format Systems

# Major Format Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/KiriKiri/ArcXP3.cs](ArcFormats/KiriKiri/ArcXP3.cs)
- [ArcFormats/KiriKiri/CryptAlgorithms.cs](ArcFormats/KiriKiri/CryptAlgorithms.cs)
- [ArcFormats/KiriKiri/CzCrypt.cs](ArcFormats/KiriKiri/CzCrypt.cs)
- [ArcFormats/KiriKiri/KiriKiriCx.cs](ArcFormats/KiriKiri/KiriKiriCx.cs)
- [ArcFormats/KiriKiri/WidgetXP3.xaml](ArcFormats/KiriKiri/WidgetXP3.xaml)
- [ArcFormats/KiriKiri/WidgetXP3.xaml.cs](ArcFormats/KiriKiri/WidgetXP3.xaml.cs)
- [ArcFormats/KiriKiri/YuzCrypt.cs](ArcFormats/KiriKiri/YuzCrypt.cs)

</details>



This document provides detailed coverage of the most sophisticated and complex archive format implementations in GARbro. These systems represent the most advanced game engines with intricate encryption schemes, multi-stage decryption processes, and complex data structures. For basic format handling concepts, see [Format Handling Libraries](#4). For simpler archive utilities, see [Common Archive Utilities](#6.3).

The major format systems covered here include KiriKiri XP3 archives with their sophisticated encryption frameworks, Unity asset bundles, and other complex multi-format game engines that require specialized handling beyond standard archive processing.

## Architecture Overview

The major format systems in GARbro are characterized by their complexity and sophistication compared to simpler archive formats. These systems typically feature multiple layers of encryption, dynamic decryption schemes, and complex internal structures.

### Major Format System Categories

```mermaid
graph TB
    subgraph "Major Format Systems"
        KiriKiri["KiriKiri XP3 System<br/>Xp3Opener<br/>ICrypt Interface<br/>Multi-layer Encryption"]
        Unity["Unity Asset System<br/>UnityFS Bundles<br/>Texture2D Processing<br/>Asset Serialization"]
        ShiinaRio["ShiinaRio/TopCat<br/>Multi-stage Decryption<br/>WARC/TCD Formats<br/>Complex Key Derivation"]
        Cyberworks["Cyberworks/TinkerBell<br/>Scheme-based Encryption<br/>DAT Archives<br/>Image Processing"]
        Others["Additional Systems<br/>YuRis, E-mote, Entis<br/>NonColor, Ankh, Musica<br/>50+ Game Engines"]
    end
    
    subgraph "Supporting Infrastructure"
        FormatCatalog["FormatCatalog<br/>MEF Discovery"]
        VFS["Virtual File System<br/>ArcView, ArcFile"]
        Utilities["Binary Utilities<br/>Compression Systems<br/>Cryptographic Primitives"]
    end
    
    KiriKiri --> FormatCatalog
    Unity --> FormatCatalog
    ShiinaRio --> FormatCatalog
    Cyberworks --> FormatCatalog
    Others --> FormatCatalog
    
    FormatCatalog --> VFS
    VFS --> Utilities
    
    KiriKiri -.-> Utilities
    Unity -.-> Utilities
    ShiinaRio -.-> Utilities
    Cyberworks -.-> Utilities
```

Sources: [ArcFormats/KiriKiri/ArcXP3.cs:80-311](), system architecture diagrams

## KiriKiri XP3 Archive System

The KiriKiri XP3 system represents the most sophisticated archive format in GARbro, featuring complex encryption schemes, multi-segment files, and bytecode-driven decryption algorithms.

### XP3 System Architecture

```mermaid
graph TB
    subgraph "Core XP3 Components"
        Xp3Opener["Xp3Opener<br/>ArchiveFormat Implementation<br/>Signature: 0x0d335058"]
        Xp3Entry["Xp3Entry<br/>PackedEntry Extension<br/>Segments, Cipher, Hash"]
        Xp3Stream["Xp3Stream<br/>Multi-segment Reader<br/>Encryption Integration"]
        FilenameMap["FilenameMap<br/>Hash to Filename Mapping<br/>MD5 and Adler32 Support"]
    end
    
    subgraph "Encryption Framework"
        ICrypt["ICrypt<br/>Base Encryption Interface<br/>Decrypt/Encrypt Methods"]
        NoCrypt["NoCrypt<br/>No Encryption"]
        BasicCrypts["Simple Algorithms<br/>XorCrypt, HashCrypt<br/>FateCrypt, MizukakeCrypt"]
        CxEncryption["CxEncryption<br/>Bytecode-driven<br/>Complex Key Derivation"]
        AdvancedCrypts["Advanced Schemes<br/>SenrenCxCrypt, NanaCxCrypt<br/>RiddleCxCrypt, CabbageCxCrypt"]
    end
    
    subgraph "Specialized Components"
        CxProgram["CxProgram<br/>Bytecode Executor<br/>Virtual Machine"]
        CzCrypt["CzCrypt<br/>Post-processing Filter<br/>AES Decryption"]
        ExeWrapper["EXE Archive Detection<br/>Self-extracting Support"]
    end
    
    Xp3Opener --> Xp3Entry
    Xp3Opener --> Xp3Stream
    Xp3Opener --> FilenameMap
    
    Xp3Entry --> ICrypt
    ICrypt --> NoCrypt
    ICrypt --> BasicCrypts
    ICrypt --> CxEncryption
    ICrypt --> AdvancedCrypts
    
    CxEncryption --> CxProgram
    ICrypt --> CzCrypt
    
    Xp3Opener --> ExeWrapper
```

Sources: [ArcFormats/KiriKiri/ArcXP3.cs:51-311](), [ArcFormats/KiriKiri/CryptAlgorithms.cs:38-200](), [ArcFormats/KiriKiri/KiriKiriCx.cs:56-404]()

### Encryption Algorithm Hierarchy

The XP3 system supports a sophisticated hierarchy of encryption algorithms, from simple XOR-based schemes to complex bytecode-driven encryption systems.

```mermaid
graph TB
    ICrypt["ICrypt<br/>Abstract Base Class<br/>Decrypt/Encrypt Interface"]
    
    subgraph "Simple Algorithms"
        NoCrypt["NoCrypt<br/>Passthrough Implementation"]
        XorCrypt["XorCrypt<br/>Single Byte XOR Key"]
        HashCrypt["HashCrypt<br/>Entry Hash as Key"]
        FateCrypt["FateCrypt<br/>Fixed Key with Offset Logic"]
        MizukakeCrypt["MizukakeCrypt<br/>Multi-offset XOR Pattern"]
    end
    
    subgraph "Position-based Algorithms"
        SeitenCrypt["SeitenCrypt<br/>Hash+Offset Key Derivation"]
        OkibaCrypt["OkibaCrypt<br/>Segmented Key Application"]
        DieselmineCrypt["DieselmineCrypt<br/>Range-based Operations"]
        DameganeCrypt["DameganeCrypt<br/>Alternating Hash/Offset"]
    end
    
    subgraph "Complex Algorithms"
        CxEncryption["CxEncryption<br/>Bytecode-driven System"]
        SenrenCxCrypt["SenrenCxCrypt<br/>Enhanced CX with Filenames"]
        NanaCxCrypt["NanaCxCrypt<br/>Advanced Key Schedule"]
        RiddleCxCrypt["RiddleCxCrypt<br/>First-byte Processing"]
    end
    
    subgraph "Table-based Algorithms"
        AlteredPinkCrypt["AlteredPinkCrypt<br/>256-byte Lookup Table"]
        AkabeiCrypt["AkabeiCrypt<br/>Generated Key Stream"]
        StripeCrypt["StripeCrypt<br/>Key with Addition"]
    end
    
    ICrypt --> Simple
    ICrypt --> Position
    ICrypt --> Complex
    ICrypt --> Table
    
    Simple --> NoCrypt
    Simple --> XorCrypt
    Simple --> HashCrypt
    Simple --> FateCrypt
    Simple --> MizukakeCrypt
    
    Position --> SeitenCrypt
    Position --> OkibaCrypt
    Position --> DieselmineCrypt
    Position --> DameganeCrypt
    
    Complex --> CxEncryption
    CxEncryption --> SenrenCxCrypt
    SenrenCxCrypt --> NanaCxCrypt
    NanaCxCrypt --> RiddleCxCrypt
    
    Table --> AlteredPinkCrypt
    Table --> AkabeiCrypt
    Table --> StripeCrypt
```

Sources: [ArcFormats/KiriKiri/CryptAlgorithms.cs:202-1010](), [ArcFormats/KiriKiri/YuzCrypt.cs:35-182]()

### XP3 Processing Pipeline

The XP3 archive processing involves multiple stages from initial detection through final entry extraction, with encryption and decompression applied as needed.

```mermaid
flowchart TD
    Input["Archive File Input<br/>XP3/EXE Format"]
    
    Detection["Format Detection<br/>Xp3Opener.TryOpen<br/>Signature: XP3 or MZ"]
    
    HeaderRead["Header Processing<br/>Directory Offset Location<br/>Compression Detection"]
    
    IndexParse["Index Parsing<br/>File/segm/adlr Sections<br/>Entry Construction"]
    
    CryptDetect["Encryption Detection<br/>GuessCryptAlgorithm<br/>QueryCryptAlgorithm"]
    
    EntryCreate["Xp3Entry Creation<br/>Segments, Hash, Cipher<br/>FilenameMap Integration"]
    
    ArcConstruct["ArcFile Construction<br/>Entry Collection<br/>ICrypt.Init Call"]
    
    subgraph "Entry Access Pipeline"
        OpenEntry["Xp3Opener.OpenEntry<br/>Entry Stream Creation"]
        
        StreamType{"Stream Type Decision"}
        
        SimpleStream["Simple Stream<br/>Single Segment<br/>No Encryption"]
        
        Xp3Stream["Xp3Stream<br/>Multi-segment Reader<br/>Segment Iteration"]
        
        Decryption["ICrypt.Decrypt<br/>Per-byte/Buffer Decryption<br/>Offset-aware Processing"]
        
        Decompression["ZLibStream<br/>Segment Decompression<br/>If IsCompressed"]
        
        PostProcess["ICrypt.EntryReadFilter<br/>Script Decryption<br/>LZ4/MDF Decompression"]
        
        FinalStream["Final Entry Stream<br/>Ready for Application"]
    end
    
    Input --> Detection
    Detection --> HeaderRead
    HeaderRead --> IndexParse
    IndexParse --> CryptDetect
    CryptDetect --> EntryCreate
    EntryCreate --> ArcConstruct
    
    ArcConstruct --> OpenEntry
    OpenEntry --> StreamType
    
    StreamType -->|"Single, Unencrypted"| SimpleStream
    StreamType -->|"Multi-segment or Encrypted"| Xp3Stream
    
    SimpleStream --> Decompression
    Xp3Stream --> Decryption
    Decryption --> Decompression
    Decompression --> PostProcess
    PostProcess --> FinalStream
```

Sources: [ArcFormats/KiriKiri/ArcXP3.cs:104-367](), [ArcFormats/KiriKiri/ArcXP3.cs:719-841]()

### CX Encryption System

The CX encryption system represents the most sophisticated encryption implementation in the KiriKiri format, using dynamically generated bytecode to perform encryption operations.

```mermaid
graph TB
    subgraph "CX Encryption Framework"
        CxEncryption["CxEncryption<br/>Base CX Implementation<br/>Program Generation"]
        
        CxScheme["CxScheme<br/>Configuration Data<br/>Mask, Offset, Orders"]
        
        CxProgram["CxProgram<br/>Bytecode Executor<br/>Virtual CPU Simulation"]
        
        ControlBlock["ControlBlock<br/>1024-element Array<br/>TPM Plugin Extraction"]
    end
    
    subgraph "Bytecode System"
        Generator["Program Generator<br/>EmitCode, EmitBody<br/>Recursive Code Generation"]
        
        ByteCodes["CxByteCode Enum<br/>MOV, ADD, XOR Instructions<br/>Register Operations"]
        
        Context["Execution Context<br/>EAX, EBX, ECX, EDI<br/>Stack Management"]
    end
    
    subgraph "Advanced Variants"
        SenrenCx["SenrenCxCrypt<br/>Filename Integration<br/>YUZ Section Processing"]
        
        NanaCx["NanaCxCrypt<br/>Name List Decryption<br/>Additional Key Schedule"]
        
        RiddleCx["RiddleCxCrypt<br/>First-byte Processing<br/>Enhanced Key Derivation"]
    end
    
    CxEncryption --> CxScheme
    CxEncryption --> CxProgram
    CxEncryption --> ControlBlock
    
    CxProgram --> Generator
    Generator --> ByteCodes
    CxProgram --> Context
    
    CxEncryption --> SenrenCx
    SenrenCx --> NanaCx
    NanaCx --> RiddleCx
    
    ControlBlock -.->|"Extracted from"| TPM["TPM Plugin Files<br/>Encryption Control Block<br/>Signature Detection"]
```

Sources: [ArcFormats/KiriKiri/KiriKiriCx.cs:56-244](), [ArcFormats/KiriKiri/KiriKiriCx.cs:444-581](), [ArcFormats/KiriKiri/YuzCrypt.cs:35-182]()

## System Integration Points

The major format systems integrate with the core GARbro infrastructure through well-defined interfaces and extension points, allowing for sophisticated format-specific processing while maintaining system cohesion.

### Format Registration and Discovery

| Component | Role | Key Classes |
|-----------|------|-------------|
| MEF Export Attributes | Format registration with metadata | `[Export(typeof(ArchiveFormat))]` |
| Format Catalog | Runtime format discovery and instantiation | `FormatCatalog.FindFormats()` |
| Signature Matching | Binary pattern recognition | `Xp3Opener.Signature = 0x0d335058` |
| Extension Mapping | File extension to format association | `Extensions = ["xp3", "exe"]` |
| Game Title Lookup | Automatic encryption scheme detection | `FormatCatalog.LookupGame()` |

### Encryption Scheme Management

```mermaid
graph LR
    subgraph "Scheme Storage"
        Xp3Scheme["Xp3Scheme<br/>ResourceScheme<br/>KnownSchemes Dictionary"]
        Settings["Application Settings<br/>XP3Scheme Property<br/>User Preferences"]
        GameDB["Game Database<br/>Title to Scheme Mapping<br/>Automatic Detection"]
    end
    
    subgraph "Runtime Resolution"
        GuessCrypt["GuessCryptAlgorithm<br/>Automatic Detection<br/>File-based Heuristics"]
        QueryCrypt["QueryCryptAlgorithm<br/>User Interaction<br/>Fallback Selection"]
        GetScheme["GetScheme<br/>String to ICrypt<br/>Factory Method"]
    end
    
    subgraph "Application"
        Xp3Entry["Xp3Entry.Cipher<br/>Per-entry Assignment<br/>Decryption Context"]
        CryptInit["ICrypt.Init<br/>Archive-specific Setup<br/>Key Derivation"]
    end
    
    Xp3Scheme --> GuessCrypt
    Settings --> QueryCrypt
    GameDB --> GuessCrypt
    
    GuessCrypt --> GetScheme
    QueryCrypt --> GetScheme
    GetScheme --> Xp3Entry
    
    Xp3Entry --> CryptInit
```

Sources: [ArcFormats/KiriKiri/ArcXP3.cs:390-405](), [ArcFormats/KiriKiri/ArcXP3.cs:696-716]()

The major format systems represent the pinnacle of complexity in GARbro's format support, demonstrating sophisticated approaches to handling the most challenging game archive formats. These systems serve as exemplars for implementing complex format handlers while maintaining integration with the broader GARbro architecture.

---

# Page: KiriKiri XP3 Archives

# KiriKiri XP3 Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/KiriKiri/ArcXP3.cs](ArcFormats/KiriKiri/ArcXP3.cs)
- [ArcFormats/KiriKiri/CryptAlgorithms.cs](ArcFormats/KiriKiri/CryptAlgorithms.cs)
- [ArcFormats/KiriKiri/CzCrypt.cs](ArcFormats/KiriKiri/CzCrypt.cs)
- [ArcFormats/KiriKiri/KiriKiriCx.cs](ArcFormats/KiriKiri/KiriKiriCx.cs)
- [ArcFormats/KiriKiri/WidgetXP3.xaml](ArcFormats/KiriKiri/WidgetXP3.xaml)
- [ArcFormats/KiriKiri/WidgetXP3.xaml.cs](ArcFormats/KiriKiri/WidgetXP3.xaml.cs)
- [ArcFormats/KiriKiri/YuzCrypt.cs](ArcFormats/KiriKiri/YuzCrypt.cs)

</details>



This document covers the KiriKiri XP3 archive format implementation in GARbro, including the sophisticated multi-layered encryption systems, archive structure parsing, and bytecode-driven decryption mechanisms. The XP3 format is one of the most complex archive systems supported by GARbro, featuring advanced encryption schemes, segmented file storage, and obfuscated directory structures.

For information about other archive formats, see [Unity Asset System](#5.2), [ShiinaRio and TopCat Archives](#5.3), and [Cyberworks and TinkerBell Systems](#5.4).

## Archive Format Overview

The KiriKiri XP3 format is implemented through the `Xp3Opener` class, which handles archives with signature `0x0d335058` ("XP3\r\n "). The format supports hierarchical directory structures, multiple compression methods, and sophisticated encryption schemes that can be game-specific.

```mermaid
graph TB
    subgraph "XP3 Archive Structure"
        Header["XP3 Header<br/>s_xp3_header"]
        DirOffset["Directory Offset<br/>base_offset+0x0b"]
        Directory["Archive Directory<br/>Compressed/Uncompressed"]
    end
    
    subgraph "Directory Entries"
        FileEntry["File Entry<br/>0x656C6946 signature"]
        InfoSection["Info Section<br/>0x6f666e69"]
        SegmSection["Segment Section<br/>0x6d676573"]
        AdlrSection["Adler32 Section<br/>0x726c6461"]
    end
    
    subgraph "File Data"
        Segment1["Segment 1<br/>Xp3Segment"]
        Segment2["Segment 2<br/>Xp3Segment"]
        SegmentN["Segment N<br/>Xp3Segment"]
    end
    
    Header --> DirOffset
    DirOffset --> Directory
    Directory --> FileEntry
    FileEntry --> InfoSection
    FileEntry --> SegmSection
    FileEntry --> AdlrSection
    
    SegmSection --> Segment1
    SegmSection --> Segment2
    SegmSection --> SegmentN
```

Sources: [ArcFormats/KiriKiri/ArcXP3.cs:96-98](), [ArcFormats/KiriKiri/ArcXP3.cs:151-156](), [ArcFormats/KiriKiri/ArcXP3.cs:216-240]()

## Core Data Structures

The XP3 implementation uses several key data structures to represent archive contents and configuration:

| Class | Purpose | Key Properties |
|-------|---------|----------------|
| `Xp3Entry` | Individual file entry | `Segments`, `IsEncrypted`, `Cipher`, `Hash` |
| `Xp3Segment` | File data segment | `Offset`, `Size`, `PackedSize`, `IsCompressed` |
| `Xp3Options` | Archive creation options | `Version`, `Scheme`, `CompressIndex`, `CompressContents` |
| `Xp3Scheme` | Encryption scheme registry | `KnownSchemes`, `NoCryptTitles` |

```mermaid
classDiagram
    class Xp3Opener {
        +TryOpen(ArcView) ArcFile
        +OpenEntry(ArcFile, Entry) Stream
        +QueryCryptAlgorithm(ArcView) ICrypt
        +KnownSchemes Dictionary~string,ICrypt~
    }
    
    class Xp3Entry {
        +IsEncrypted bool
        +Cipher ICrypt
        +Segments List~Xp3Segment~
        +Hash uint
    }
    
    class Xp3Segment {
        +IsCompressed bool
        +Offset long
        +Size uint
        +PackedSize uint
    }
    
    class ICrypt {
        <<abstract>>
        +Decrypt(entry, offset, buffer, pos, count)
        +Encrypt(entry, offset, buffer, pos, count)
        +EntryReadFilter(entry, input) Stream
    }
    
    Xp3Opener --> Xp3Entry
    Xp3Entry --> Xp3Segment
    Xp3Entry --> ICrypt
```

Sources: [ArcFormats/KiriKiri/ArcXP3.cs:43-59](), [ArcFormats/KiriKiri/ArcXP3.cs:61-75](), [ArcFormats/KiriKiri/CryptAlgorithms.cs:37-82]()

## Encryption System Architecture

The XP3 encryption system is built around the abstract `ICrypt` interface, with multiple concrete implementations supporting different games and encryption schemes:

### ICrypt Interface Design

```mermaid
graph TB
    subgraph "ICrypt Interface"
        ICryptBase["ICrypt<br/>Abstract Base"]
        HashAfterCrypt["HashAfterCrypt<br/>Property"]
        StartupTjsNotEncrypted["StartupTjsNotEncrypted<br/>Property"]
        ObfuscatedIndex["ObfuscatedIndex<br/>Property"]
    end
    
    subgraph "Core Methods"
        Decrypt["Decrypt()<br/>byte-level decryption"]
        Encrypt["Encrypt()<br/>byte-level encryption"]
        EntryReadFilter["EntryReadFilter()<br/>Stream post-processing"]
        ReadName["ReadName()<br/>Index name reading"]
    end
    
    subgraph "Simple Algorithms"
        NoCrypt["NoCrypt<br/>No encryption"]
        XorCrypt["XorCrypt<br/>Simple XOR"]
        HashCrypt["HashCrypt<br/>Hash-based"]
    end
    
    subgraph "Complex Algorithms"
        CxEncryption["CxEncryption<br/>Bytecode-driven"]
        FateCrypt["FateCrypt<br/>Position-specific"]
        SeitenCrypt["SeitenCrypt<br/>Multi-operation"]
    end
    
    ICryptBase --> Decrypt
    ICryptBase --> Encrypt
    ICryptBase --> EntryReadFilter
    ICryptBase --> ReadName
    
    ICryptBase --> NoCrypt
    ICryptBase --> XorCrypt
    ICryptBase --> HashCrypt
    ICryptBase --> CxEncryption
    ICryptBase --> FateCrypt
    ICryptBase --> SeitenCrypt
```

Sources: [ArcFormats/KiriKiri/CryptAlgorithms.cs:37-122](), [ArcFormats/KiriKiri/CryptAlgorithms.cs:202-217](), [ArcFormats/KiriKiri/KiriKiriCx.cs:55-89]()

### Bytecode-Driven Encryption (CxEncryption)

The most sophisticated encryption system uses dynamically generated bytecode programs to perform decryption:

```mermaid
flowchart TD
    subgraph "CxEncryption System"
        CxScheme["CxScheme<br/>Configuration"]
        ControlBlock["ControlBlock<br/>uint[0x400]"]
        TpmFile["TPM Plugin File<br/>Binary Analysis"]
    end
    
    subgraph "Program Generation"
        GenerateProgram["GenerateProgram()<br/>Creates CxProgram"]
        EmitCode["EmitCode()<br/>Bytecode Generation"]
        EmitProlog["EmitProlog()<br/>Initialization Code"]
        EmitBranch["EmitOddBranch()<br/>EmitEvenBranch()"]
    end
    
    subgraph "Execution"
        CxProgram["CxProgram<br/>Bytecode Container"]
        Execute["Execute()<br/>Interprets Bytecode"]
        Context["Context<br/>CPU State Simulation"]
    end
    
    subgraph "Bytecode Operations"
        MovInstr["MOV_EAX_EDI<br/>MOV_EBX_EAX"]
        ArithInstr["ADD_EAX_EBX<br/>SUB_EAX_EBX<br/>IMUL_EAX_EBX"]
        LogicInstr["XOR_EAX_IMMED<br/>AND_EAX_IMMED<br/>NOT_EAX"]
        ShiftInstr["SHL_EAX_CL<br/>SHR_EAX_CL"]
    end
    
    CxScheme --> GenerateProgram
    ControlBlock --> GenerateProgram
    TpmFile --> ControlBlock
    
    GenerateProgram --> EmitCode
    EmitCode --> EmitProlog
    EmitCode --> EmitBranch
    
    EmitCode --> CxProgram
    CxProgram --> Execute
    Execute --> Context
    
    EmitBranch --> MovInstr
    EmitBranch --> ArithInstr
    EmitBranch --> LogicInstr
    EmitBranch --> ShiftInstr
```

Sources: [ArcFormats/KiriKiri/KiriKiriCx.cs:223-234](), [ArcFormats/KiriKiri/KiriKiriCx.cs:241-292](), [ArcFormats/KiriKiri/KiriKiriCx.cs:444-581]()

## File Processing Pipeline

The XP3 system processes files through multiple stages, handling compression, encryption, and special format filtering:

```mermaid
flowchart TD
    subgraph "Entry Opening Pipeline"
        OpenEntry["OpenEntry()<br/>ArcXP3.cs:347"]
        CheckSegments["Check Segment Count<br/>Single vs Multiple"]
        CreateStream["Create Base Stream<br/>Xp3Stream or Direct"]
    end
    
    subgraph "Stream Processing"
        BaseStream["Base Stream<br/>Raw/ZLib Decompressed"]
        CipherFilter["Cipher.EntryReadFilter()<br/>ICrypt filtering"]
        SpecialFormats["Special Format Detection<br/>LZ4, MDF, Scripts"]
    end
    
    subgraph "Encryption Processing"
        IsEncrypted{"IsEncrypted?"}
        Xp3Stream["Xp3Stream<br/>Multi-segment handler"]
        DecryptBytes["Decrypt per segment<br/>Cipher.Decrypt()"]
    end
    
    subgraph "Compression Handling"
        IsCompressed{"IsCompressed?"}
        ZLibStream["ZLibStream<br/>Decompression"]
        RawStream["Raw Stream<br/>Direct access"]
    end
    
    OpenEntry --> CheckSegments
    CheckSegments --> CreateStream
    CreateStream --> BaseStream
    BaseStream --> IsEncrypted
    IsEncrypted -->|Yes| Xp3Stream
    IsEncrypted -->|No| IsCompressed
    Xp3Stream --> DecryptBytes
    DecryptBytes --> IsCompressed
    IsCompressed -->|Yes| ZLibStream
    IsCompressed -->|No| RawStream
    
    ZLibStream --> CipherFilter
    RawStream --> CipherFilter
    CipherFilter --> SpecialFormats
```

Sources: [ArcFormats/KiriKiri/ArcXP3.cs:347-367](), [ArcFormats/KiriKiri/ArcXP3.cs:719-781](), [ArcFormats/KiriKiri/CryptAlgorithms.cs:96-122]()

## Filename Obfuscation and Resolution

XP3 archives can use obfuscated filenames that require special resolution mechanisms:

```mermaid
graph TB
    subgraph "Filename Resolution System"
        FilenameMap["FilenameMap<br/>Hash to Name mapping"]
        HashLookup["Hash Lookup<br/>m_hash_map"]
        MD5Lookup["MD5 Lookup<br/>m_md5_map"]
    end
    
    subgraph "Obfuscation Detection"
        ObfuscatedIndex["ObfuscatedIndex<br/>ICrypt.ObfuscatedIndex"]
        ObfuscatedPathRe["ObfuscatedPathRe<br/>Regex Pattern"]
        DeobfuscateEntry["DeobfuscateEntry()<br/>Cleanup Process"]
    end
    
    subgraph "Name Sources"
        YuzSection["YUZ/SEN/DLS Sections<br/>External Name Lists"]
        EmbeddedNames["Embedded Names<br/>Archive Directory"]
        SchemeNames["Scheme-Specific<br/>ReadYuzNames()"]
    end
    
    FilenameMap --> HashLookup
    FilenameMap --> MD5Lookup
    
    ObfuscatedIndex --> ObfuscatedPathRe
    ObfuscatedPathRe --> DeobfuscateEntry
    
    YuzSection --> FilenameMap
    EmbeddedNames --> FilenameMap
    SchemeNames --> FilenameMap
```

Sources: [ArcFormats/KiriKiri/ArcXP3.cs:843-897](), [ArcFormats/KiriKiri/ArcXP3.cs:313-322](), [ArcFormats/KiriKiri/YuzCrypt.cs:43-72]()

## Archive Creation and Writing

The XP3 format supports creating new archives with configurable compression and encryption:

```mermaid
flowchart TD
    subgraph "Creation Configuration"
        Xp3Options["Xp3Options<br/>Creation Parameters"]
        CompressIndex["CompressIndex<br/>Directory Compression"]
        CompressContents["CompressContents<br/>File Compression"]
        RetainDirs["RetainDirs<br/>Directory Structure"]
    end
    
    subgraph "File Processing"
        ShouldCompressFile["ShouldCompressFile()<br/>Compression Decision"]
        RawFileCopy["RawFileCopy()<br/>Unencrypted Files"]
        EncryptedFileCopy["EncryptedFileCopy()<br/>Encrypted Files"]
        CheckedCopy["CheckedCopy()<br/>Adler32 Calculation"]
    end
    
    subgraph "Index Generation"
        CreateIndex["Create Index<br/>File Directory"]
        CompressDirectory["Compress Directory<br/>Optional ZLib"]
        WriteHeader["Write XP3 Header<br/>Final Assembly"]
    end
    
    Xp3Options --> ShouldCompressFile
    CompressContents --> ShouldCompressFile
    
    ShouldCompressFile --> RawFileCopy
    ShouldCompressFile --> EncryptedFileCopy
    
    RawFileCopy --> CheckedCopy
    EncryptedFileCopy --> CheckedCopy
    
    CheckedCopy --> CreateIndex
    CompressIndex --> CompressDirectory
    CreateIndex --> WriteHeader
```

Sources: [ArcFormats/KiriKiri/ArcXP3.cs:422-560](), [ArcFormats/KiriKiri/ArcXP3.cs:561-591](), [ArcFormats/KiriKiri/ArcXP3.cs:593-657]()

## Integration with GARbro Framework

The XP3 system integrates with the broader GARbro architecture through standard interfaces and the MEF plugin system:

```mermaid
graph TB
    subgraph "GARbro Integration"
        ArchiveFormat["ArchiveFormat<br/>Base Interface"]
        MEFExport["[Export(typeof(ArchiveFormat))]<br/>Plugin Registration"]
        FormatCatalog["FormatCatalog<br/>Format Discovery"]
    end
    
    subgraph "XP3 Implementation"
        Xp3Opener["Xp3Opener<br/>Main Implementation"]
        Signatures["Signatures<br/>0x0d335058, 0x00905A4D"]
        Extensions["Extensions<br/>xp3, exe"]
        ContainedFormats["ContainedFormats<br/>TLG, BMP, PNG, OGG, etc."]
    end
    
    subgraph "UI Integration"
        WidgetXP3["WidgetXP3<br/>XAML Interface"]
        CreateXP3Widget["CreateXP3Widget<br/>Creation Interface"]
        SchemeSelection["Scheme Selection<br/>Encryption Choice"]
    end
    
    subgraph "Configuration"
        Settings["Properties.Settings<br/>Persistent Configuration"]
        XP3Scheme["XP3Scheme<br/>Selected Algorithm"]
        ResourceScheme["ResourceScheme<br/>Serializable Config"]
    end
    
    ArchiveFormat --> Xp3Opener
    MEFExport --> Xp3Opener
    FormatCatalog --> Xp3Opener
    
    Xp3Opener --> Signatures
    Xp3Opener --> Extensions
    Xp3Opener --> ContainedFormats
    
    Xp3Opener --> WidgetXP3
    Xp3Opener --> CreateXP3Widget
    WidgetXP3 --> SchemeSelection
    
    Settings --> XP3Scheme
    XP3Scheme --> ResourceScheme
```

Sources: [ArcFormats/KiriKiri/ArcXP3.cs:80-94](), [ArcFormats/KiriKiri/WidgetXP3.xaml.cs:14-34](), [ArcFormats/KiriKiri/ArcXP3.cs:712-716]()

The KiriKiri XP3 system represents one of the most sophisticated archive format implementations in GARbro, combining flexible encryption schemes, efficient file access patterns, and comprehensive tooling for both reading and writing archives. Its modular encryption system allows it to support dozens of different games while maintaining a consistent programming interface.

---

# Page: Unity Asset System

# Unity Asset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/Unity/ArcASSET.cs](ArcFormats/Unity/ArcASSET.cs)
- [ArcFormats/Unity/ArcUnityFS.cs](ArcFormats/Unity/ArcUnityFS.cs)
- [ArcFormats/Unity/Asset.cs](ArcFormats/Unity/Asset.cs)
- [ArcFormats/Unity/AssetReader.cs](ArcFormats/Unity/AssetReader.cs)
- [ArcFormats/Unity/AudioClip.cs](ArcFormats/Unity/AudioClip.cs)
- [ArcFormats/Unity/AudioFSB5.cs](ArcFormats/Unity/AudioFSB5.cs)
- [ArcFormats/Unity/BundleStream.cs](ArcFormats/Unity/BundleStream.cs)
- [ArcFormats/Unity/Gx4Lib/ArcDAT.cs](ArcFormats/Unity/Gx4Lib/ArcDAT.cs)
- [ArcFormats/Unity/OggStream.cs](ArcFormats/Unity/OggStream.cs)
- [ArcFormats/Unity/ResourcesAssets.cs](ArcFormats/Unity/ResourcesAssets.cs)
- [ArcFormats/Unity/Texture2D.cs](ArcFormats/Unity/Texture2D.cs)
- [ArcFormats/Unity/Vorbis.cs](ArcFormats/Unity/Vorbis.cs)
- [ArcFormats/Unity/strings.dat](ArcFormats/Unity/strings.dat)

</details>



The Unity Asset System provides comprehensive support for Unity game engine asset archives and individual asset files. This system handles two primary Unity archive formats: the traditional Unity Assets format and the newer UnityFS bundle format, along with specialized decoders for Unity-specific asset types including Texture2D images and AudioClip audio files.

For general archive format handling infrastructure, see [Archive Format Support](#4.1). For texture format support beyond Unity-specific formats, see [Image Format Support](#6.2).

## System Architecture

The Unity Asset System is built around a layered architecture that separates format detection, asset parsing, and content decoding into distinct components.

```mermaid
graph TB
    subgraph "Format Detection Layer"
        UnityAssetOpener["UnityAssetOpener"]
        UnityFSOpener["UnityFSOpener"]
    end
    
    subgraph "Asset Parsing Layer"
        Asset["Asset"]
        AssetReader["AssetReader"]
        ResourcesAssetsDeserializer["ResourcesAssetsDeserializer"]
        AssetDeserializer["AssetDeserializer"]
    end
    
    subgraph "Bundle Management"
        UnityBundle["UnityBundle"]
        BundleStream["BundleStream"]
        BundleSegment["BundleSegment"]
    end
    
    subgraph "Asset Type Handlers"
        Texture2D["Texture2D"]
        Texture2DDecoder["Texture2DDecoder"]
        AudioClip["AudioClip"]
    end
    
    subgraph "Core Infrastructure"
        UnityObject["UnityObject"]
        TypeTree["TypeTree"]
        UnityTypeData["UnityTypeData"]
    end
    
    UnityAssetOpener --> Asset
    UnityFSOpener --> AssetDeserializer
    UnityAssetOpener --> ResourcesAssetsDeserializer
    
    Asset --> AssetReader
    Asset --> UnityObject
    Asset --> UnityTypeData
    
    AssetDeserializer --> UnityBundle
    UnityBundle --> BundleStream
    BundleStream --> BundleSegment
    
    UnityObject --> TypeTree
    UnityTypeData --> TypeTree
    
    Asset --> Texture2D
    Asset --> AudioClip
    Texture2D --> Texture2DDecoder
    
    UnityAssetOpener --> Texture2DDecoder
    UnityFSOpener --> Texture2DDecoder
```

Sources: [ArcFormats/Unity/ArcASSET.cs:34-145](), [ArcFormats/Unity/ArcUnityFS.cs:38-451](), [ArcFormats/Unity/Asset.cs:41-481]()

## Core Asset Infrastructure

### Asset and UnityObject Classes

The `Asset` class [ArcFormats/Unity/Asset.cs:41-139]() serves as the foundation for Unity asset file parsing, managing format versioning, endianness, and object collections. Each `UnityObject` [ArcFormats/Unity/Asset.cs:161-298]() represents an individual asset within the file.

```mermaid
graph LR
    Asset["Asset"] --> UnityObject["UnityObject"]
    Asset --> UnityTypeData["UnityTypeData"]
    Asset --> AssetReader["AssetReader"]
    
    UnityObject --> TypeTree["TypeTree"]
    UnityObject --> AssetReader
    
    UnityTypeData --> TypeTree
    UnityTypeData --> ClassIds["ClassIds[]"]
    UnityTypeData --> Hashes["Hashes[]"]
    
    TypeTree --> Children["Children[]"]
    TypeTree --> StringsData["strings.dat"]
```

| Component | Purpose |
|-----------|---------|
| `Asset.m_format` | Unity format version for compatibility handling |
| `Asset.m_is_little_endian` | Endianness flag for cross-platform support |
| `UnityObject.TypeId` | Asset type identifier for object classification |
| `UnityObject.PathId` | Unique identifier within the asset file |
| `TypeTree` | Hierarchical type information for deserialization |

Sources: [ArcFormats/Unity/Asset.cs:41-139](), [ArcFormats/Unity/Asset.cs:161-298](), [ArcFormats/Unity/Asset.cs:421-481]()

### AssetReader Infrastructure

The `AssetReader` class [ArcFormats/Unity/AssetReader.cs:37-220]() provides format-aware binary stream reading with dynamic endianness handling and Unity-specific alignment requirements.

```mermaid
graph TD
    AssetReader["AssetReader"] --> SetupReaders["SetupReaders()"]
    SetupReaders --> ReadInt32["ReadInt32"]
    SetupReaders --> ReadId["ReadId"]
    SetupReaders --> ReadOffset["ReadOffset"]
    SetupReaders --> Align["Align"]
    
    SetupReaders --> FormatCheck{"Format >= 14?"}
    FormatCheck -->|Yes| LongIds["64-bit IDs"]
    FormatCheck -->|No| ShortIds["32-bit IDs"]
    
    SetupReaders --> EndianCheck{"Little Endian?"}
    EndianCheck -->|Yes| LittleEndian["Direct reading"]
    EndianCheck -->|No| BigEndian["BigEndian conversion"]
```

Sources: [ArcFormats/Unity/AssetReader.cs:70-128]()

## Unity Assets Archive Format

The traditional Unity Assets format is handled by `UnityAssetOpener` [ArcFormats/Unity/ArcASSET.cs:34-113](), which processes standalone `.assets` files containing serialized Unity objects.

### Asset File Structure

```mermaid
graph TD
    AssetFile["Unity Asset File"] --> Header["Header"]
    AssetFile --> TypeData["Type Data"]
    AssetFile --> ObjectTable["Object Table"]
    AssetFile --> StringTable["String Table"]
    AssetFile --> ObjectData["Object Data"]
    
    Header --> Format["Format Version"]
    Header --> FileSize["File Size"]
    Header --> DataOffset["Data Offset"]
    
    TypeData --> ClassIds["Class IDs"]
    TypeData --> TypeTrees["Type Trees"]
    TypeData --> Hashes["Type Hashes"]
    
    ObjectTable --> ObjectCount["Object Count"]
    ObjectTable --> ObjectEntries["Object Entries[]"]
    
    ObjectEntries --> PathId["Path ID"]
    ObjectEntries --> Offset["Data Offset"]
    ObjectEntries --> Size["Data Size"]
    ObjectEntries --> TypeId["Type ID"]
```

### Resource Bundle Integration

Unity Assets files can reference external resource bundles for streaming assets like textures and audio:

```mermaid
graph LR
    AssetEntry["AssetEntry"] --> Bundle["Bundle?"]
    AssetEntry --> AssetObject["AssetObject"]
    
    Bundle -->|Present| ExternalFile["External .resS file"]
    Bundle -->|Missing| InlineData["Inline asset data"]
    
    UnityResourcesAsset["UnityResourcesAsset"] --> ResourceMap["ResourceMap"]
    ResourceMap --> BundleName["Bundle Name"]
    ResourceMap --> ArcView["ArcView"]
```

Sources: [ArcFormats/Unity/ArcASSET.cs:71-113](), [ArcFormats/Unity/ArcASSET.cs:115-144](), [ArcFormats/Unity/ResourcesAssets.cs:31-186]()

## UnityFS Bundle System

The UnityFS format represents Unity's newer bundle system, handled by `UnityFSOpener` [ArcFormats/Unity/ArcUnityFS.cs:38-175]() and supporting compressed segments and streaming assets.

### UnityFS Architecture

```mermaid
graph TD
    UnityFSFile["UnityFS File"] --> FSHeader["FS Header"]
    UnityFSFile --> IndexData["Index Data"]
    UnityFSFile --> SegmentData["Segment Data"]
    
    FSHeader --> Signature["'UnityFS' + Version"]
    FSHeader --> IndexSize["Index Size"]
    FSHeader --> Flags["Compression Flags"]
    
    IndexData --> SegmentCount["Segment Count"]
    IndexData --> SegmentInfo["Segment Info[]"]
    IndexData --> BundleCount["Bundle Count"]
    IndexData --> BundleInfo["Bundle Info[]"]
    
    SegmentInfo --> UnpackedSize["Unpacked Size"]
    SegmentInfo --> PackedSize["Packed Size"]
    SegmentInfo --> Compression["Compression Type"]
    
    BundleInfo --> BundleName["Bundle Name"]
    BundleInfo --> BundleOffset["Bundle Offset"]
    BundleInfo --> BundleSize["Bundle Size"]
```

### Compression Support

UnityFS supports multiple compression algorithms handled in the bundle stream:

| Compression ID | Algorithm | Handler |
|----------------|-----------|---------|
| 0 | None | Direct copy |
| 1 | LZMA | `LzmaDecompressBlock()` |
| 2, 3 | LZ4 | `Lz4Compressor.DecompressBlock()` |

Sources: [ArcFormats/Unity/ArcUnityFS.cs:51-104](), [ArcFormats/Unity/BundleStream.cs:108-138]()

### Bundle Stream Management

The `BundleStream` class [ArcFormats/Unity/BundleStream.cs:38-227]() provides transparent access to segmented and compressed bundle data:

```mermaid
graph LR
    BundleStream["BundleStream"] --> Segments["BundleSegment[]"]
    BundleStream --> Position["m_position"]
    BundleStream --> CurrentSegment["m_current_segment"]
    
    Segments --> IsCompressed{"IsCompressed?"}
    IsCompressed -->|Yes| ReadCompressed["ReadCompressedSegment()"]
    IsCompressed -->|No| DirectRead["Direct file read"]
    
    ReadCompressed --> DecompressionBuffer["m_buffer"]
    ReadCompressed --> CompressionMethod{"Method?"}
    CompressionMethod --> LZMA["LZMA decode"]
    CompressionMethod --> LZ4["LZ4 decode"]
```

Sources: [ArcFormats/Unity/BundleStream.cs:38-227](), [ArcFormats/Unity/ArcUnityFS.cs:202-212]()

## Texture2D Asset Handling

Unity textures are processed through the `Texture2D` class [ArcFormats/Unity/Texture2D.cs:53-214]() and decoded via `Texture2DDecoder` [ArcFormats/Unity/Texture2D.cs:216-367]().

### Texture Format Support

```mermaid
graph TD
    Texture2D["Texture2D"] --> Format{"m_TextureFormat"}
    
    Format --> Uncompressed["Uncompressed Formats"]
    Format --> Compressed["Compressed Formats"]
    Format --> PixelConverted["Conversion Required"]
    
    Uncompressed --> Alpha8["Alpha8"]
    Uncompressed --> RGB24["RGB24"]
    Uncompressed --> BGRA32["BGRA32"]
    Uncompressed --> RGB565["RGB565"]
    
    Compressed --> DXT1["DXT1"]
    Compressed --> DXT5["DXT5"]
    Compressed --> BC7["BC7"]
    
    PixelConverted --> ARGB32["ARGB32"]
    PixelConverted --> RGBA32["RGBA32"]
    PixelConverted --> ARGB4444["ARGB4444"]
    
    DXT1 --> DxtDecoder["DxtDecoder.UnpackDXT1()"]
    DXT5 --> DxtDecoder
    BC7 --> Bc7Decoder["Bc7Decoder.Unpack()"]
    
    ARGB32 --> ConvertArgb["ConvertArgb()"]
    RGBA32 --> ConvertRgba["ConvertRgba()"]
    ARGB4444 --> ConvertArgb16["ConvertArgb16()"]
```

### Version-Specific Loading

Texture2D loading adapts to different Unity versions through specialized load methods:

| Method | Unity Versions | Key Differences |
|--------|----------------|-----------------|
| `Load()` | <= 2017.1.x | Basic field set |
| `Load2017()` | 2017.3.1f1, 2017.4.3f1 | Additional fallback fields |
| `Load2021()` | 2021.1.3f1 | MipsStripped field |

Sources: [ArcFormats/Unity/Texture2D.cs:74-194](), [ArcFormats/Unity/Texture2D.cs:216-367]()

## Audio Asset Support

Unity audio assets are handled through `AudioClip` [ArcFormats/Unity/AudioClip.cs:45-96]() with support for both embedded and streamed audio data.

### AudioClip Structure

```mermaid
graph LR
    AudioClip["AudioClip"] --> Properties["Audio Properties"]
    AudioClip --> Source["m_Source"]
    AudioClip --> Data["Audio Data"]
    
    Properties --> Channels["m_Channels"]
    Properties --> Frequency["m_Frequency"]
    Properties --> BitsPerSample["m_BitsPerSample"]
    Properties --> Length["m_Length"]
    
    Source -->|Present| ExternalAudio["External audio file"]
    Source -->|Empty| EmbeddedAudio["Embedded in asset"]
    
    Data --> Offset["m_Offset"]
    Data --> Size["m_Size"]
    Data --> CompressionFormat["m_CompressionFormat"]
```

### Audio Format Integration

AudioClip assets can reference external audio files in various formats supported by the `AudioFormat` enum [ArcFormats/Unity/AudioClip.cs:28-43]():

| Format ID | Type | Common Usage |
|-----------|------|--------------|
| 14 | OggVorbis | Compressed audio |
| 20 | Wav | Uncompressed PCM |
| 13 | Mpeg | MP3 compressed audio |

Sources: [ArcFormats/Unity/AudioClip.cs:45-96](), [ArcFormats/Unity/AudioClip.cs:28-43](), [ArcFormats/Unity/ArcUnityFS.cs:417-435]()

## Integration with Format Catalog

The Unity Asset System integrates with GARbro's MEF-based plugin architecture through exported format classes:

```mermaid
graph LR
    MEF["MEF Container"] --> UnityAssetOpener["[Export] UnityAssetOpener"]
    MEF --> UnityFSOpener["[Export] UnityFSOpener"]
    
    UnityAssetOpener --> ArchiveFormat["ArchiveFormat"]
    UnityFSOpener --> ArchiveFormat
    
    ArchiveFormat --> TryOpen["TryOpen()"]
    ArchiveFormat --> OpenEntry["OpenEntry()"]
    ArchiveFormat --> OpenImage["OpenImage()"]
    
    OpenImage --> Texture2DDecoder["Texture2DDecoder"]
    OpenEntry --> BundleStream["BundleStream"]
```

The system provides specialized image decoder creation for Texture2D assets through the `OpenImage()` method [ArcFormats/Unity/ArcASSET.cs:81-112](), enabling direct preview and conversion of Unity textures in the GARbro interface.

Sources: [ArcFormats/Unity/ArcASSET.cs:33-41](), [ArcFormats/Unity/ArcUnityFS.cs:37-44](), [ArcFormats/Unity/ArcASSET.cs:81-112](), [ArcFormats/Unity/ArcUnityFS.cs:123-159]()

---

# Page: ShiinaRio and TopCat Archives

# ShiinaRio and TopCat Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/Blowfish.cs](ArcFormats/Blowfish.cs)
- [ArcFormats/CatSystem/ArcINT.cs](ArcFormats/CatSystem/ArcINT.cs)
- [ArcFormats/CatSystem/WidgetINT.xaml](ArcFormats/CatSystem/WidgetINT.xaml)
- [ArcFormats/CatSystem/WidgetINT.xaml.cs](ArcFormats/CatSystem/WidgetINT.xaml.cs)
- [ArcFormats/Crc16.cs](ArcFormats/Crc16.cs)
- [ArcFormats/Crc32.cs](ArcFormats/Crc32.cs)
- [ArcFormats/KiriKiri/ChainReactionCrypt.cs](ArcFormats/KiriKiri/ChainReactionCrypt.cs)
- [ArcFormats/ShiinaRio/ArcWARC.cs](ArcFormats/ShiinaRio/ArcWARC.cs)
- [ArcFormats/ShiinaRio/WarcEncryption.cs](ArcFormats/ShiinaRio/WarcEncryption.cs)
- [ArcFormats/TopCat/ArcTCD1.cs](ArcFormats/TopCat/ArcTCD1.cs)
- [ArcFormats/TopCat/ArcTCD3.cs](ArcFormats/TopCat/ArcTCD3.cs)
- [ArcFormats/TopCat/ImageSPD.cs](ArcFormats/TopCat/ImageSPD.cs)

</details>



This document covers the implementation of two sophisticated archive systems with complex multi-stage decryption mechanisms: **ShiinaRio WARC archives** and **TopCat TCD archives**. Both systems feature game-specific encryption schemes, version-dependent behavior, and specialized handling for different entry types.

For general archive format handling patterns, see [ArcFormats Main Library](#4.1). For other game engine archive systems, see [Additional Notable Formats](#5.5).

## ShiinaRio WARC Archive System

The ShiinaRio system implements archives for the ShiinaRio visual novel engine, featuring sophisticated multi-layer encryption with game-specific schemes and version-dependent decryption algorithms.

### System Architecture

**ShiinaRio WARC Archive Class Hierarchy**
```mermaid
graph TB
    WarOpener["WarOpener<br/>ArchiveFormat"] --> WarcFile["WarcFile<br/>ArcFile + Decoder"]
    
    WarOpener --> Decoder["Decoder<br/>Encryption Engine"]
    Decoder --> EncryptionScheme["EncryptionScheme<br/>Game-Specific Parameters"]
    
    EncryptionScheme --> CryptKey["CryptKey[]<br/>Base Encryption"]
    EncryptionScheme --> HelperKey["HelperKey[]<br/>Advanced Schemes"]
    EncryptionScheme --> ShiinaImage["ShiinaImage<br/>IByteArray"]
    EncryptionScheme --> ExtraCrypt["ExtraCrypt<br/>IDecryptExtra"]
    
    ExtraCrypt --> KeyDecryptBase["KeyDecryptBase"]
    KeyDecryptBase --> ShojoMamaCrypt["ShojoMamaCrypt"]
    KeyDecryptBase --> YuruPlusCrypt["YuruPlusCrypt"] 
    KeyDecryptBase --> TestamentCrypt["TestamentCrypt"]
    KeyDecryptBase --> MakiFesCrypt["MakiFesCrypt"]
    
    ExtraCrypt --> MajimeCrypt["MajimeCrypt"]
    MajimeCrypt --> NyaruCrypt["NyaruCrypt"]
    
    ExtraCrypt --> AlcotCrypt["AlcotCrypt"]
    ExtraCrypt --> DodakureCrypt["DodakureCrypt"]
    ExtraCrypt --> JokersCrypt["JokersCrypt"]
```

Sources: [ArcFormats/ShiinaRio/ArcWARC.cs:48-57](), [ArcFormats/ShiinaRio/WarcEncryption.cs:32-47](), [ArcFormats/ShiinaRio/WarcEncryption.cs:649-873]()

### Multi-Stage Decryption Process

**WARC Entry Decryption Pipeline**
```mermaid
flowchart TD
    RawEntry["Raw Archive Entry<br/>WarcEntry"] --> SigCheck["Signature Check<br/>sig ^ (unpacked_size ^ 0x82AD82)"]
    
    SigCheck --> Stage1{"Stage 1<br/>Basic Decryption<br/>Flags & 0x80000000"}
    Stage1 -->|Encrypted| BasicDecrypt["Decoder.Decrypt()<br/>Content Decryption"]
    Stage1 -->|Not Encrypted| Stage2
    
    BasicDecrypt --> Stage2{"Stage 2<br/>Extra Decryption<br/>ExtraCrypt != null"}
    Stage2 -->|Has Extra| ExtraDecrypt["ExtraCrypt.Decrypt()<br/>Game-Specific Logic"]
    Stage2 -->|No Extra| Stage3
    
    ExtraDecrypt --> Stage3{"Stage 3<br/>Secondary Decryption<br/>Flags & 0x20000000"}
    Stage3 -->|Needs Decrypt2| Decrypt2["Decoder.Decrypt2()<br/>Additional Layer"]
    Stage3 -->|No Decrypt2| CompressionCheck
    
    Decrypt2 --> CompressionCheck{"Compression Check<br/>Signature & 0xffffff"}
    CompressionCheck -->|YH1| UnpackYH1["UnpackYH1<br/>Huffman Decompression"]
    CompressionCheck -->|YPK| UnpackYPK["UnpackYPK<br/>ZLib Decompression"] 
    CompressionCheck -->|YLZ| UnpackYLZ["UnpackYLZ<br/>Custom LZ Decompression"]
    CompressionCheck -->|Other| PostProcess
    
    UnpackYH1 --> PostDecrypt{"Post-Decompression<br/>Decrypt"]
    UnpackYPK --> PostDecrypt
    UnpackYLZ --> PostDecrypt
    
    PostDecrypt -->|Flags & 0x40000000| PostDecrypt2["Decoder.Decrypt2()"]
    PostDecrypt -->|ExtraCrypt exists| PostExtra["ExtraCrypt.Decrypt()<br/>flags 0x204"]
    PostDecrypt2 --> PostExtra
    PostExtra --> PostProcess
    
    PostProcess["Final Entry Data"]
```

Sources: [ArcFormats/ShiinaRio/ArcWARC.cs:155-203](), [ArcFormats/ShiinaRio/WarcEncryption.cs:80-100]()

### Encryption Scheme Variants

The system supports numerous game-specific encryption implementations through the `IDecryptExtra` interface:

| Implementation | Game/Series | Key Features |
|----------------|-------------|--------------|
| `ShojoMamaCrypt` | Shoujo Mama | Custom key initialization, 0xFF encrypted size |
| `YuruPlusCrypt` | Yuru series | 0x100 encrypted size, offset 0x204 |
| `TestamentCrypt` | Shinigami no Testament | Reverse key order initialization |
| `MakiFesCrypt` | Maki Fes | Linear congruential generator |
| `MajimeCrypt` | Majime series | Bit rotation operations |
| `NyaruCrypt` | Nyaru series | Modified Majime with different offsets |
| `AlcotCrypt` | Alcot games | CRC16-based encryption |
| `DodakureCrypt` | Dodakure | RLE decompression with special signature |
| `JokersCrypt` | Jokers series | Arithmetic coding decompression |

Sources: [ArcFormats/ShiinaRio/WarcEncryption.cs:722-1037]()

## TopCat TCD Archive System

The TopCat system handles TCD archives with hierarchical directory structures and entry-specific encryption keys, supporting multiple format versions (TCD1, TCD2, TCD3).

### Archive Format Versions

**TopCat TCD Format Evolution**
```mermaid
graph LR
    TCD1["TCD1 Format<br/>Tcd1Opener<br/>Simple Structure"] --> TCD2["TCD2 Format<br/>TcdReaderV2<br/>Variable Names"]
    TCD2 --> TCD3["TCD3 Format<br/>TcdReaderV3<br/>Fixed Names"]
    
    TCD1 --> SimpleDecrypt["Simple Name XOR<br/>0x57 offset"]
    TCD2 --> CommonFeatures["Common Features<br/>TcdIndexReader"]
    TCD3 --> CommonFeatures
    
    CommonFeatures --> HierarchicalDirs["Hierarchical Directories<br/>TcdSection + TcdDirEntry"]
    CommonFeatures --> NameDecryption["Name Decryption<br/>section_key XOR"]
    CommonFeatures --> EntryTypes["Multiple Entry Types<br/>TCT, TSF, SPD, OGG, WAV"]
```

Sources: [ArcFormats/TopCat/ArcTCD3.cs:77-113](), [ArcFormats/TopCat/ArcTCD1.cs:33-89]()

### TCD Entry Processing System

**TCD Entry Opening and Decryption Flow**
```mermaid
flowchart TD
    OpenEntry["TcdOpener.OpenEntry()<br/>Entry Selection"] --> ExtCheck{"Extension Check"}
    
    ExtCheck -->|.OGG| RestoreOgg["RestoreOggStream()<br/>Fix CRC32 checksums"]
    ExtCheck -->|.TSF/.TCT| OpenScript["OpenScript()<br/>LZ + Rotation Decrypt"]
    ExtCheck -->|.SPD| OpenSpdc["OpenSpdc()<br/>Image Entry Processing"]
    ExtCheck -->|Other| BaseOpen["base.OpenEntry()"]
    
    OpenSpdc --> SpdSigCheck{"SPD Signature Check<br/>SPDC/SPD8/SPD7"}
    SpdSigCheck -->|Valid| DirectStream["Direct Stream"]
    SpdSigCheck -->|Invalid| HeaderDecrypt["Header Decryption<br/>header_key = header[0x12] + header[0x10]"]
    
    HeaderDecrypt --> SpdcCheck{"SPDC Check<br/>After Header Decrypt"}
    SpdcCheck -->|Valid| DirectStream
    SpdcCheck -->|Invalid| KeySearch["Key Search<br/>TcdArchive.Key lookup"]
    
    KeySearch --> TryKnownKeys["Try KnownKeys.Values<br/>signature + key * (index + 3)"]
    TryKnownKeys -->|Found| SetKey["Set TcdArchive.Key"]
    TryKnownKeys -->|Not Found| DirectStream
    
    SetKey --> UnsafeDecrypt["Unsafe Header Decrypt<br/>dw[i] += key * (index + 3 + i)"]
    UnsafeDecrypt --> PrefixStream["PrefixStream<br/>header + rest"]
    
    OpenScript --> LzUnpack["UnpackLz()<br/>LZSS-style decompression"]
    LzUnpack --> ScriptDecrypt["DecryptScript()<br/>Binary.RotByteR(data[i], 1)"]
    
    RestoreOgg --> OggFix["OGG Page Processing<br/>Fix segment tables + CRC"]
    
    DirectStream --> FinalStream["Final Stream"]
    PrefixStream --> FinalStream
    ScriptDecrypt --> FinalStream
    OggFix --> FinalStream
```

Sources: [ArcFormats/TopCat/ArcTCD3.cs:116-256]()

### TCD Index Structure

The TCD archive format uses a complex hierarchical index structure with multiple sections for different file types:

**TCD Index Organization**
```mermaid
graph TB
    subgraph "Archive Header"
        Signature["Signature<br/>'TCD2'/'TCD3'"]
        EntryCount["Entry Count<br/>Total files"]
    end
    
    subgraph "Section Headers"
        Sect0["Section 0<br/>Extension[0] (.TCT)"]
        Sect1["Section 1<br/>Extension[1] (.TSF)"]
        Sect2["Section 2<br/>Extension[2] (.SPD)"]
        Sect3["Section 3<br/>Extension[3] (.OGG)"]
        Sect4["Section 4<br/>Extension[4] (.WAV)"]
    end
    
    subgraph "Per-Section Data"
        DirNames["Directory Names<br/>Encrypted with section_key"]
        DirEntries["Directory Entries<br/>TcdDirEntry[]"]
        FileNames["File Names<br/>Encrypted with section_key"]
        Offsets["File Offsets<br/>uint[] array"]
    end
    
    EntryCount --> Sect0
    Sect0 --> DirNames
    DirNames --> DirEntries
    DirEntries --> FileNames
    FileNames --> Offsets
```

Sources: [ArcFormats/TopCat/ArcTCD3.cs:259-333](), [ArcFormats/TopCat/ArcTCD3.cs:35-47]()

## Shared Architecture Patterns

Both systems demonstrate common patterns in GARbro's archive handling:

### Common Encryption Interfaces

Both systems implement game-specific encryption through well-defined interfaces:

- **ShiinaRio**: `IDecryptExtra` interface with `Decrypt()` and `Encrypt()` methods
- **TopCat**: Direct key-based XOR operations with index-dependent transformations

### Entry Type Specialization

Both formats handle different file types with specialized processing:

- **WARC**: Compression type detection (YH1, YPK, YLZ) with format-specific decompression
- **TCD**: Extension-based processing (.SPD images, .OGG audio, .TSF/.TCT scripts)

### Scheme Management

Both systems use external scheme configuration:

- **ShiinaRio**: `WarcScheme` with `EncryptionScheme[]` array for known game titles  
- **TopCat**: `TcdScheme` with `Dictionary<string, int>` for known encryption keys

Sources: [ArcFormats/ShiinaRio/ArcWARC.cs:59-78](), [ArcFormats/TopCat/ArcTCD3.cs:71-96]()

---

# Page: Cyberworks and TinkerBell Systems

# Cyberworks and TinkerBell Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/CatSystem/ImageHG3.cs](ArcFormats/CatSystem/ImageHG3.cs)
- [ArcFormats/Cyberworks/ArcAPP.cs](ArcFormats/Cyberworks/ArcAPP.cs)
- [ArcFormats/Cyberworks/ArcDAT.cs](ArcFormats/Cyberworks/ArcDAT.cs)
- [ArcFormats/Cyberworks/ImageTINK.cs](ArcFormats/Cyberworks/ImageTINK.cs)
- [ArcFormats/Kaguya/ArcAN21.cs](ArcFormats/Kaguya/ArcAN21.cs)
- [ArcFormats/Kaguya/ArcANM.cs](ArcFormats/Kaguya/ArcANM.cs)
- [ArcFormats/Kaguya/ArcLIN2.cs](ArcFormats/Kaguya/ArcLIN2.cs)
- [ArcFormats/Kaguya/ArcLINK.cs](ArcFormats/Kaguya/ArcLINK.cs)
- [ArcFormats/Kaguya/ImageAO.cs](ArcFormats/Kaguya/ImageAO.cs)
- [ArcFormats/Kaguya/ImageAP.cs](ArcFormats/Kaguya/ImageAP.cs)
- [ArcFormats/Musica/ArcSQZ.cs](ArcFormats/Musica/ArcSQZ.cs)
- [ArcFormats/ShiinaRio/ImageS25.cs](ArcFormats/ShiinaRio/ImageS25.cs)

</details>



This page documents the Cyberworks and TinkerBell archive and image format support system, which handles game resources from visual novels published by these companies. The system features sophisticated scheme-based encryption for images and complex archive naming conventions that require specialized parsing logic.

For information about other visual novel engine formats, see [KiriKiri XP3 Archives](#5.1) and [ShiinaRio and TopCat Archives](#5.3).

## System Architecture

The Cyberworks/TinkerBell system consists of multiple interrelated components that handle archive detection, table of contents parsing, and encrypted image decoding.

```mermaid
graph TB
    subgraph "Archive Format Handlers"
        DatOpener["DatOpener<br/>Main DAT Archive Handler"]
        OldDatOpener["OldDatOpener<br/>Legacy Format Handler"]
        OldDatOpener2["OldDatOpener2<br/>Alternative Legacy Handler"]
        AppOpener["AppOpener<br/>WendyBell APP Format"]
    end
    
    subgraph "Archive Implementations"
        BellArchive["BellArchive<br/>Encrypted Archive Container"]
        ArcFile["ArcFile<br/>Standard Archive"]
    end
    
    subgraph "Name Parsing System"
        ArcNameParser["ArcNameParser<br/>Standard Archive Names"]
        DatNameParser["DatNameParser<br/>DAT File Names"]
        PatchNameParser["PatchNameParser<br/>Patch Archive Names"]
        InKyouParser["InKyouParser<br/>Special Game Names"]
        OldArcNameParser["OldArcNameParser<br/>Legacy Names"]
    end
    
    subgraph "Table Processing"
        TocUnpacker["TocUnpacker<br/>LZSS TOC Decompression"]
        ArcIndexReader["ArcIndexReader<br/>Modern Index Parser"]
        DatIndexReader["DatIndexReader<br/>Legacy Index Parser"]
        AppendixReader["AppendixReader<br/>WendyBell Index Parser"]
    end
    
    subgraph "Image Processing"
        AImageReader["AImageReader<br/>Encrypted Image Decoder"]
        AImageScheme["AImageScheme<br/>Encryption Parameters"]
        SchemeMap["SchemeMap<br/>Game-Specific Schemes"]
    end
    
    DatOpener --> ArcNameParser
    DatOpener --> DatNameParser
    DatOpener --> PatchNameParser
    DatOpener --> InKyouParser
    DatOpener --> TocUnpacker
    DatOpener --> ArcIndexReader
    DatOpener --> BellArchive
    
    OldDatOpener --> OldArcNameParser
    OldDatOpener --> DatIndexReader
    OldDatOpener2 --> DatIndexReader
    
    AppOpener --> AppendixReader
    
    BellArchive --> AImageScheme
    AImageReader --> AImageScheme
    AImageScheme --> SchemeMap
    
    TocUnpacker --> ArcIndexReader
    TocUnpacker --> DatIndexReader
    TocUnpacker --> AppendixReader
```

Sources: [ArcFormats/Cyberworks/ArcDAT.cs:178-503](), [ArcFormats/Cyberworks/ArcAPP.cs:31-102]()

## Archive Format Detection Pipeline

The system uses a sophisticated multi-stage process to identify and parse archive files based on naming patterns and metadata.

```mermaid
flowchart TD
    ArcFile["Archive File Input"] --> NameAnalysis["Parse Archive Name"]
    NameAnalysis --> ParserSelection{"Select Name Parser"}
    
    ParserSelection -->|Standard| ArcNameParser["ArcNameParser<br/>Pattern: 0?(\d)([a-z])?"]
    ParserSelection -->|DAT files| DatNameParser["DatNameParser<br/>Pattern: d[a-z]+?[ah]?.dat"]
    ParserSelection -->|Patches| PatchNameParser["PatchNameParser<br/>Pattern: patch0[2468].dat"]
    ParserSelection -->|Special| InKyouParser["InKyouParser<br/>Pattern: (inyoukyou_kuon|mugen.*).app"]
    ParserSelection -->|Legacy| OldArcNameParser["OldArcNameParser<br/>Pattern: Arc0\d.*"]
    
    ArcNameParser --> TocDiscovery["Locate TOC File"]
    DatNameParser --> TocDiscovery
    PatchNameParser --> TocDiscovery
    InKyouParser --> TocDiscovery
    OldArcNameParser --> TocDiscovery
    
    TocDiscovery --> TocUnpacker["TocUnpacker.Unpack()"]
    TocUnpacker --> IndexReader{"Select Index Reader"}
    
    IndexReader -->|Modern| ArcIndexReader["ArcIndexReader.Read()"]
    IndexReader -->|Legacy| DatIndexReader["DatIndexReader.Read()"]
    
    ArcIndexReader --> ArchiveCreation["Create BellArchive or ArcFile"]
    DatIndexReader --> ArchiveCreation
    
    ArchiveCreation --> MetaAnalysis["Parse Game Metadata"]
    MetaAnalysis --> SchemeSelection["Select AImageScheme"]
    SchemeSelection --> FinalArchive["Configured Archive"]
```

Sources: [ArcFormats/Cyberworks/ArcDAT.cs:77-165](), [ArcFormats/Cyberworks/ArcDAT.cs:194-229]()

## Table of Contents Processing

The system employs a specialized unpacking mechanism for compressed table of contents data.

### TocUnpacker Architecture

```mermaid
graph LR
    subgraph "TOC Structure"
        Header["Encoded Size Headers<br/>num_length bytes each"]
        PackedData["LZSS Compressed Data"]
    end
    
    subgraph "TocUnpacker"
        DecodeDecimal["DecodeDecimal()<br/>XOR 0x7F decoding"]
        LzssDecomp["LZSS Decompression"]
        Validation["Size Validation"]
    end
    
    subgraph "Index Readers"
        EntryParsing["Entry Information"]
        TypeDetection["File Type Detection"]
        OffsetCalculation["Archive Index Mapping"]
    end
    
    Header --> DecodeDecimal
    PackedData --> LzssDecomp
    DecodeDecimal --> Validation
    LzssDecomp --> EntryParsing
    EntryParsing --> TypeDetection
    TypeDetection --> OffsetCalculation
```

The `TocUnpacker.DecodeDecimal()` method uses a custom encoding where each byte is XOR'd with `0x7F`:

| Input Format | Decoding Process | Purpose |
|--------------|------------------|---------|
| `num_length` bytes | XOR each byte with 0x7F, multiply by powers of 10 | Unpacked size |
| `num_length` bytes | Same process | Packed size |
| Variable data | LZSS decompression | Archive index |

Sources: [ArcFormats/Cyberworks/ArcDAT.cs:505-577](), [ArcFormats/Cyberworks/ArcDAT.cs:555-566]()

## Image Decryption System

The image decryption system uses game-specific schemes to decrypt and decode TinkerBell encrypted images.

### AImageScheme Structure

```mermaid
graph TB
    subgraph "AImageScheme Components"
        Value1["Value1: byte<br/>Encoding parameter"]
        Value2["Value2: byte<br/>ID verification"]
        Value3["Value3: byte<br/>Zero replacement"]
        HeaderOrder["HeaderOrder: byte[]<br/>Field reordering map"]
        Flipped["Flipped: bool<br/>Vertical flip flag"]
    end
    
    subgraph "Header Fields (AImageHeader enum)"
        Flags["Flags (0)"]
        Field1["Field1 (1)"]
        Field2["Field2 (2)"]
        Height["Height (3)"]
        Width["Width (4)"]
        UnpackedSize["UnpackedSize (5)"]
        AlphaSize["AlphaSize (6)"]
        BitsSize["BitsSize (7)"]
    end
    
    subgraph "Decoding Process"
        GetInt["GetInt() method<br/>Custom integer decoding"]
        SchemeValidation["ID == scheme.Value2"]
        HeaderReconstruction["Reorder using HeaderOrder"]
    end
    
    HeaderOrder --> HeaderReconstruction
    Value1 --> GetInt
    Value2 --> SchemeValidation
    Value3 --> GetInt
    GetInt --> HeaderReconstruction
```

Sources: [ArcFormats/Cyberworks/ImageTINK.cs:35-46](), [ArcFormats/Cyberworks/ArcDAT.cs:372-385]()

### Image Decoding Pipeline

```mermaid
flowchart TD
    ImageEntry["Image Entry"] --> TypeCheck["Check Image Type"]
    TypeCheck -->|'a' or 'd'| SchemeValidation["Verify scheme.Value2"]
    TypeCheck -->|'b' or 'c'| PngExtraction["Extract Embedded PNG"]
    
    SchemeValidation --> HeaderDecoding["Decode Custom Header"]
    HeaderDecoding --> FormatDetection{"Determine Format Version"}
    
    FormatDetection -->|flags == 0| CopyV0["CopyV0()<br/>Direct copy"]
    FormatDetection -->|flags & 6 == 2| UnpackV2["UnpackV2()<br/>RGB + Alpha maps"]
    FormatDetection -->|flags & 6 == 6| UnpackV6Variants{"V6 Variants"}
    FormatDetection -->|bits_size > 0| UnpackV1["UnpackV1()<br/>Alpha map + RGB"]
    
    UnpackV6Variants -->|bits_size == 0| CopyV6["CopyV6()<br/>Separate alpha/RGB"]
    UnpackV6Variants -->|type == 'd' + baseline| UnpackV6d["UnpackV6d()<br/>Differential with baseline"]
    UnpackV6Variants -->|standard| UnpackV6["UnpackV6()<br/>RGB + Alpha maps"]
    
    CopyV0 --> BaselineBlending["Optional Baseline Blending"]
    UnpackV1 --> BaselineBlending
    UnpackV2 --> BaselineBlending
    CopyV6 --> BaselineBlending
    UnpackV6 --> BaselineBlending
    UnpackV6d --> BaselineBlending
    
    BaselineBlending --> ImageCreation["Create ImageData"]
    PngExtraction --> ImageCreation
```

Sources: [ArcFormats/Cyberworks/ImageTINK.cs:174-210](), [ArcFormats/Cyberworks/ImageTINK.cs:311-330]()

## Baseline Image System

The system supports overlay images that reference baseline images for composition. This enables efficient storage of image variants.

### Baseline Discovery Process

```mermaid
graph TD
    OverlayImage["Overlay Image (type 'd' or 'a')"] --> HeaderCheck["Check header[0] flags"]
    HeaderCheck -->|flags & 1 == 1| SearchBackward["Search backward in archive"]
    
    SearchBackward --> PrevImage["Previous image entry"]
    PrevImage --> TypeCheck{"Check image type"}
    
    TypeCheck -->|'d'| Continue["Continue search"]
    TypeCheck -->|'a'| ValidateScheme["Validate scheme.Value2"]
    TypeCheck -->|'b'/'c'| ExtractPng["Extract PNG baseline"]
    
    ValidateScheme --> BaseHeaderCheck["Check base_header[0]"]
    BaseHeaderCheck -->|!= 1| DimensionCheck["Verify same dimensions"]
    DimensionCheck -->|Match| UseBaseline["Set as baseline"]
    
    ExtractPng --> DimensionCheck
    UseBaseline --> BlendOperation["Blend with overlay"]
    Continue --> PrevImage
```

The baseline system allows for memory-efficient storage where multiple overlay images can reference a single base image, reducing redundancy in character sprite variations or scene backgrounds.

Sources: [ArcFormats/Cyberworks/ImageTINK.cs:107-172]()

## Scheme Management System

The system maintains a registry of game-specific encryption schemes accessed through the `SchemeMap` class.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `KnownSchemes` | Dictionary mapping game titles to schemes | `Dictionary<string, AImageScheme>` |
| `QueryScheme()` | Runtime scheme selection | Checks `FormatCatalog` and user options |
| `GetScheme()` | Static scheme retrieval | Validates title and returns scheme |
| `BellOptions` | User configuration interface | Contains selected `AImageScheme` |

The scheme selection process:
1. Attempt automatic detection via `FormatCatalog.LookupGame()`
2. If detection fails, prompt user with `BellOptions` dialog
3. Cache selected scheme in application settings
4. Apply scheme to all images in the archive

Sources: [ArcFormats/Cyberworks/ArcDAT.cs:332-370](), [ArcFormats/Cyberworks/ArcDAT.cs:387-396]()

## Archive Naming Conventions

The system supports multiple archive naming patterns used across different TinkerBell/Cyberworks releases:

| Pattern Type | Regex | Example | TOC Mapping |
|--------------|-------|---------|-------------|
| Standard | `0?(\d)([a-z])?` | `Arc05.dat`, `Arc4a.dat` | Map digit to index file |
| DAT files | `d[a-z]+?[ah]?.dat` | `data.dat`, `dataa.dat` | Append 'h' for header |
| Patches | `patch0[2468].dat` | `patch02.dat` | Decrement digit for index |
| Special games | `(inyoukyou_kuon\|mugen.*).app` | `inyoukyou_kuon.app` | Change extension to `.dat` |
| Legacy | `Arc0\d.*` | `Arc02.exe` | Map specific digits to indices |

Each parser implements the `ArchiveNameParser.ParseMatch()` method to transform archive names into their corresponding table of contents files.

Sources: [ArcFormats/Cyberworks/ArcDAT.cs:50-176]()

---

# Page: Additional Notable Formats

# Additional Notable Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/Amaterasu/ArcAMI.cs](ArcFormats/Amaterasu/ArcAMI.cs)
- [ArcFormats/Ankh/ArcGRP.cs](ArcFormats/Ankh/ArcGRP.cs)
- [ArcFormats/Cyberworks/ArcP8.cs](ArcFormats/Cyberworks/ArcP8.cs)
- [ArcFormats/Dac/ArcDPK.cs](ArcFormats/Dac/ArcDPK.cs)
- [ArcFormats/DraftArc.cs](ArcFormats/DraftArc.cs)
- [ArcFormats/DraftAudio.cs](ArcFormats/DraftAudio.cs)
- [ArcFormats/DraftImage.cs](ArcFormats/DraftImage.cs)
- [ArcFormats/Emote/ArcPSB.cs](ArcFormats/Emote/ArcPSB.cs)
- [ArcFormats/Entis/ArcERI.cs](ArcFormats/Entis/ArcERI.cs)
- [ArcFormats/Entis/ArcNOA.cs](ArcFormats/Entis/ArcNOA.cs)
- [ArcFormats/Entis/EriReader.cs](ArcFormats/Entis/EriReader.cs)
- [ArcFormats/Entis/ErisaMatrix.cs](ArcFormats/Entis/ErisaMatrix.cs)
- [ArcFormats/Entis/ErisaNemesis.cs](ArcFormats/Entis/ErisaNemesis.cs)
- [ArcFormats/Entis/ImageERI.cs](ArcFormats/Entis/ImageERI.cs)
- [ArcFormats/Entis/MioDecoder.cs](ArcFormats/Entis/MioDecoder.cs)
- [ArcFormats/Eushully/ArcGPC.cs](ArcFormats/Eushully/ArcGPC.cs)
- [ArcFormats/Eushully/ImageGP.cs](ArcFormats/Eushully/ImageGP.cs)
- [ArcFormats/ExeFile.cs](ArcFormats/ExeFile.cs)
- [ArcFormats/FC01/ArcBDT.cs](ArcFormats/FC01/ArcBDT.cs)
- [ArcFormats/FC01/BdtTables.cs](ArcFormats/FC01/BdtTables.cs)
- [ArcFormats/ImageMB.cs](ArcFormats/ImageMB.cs)
- [ArcFormats/Kaas/ArcKAAS.cs](ArcFormats/Kaas/ArcKAAS.cs)
- [ArcFormats/Kaas/ArcPB.cs](ArcFormats/Kaas/ArcPB.cs)
- [ArcFormats/Lilim/ArcABM.cs](ArcFormats/Lilim/ArcABM.cs)
- [ArcFormats/Lilim/ImageABM.cs](ArcFormats/Lilim/ImageABM.cs)
- [ArcFormats/LiveMaker/ArcVF.cs](ArcFormats/LiveMaker/ArcVF.cs)
- [ArcFormats/MAI/ImageMAI.cs](ArcFormats/MAI/ImageMAI.cs)
- [ArcFormats/Macromedia/ArcDXR.cs](ArcFormats/Macromedia/ArcDXR.cs)
- [ArcFormats/Macromedia/AudioEDIM.cs](ArcFormats/Macromedia/AudioEDIM.cs)
- [ArcFormats/Macromedia/DirectorFile.cs](ArcFormats/Macromedia/DirectorFile.cs)
- [ArcFormats/Macromedia/ImageBITD.cs](ArcFormats/Macromedia/ImageBITD.cs)
- [ArcFormats/Marble/ArcDNS.cs](ArcFormats/Marble/ArcDNS.cs)
- [ArcFormats/Marble/ArcMBL.cs](ArcFormats/Marble/ArcMBL.cs)
- [ArcFormats/Marble/ImageYP.cs](ArcFormats/Marble/ImageYP.cs)
- [ArcFormats/Musica/ArcPAZ.cs](ArcFormats/Musica/ArcPAZ.cs)
- [ArcFormats/NSystem/ArcFJSYS.cs](ArcFormats/NSystem/ArcFJSYS.cs)
- [ArcFormats/NSystem/ImageMGD.cs](ArcFormats/NSystem/ImageMGD.cs)
- [ArcFormats/NSystem/WidgetMSD.xaml](ArcFormats/NSystem/WidgetMSD.xaml)
- [ArcFormats/NSystem/WidgetMSD.xaml.cs](ArcFormats/NSystem/WidgetMSD.xaml.cs)
- [ArcFormats/NitroPlus/ArcNPA.cs](ArcFormats/NitroPlus/ArcNPA.cs)
- [ArcFormats/NitroPlus/ArcNPK.cs](ArcFormats/NitroPlus/ArcNPK.cs)
- [ArcFormats/NitroPlus/WidgetNPK.xaml](ArcFormats/NitroPlus/WidgetNPK.xaml)
- [ArcFormats/NitroPlus/WidgetNPK.xaml.cs](ArcFormats/NitroPlus/WidgetNPK.xaml.cs)
- [ArcFormats/NonColor/ArcACV.cs](ArcFormats/NonColor/ArcACV.cs)
- [ArcFormats/NonColor/ArcDAT.cs](ArcFormats/NonColor/ArcDAT.cs)
- [ArcFormats/NonColor/ArcMinato.cs](ArcFormats/NonColor/ArcMinato.cs)
- [ArcFormats/Propeller/ArcMGR.cs](ArcFormats/Propeller/ArcMGR.cs)
- [ArcFormats/Propeller/ArcMPK.cs](ArcFormats/Propeller/ArcMPK.cs)
- [ArcFormats/Propeller/ImageMGR.cs](ArcFormats/Propeller/ImageMGR.cs)
- [ArcFormats/Selene/ArcKCAP.cs](ArcFormats/Selene/ArcKCAP.cs)
- [ArcFormats/Tactics/ArcTactics.cs](ArcFormats/Tactics/ArcTactics.cs)
- [ArcFormats/TanukiSoft/ArcTAC.cs](ArcFormats/TanukiSoft/ArcTAC.cs)
- [ArcFormats/TanukiSoft/ImageAF.cs](ArcFormats/TanukiSoft/ImageAF.cs)
- [ArcFormats/Valkyria/ArcODN.cs](ArcFormats/Valkyria/ArcODN.cs)
- [ArcFormats/Will/ArcPNA.cs](ArcFormats/Will/ArcPNA.cs)
- [ArcFormats/YuRis/ArcYPF.cs](ArcFormats/YuRis/ArcYPF.cs)
- [ArcFormats/Yuka/ArcYKC.cs](ArcFormats/Yuka/ArcYKC.cs)
- [ArcFormats/Zyx/ArcBDF.cs](ArcFormats/Zyx/ArcBDF.cs)
- [LICENSE](LICENSE)

</details>



This page documents other significant format implementations in GARbro beyond the major systems covered in previous sections. While not as complex as the primary archive systems, these formats represent important game engines and demonstrate various encryption, compression, and container technologies used in visual novels and games.

For information about the most sophisticated archive systems, see [KiriKiri XP3 Archives](#5.1), [Unity Asset System](#5.2), [ShiinaRio and TopCat Archives](#5.3), and [Cyberworks and TinkerBell Systems](#5.4).

## YuRis Engine Archives

The YuRis engine uses YPF (YuRis Package Format) archives implemented in `YpfOpener` with sophisticated encryption schemes and version-dependent features.

### YPF Archive Structure

```mermaid
graph TB
    subgraph "YPF Archive Format"
        Header["YPF Header<br/>Version, Count, DirSize"]
        Directory["Encrypted Directory<br/>Scheme-based Encryption"]
        DataArea["File Data<br/>Optional Compression"]
    end
    
    subgraph "Entry Processing"
        Parser["Parser Class<br/>ScanDir Method"]
        SwapTable["SwapTable Decryption<br/>Version-specific Tables"]
        NameDecrypt["Filename Decryption<br/>XOR with Key"]
    end
    
    subgraph "Script Handling"
        YbnScript["YBN Script Files<br/>YSTB Bytecode"]
        ScriptDecrypt["DecryptYstb Method<br/>XOR with ScriptKey"]
    end
    
    Header --> Parser
    Parser --> SwapTable
    Parser --> NameDecrypt
    YbnScript --> ScriptDecrypt
    
    subgraph "Archive Types"
        Standard["Standard YPF"]
        Embedded["YSER Embedded<br/>FindYser Method"]
    end
```

The `YpfOpener` class handles multiple archive variants through the `YpfScheme` configuration system. Key components include:

- **Parser Class**: [ArcFormats/YuRis/ArcYPF.cs:428-528]() implements directory scanning with `DecryptLength` for swap table decryption
- **Encryption Schemes**: [ArcFormats/YuRis/ArcYPF.cs:52-78]() defines `YpfScheme` with swap tables, keys, and script encryption
- **Version Support**: Multiple format versions (0x0F7, 0x122, 0x1F4) with different file type mappings

### Script Decryption System

```mermaid
graph LR
    subgraph "Script Processing Pipeline"
        YbnEntry["YBN Script Entry<br/>entry.Name.HasExtension('.ybn')"]
        YstbCheck["YSTB Header Check<br/>Binary.AsciiEqual(data, 0, 'YSTB')"]
        Decrypt["DecryptYstb Method<br/>XOR with ypf.ScriptKey"]
        Output["Decrypted Bytecode<br/>BinMemoryStream"]
    end
    
    YbnEntry --> YstbCheck
    YstbCheck --> Decrypt
    Decrypt --> Output
```

Sources: [ArcFormats/YuRis/ArcYPF.cs:151-170](), [ArcFormats/YuRis/ArcYPF.cs:377-426]()

## E-mote Engine Containers

E-mote engine uses PSB (PlayStation Binary) containers for texture and animation data, implemented in `PsbOpener` with encryption support.

### PSB Container Architecture

```mermaid
graph TB
    subgraph "PSB Container Structure"
        PSBHeader["PSB Header<br/>Version, Flags, Offsets"]
        NameMap["Name Dictionary<br/>ReadNames Method"]
        ObjectData["Serialized Objects<br/>GetObject Method"]
        ChunkData["Resource Chunks<br/>EmChunk References"]
    end
    
    subgraph "Content Types"
        Textures["Texture Resources<br/>GetTextures Method"]
        Layers["Layer Data<br/>GetLayers Method"]
        RawChunks["Raw Chunks<br/>GetChunks Method"]
    end
    
    subgraph "Texture Processing"
        TexEntry["TexEntry<br/>Width, Height, TexType"]
        TexDecoder["PsbTextureDecoder<br/>Format-specific Decoding"]
        PixelFormats["RGBA8, L8, A8L8<br/>RGBA4444, DXT5"]
    end
    
    PSBHeader --> NameMap
    PSBHeader --> ObjectData
    ObjectData --> ChunkData
    ObjectData --> Textures
    ObjectData --> Layers
    ObjectData --> RawChunks
    Textures --> TexEntry
    TexEntry --> TexDecoder
    TexDecoder --> PixelFormats
```

The `PsbReader` class provides deserialization through:

- **Object System**: [ArcFormats/Emote/ArcPSB.cs:537-578]() implements typed object retrieval with `GetObject`
- **Array Handling**: [ArcFormats/Emote/ArcPSB.cs:507-535]() manages dynamic arrays with `GetArray` and element access
- **Encryption**: [ArcFormats/Emote/ArcPSB.cs:688-706]() provides XorShift-based decryption

Sources: [ArcFormats/Emote/ArcPSB.cs:54-152](), [ArcFormats/Emote/ArcPSB.cs:157-727]()

## Entis Engine System

Entis engine implements NOA archives with ERISA compression and ERI image format, representing one of the most sophisticated lossless compression systems.

### NOA Archive Processing

```mermaid
graph TB
    subgraph "NOA Archive Structure"
        NOAHeader["NOA Header<br/>'Entis' Signature"]
        IndexReader["IndexReader<br/>ParseDirEntry Method"]
        EntryTable["NoaEntry Table<br/>Encryption, Attr, Offset"]
    end
    
    subgraph "Encryption Types"
        Raw["Raw (0x00000000)"]
        ERISA["ERISACode (0x80000010)"]
        BSHF["BSHFCrypt (0x40000000)"]
        SimpleCrypt["SimpleCrypt32 (0x20000000)"]
    end
    
    subgraph "Decompression Pipeline"
        NemesisStream["ErisaNemesisStream<br/>ERISA Decompression"]
        BSHFDecoder["DecodeBSHF<br/>Password-based Decryption"]
        XMLConfig["Embedded XML Config<br/>XmlFindArchiveKey"]
    end
    
    NOAHeader --> IndexReader
    IndexReader --> EntryTable
    EntryTable --> Raw
    EntryTable --> ERISA
    EntryTable --> BSHF
    EntryTable --> SimpleCrypt
    ERISA --> NemesisStream
    BSHF --> BSHFDecoder
    BSHFDecoder --> XMLConfig
```

Key implementation details:

- **Directory Parsing**: [ArcFormats/Entis/ArcNOA.cs:283-354]() recursively processes directory entries with attribute-based handling
- **Password Extraction**: [ArcFormats/Entis/ArcNOA.cs:172-218]() automatically extracts passwords from executable resources
- **ERISA Integration**: [ArcFormats/Entis/ArcNOA.cs:123-127]() integrates with the complex ERISA compression system

Sources: [ArcFormats/Entis/ArcNOA.cs:69-362](), [ArcFormats/Entis/ImageERI.cs:146-447]()

## NonColor Engine Archives

NonColor engine uses hash-based DAT archives with CRC64 filename hashing and sophisticated encryption schemes.

### Hash-Based Archive System

```mermaid
graph LR
    subgraph "NonColor DAT Structure"
        DATHeader["DAT Header<br/>Count ^ SignatureKey"]
        IndexReader["NcIndexReader<br/>Hash-based Lookup"]
        FileMap["Filename Map<br/>CRC64 Hash -> Name"]
    end
    
    subgraph "Encryption Pipeline"
        HashCalc["Hash Calculation<br/>Crc64.Compute"]
        NameDecrypt["Name-based Decryption<br/>DecryptWithName"]
        DataDecrypt["Data Decryption<br/>DecryptData with uint key"]
    end
    
    subgraph "Scheme Management"
        SchemeQuery["Scheme Query<br/>QueryScheme Method"]
        GameLookup["Game Detection<br/>FormatCatalog.LookupGame"]
        FileMapRead["ReadFilenameMap<br/>Persistent Cache"]
    end
    
    DATHeader --> IndexReader
    IndexReader --> FileMap
    FileMap --> HashCalc
    HashCalc --> NameDecrypt
    HashCalc --> DataDecrypt
    SchemeQuery --> GameLookup
    SchemeQuery --> FileMapRead
```

The system employs several decryption strategies:

- **Hash-based Lookup**: [ArcFormats/NonColor/ArcDAT.cs:308-364]() matches CRC64 hashes against known filenames
- **Multi-stage Decryption**: [ArcFormats/NonColor/ArcDAT.cs:142-155]() applies different decryption based on entry flags
- **Persistent Caching**: [ArcFormats/NonColor/ArcDAT.cs:176-242]() maintains filename databases for hash resolution

Sources: [ArcFormats/NonColor/ArcDAT.cs:102-275](), [ArcFormats/NonColor/ArcDAT.cs:277-415]()

## Musica Engine Archives

Musica engine implements PAZ archives with Blowfish encryption, RC4 stream ciphers, and multi-volume support.

### PAZ Encryption Architecture

```mermaid
graph TB
    subgraph "PAZ Archive Types"
        StandardPAZ["PazArchive<br/>Blowfish + RC4"]
        VideoPAZ["MovPazArchive<br/>MOV-specific Encryption"]
    end
    
    subgraph "Encryption Layers"
        XorLayer["XorLayer<br/>XorKey from Header"]
        BlowfishLayer["Blowfish Decryption<br/>Index + Data Keys"]
        RC4Layer["RC4 Stream Cipher<br/>Entry-specific Keys"]
        MovLayer["MOV Substitution<br/>256-byte Table"]
    end
    
    subgraph "Multi-Volume Support"
        MainPAZ["Main PAZ File"]
        VolumeParts["Volume Parts (.001, .002)"]
        MultiFileArchive["MultiFileArchive<br/>Unified Access"]
    end
    
    StandardPAZ --> XorLayer
    StandardPAZ --> BlowfishLayer
    StandardPAZ --> RC4Layer
    VideoPAZ --> MovLayer
    MainPAZ --> VolumeParts
    VolumeParts --> MultiFileArchive
```

Advanced features include:

- **Layered Encryption**: [ArcFormats/Musica/ArcPAZ.cs:76-93]() combines multiple encryption methods per entry
- **CRC-based Skipping**: [ArcFormats/Musica/ArcPAZ.cs:84-91]() uses CRC32 to determine RC4 skip rounds
- **Type-specific Passwords**: [ArcFormats/Musica/ArcPAZ.cs:368-385]() applies different passwords based on file extensions

Sources: [ArcFormats/Musica/ArcPAZ.cs:129-399](), [ArcFormats/Musica/ArcPAZ.cs:42-127]()

## Additional Engine Implementations

### Ankh Engine (GRP Archives)

Ice Soft's GRP format provides generic container functionality with automatic format detection:

```mermaid
graph LR
    subgraph "GRP Detection Pipeline"
        OffsetTable["Offset Table<br/>first_offset validation"]
        TypeDetect["DetectFileTypes<br/>Signature Analysis"]
        FormatMap["Format Mapping<br/>TPW, HDJ, zfd, OggS"]
    end
    
    subgraph "Compression Handlers"
        TPWUnpack["TPW Decompression<br/>UnpackTpw Method"]
        HDJUnpack["HDJ Decompression<br/>GrpUnpacker"]
        ZFDUnpack["ZFD ZLib Stream"]
    end
    
    OffsetTable --> TypeDetect
    TypeDetect --> FormatMap
    FormatMap --> TPWUnpack
    FormatMap --> HDJUnpack
    FormatMap --> ZFDUnpack
```

### LiveMaker Engine (VFF Archives) 

LiveMaker's VFF format features scrambled data streams and hierarchical organization:

- **Stream Scrambling**: [ArcFormats/LiveMaker/ArcVF.cs:208-242]() implements chunk-based data reordering
- **Random Sequence**: [ArcFormats/LiveMaker/ArcVF.cs:229-242]() generates deterministic scrambling patterns
- **Multi-part Support**: [ArcFormats/LiveMaker/ArcVF.cs:95-124]() handles numbered archive parts

### NitroPlus Engine (NPK Archives)

Mware engine's NPK format uses AES encryption with segmented compression:

- **AES CBC Mode**: [ArcFormats/NitroPlus/ArcNPK.cs:114-137]() encrypts both index and data
- **Segmented Storage**: [ArcFormats/NitroPlus/ArcNPK.cs:154-185]() splits large files across multiple segments
- **SHA256 Verification**: [ArcFormats/NitroPlus/ArcNPK.cs:379-420]() ensures data integrity

Sources: [ArcFormats/Ankh/ArcGRP.cs:35-333](), [ArcFormats/LiveMaker/ArcVF.cs:36-328](), [ArcFormats/NitroPlus/ArcNPK.cs:82-533]()

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/Abel/ArcARC.cs](ArcFormats/Abel/ArcARC.cs)
- [ArcFormats/Abel/ImageGPS.cs](ArcFormats/Abel/ImageGPS.cs)
- [ArcFormats/BeF/AudioVZY.cs](ArcFormats/BeF/AudioVZY.cs)
- [ArcFormats/BeF/ImageALO.cs](ArcFormats/BeF/ImageALO.cs)
- [ArcFormats/Crowd/ImageZBM.cs](ArcFormats/Crowd/ImageZBM.cs)
- [GameRes/Checksum.cs](GameRes/Checksum.cs)
- [GameRes/Utility.cs](GameRes/Utility.cs)
- [GameRes/ZLibStream.cs](GameRes/ZLibStream.cs)

</details>



This document covers the foundational utility systems and infrastructure components that support the entire GARbro codebase. These include low-level binary manipulation tools, compression algorithms, checksum implementations, and common format detection utilities that are used across all format handlers.

For information about the core resource abstractions and Virtual File System, see [Core Architecture](#2). For details about specific format implementations that use these utilities, see [Format Handling Libraries](#4) and [Major Format Systems](#5).

## System Overview

The utilities and infrastructure form the foundation layer that all format handlers depend on. This includes binary data manipulation, compression/decompression, checksum calculation, and common format detection patterns.

```mermaid
graph TB
    subgraph "Core Utilities Layer"
        BinaryOps["Binary Operations<br/>GameRes.Utility.Binary<br/>GameRes.Utility.BigEndian<br/>GameRes.Utility.LittleEndian"]
        Compression["Compression Systems<br/>ZLibStream<br/>LzssStream<br/>CompressionMode"]
        Checksums["Checksum Algorithms<br/>Crc32<br/>Adler32<br/>CheckedStream"]
        StringUtils["String Utilities<br/>AsciiString<br/>GetCString<br/>AsciiEqual"]
    end
    
    subgraph "Format Handler Layer"
        ArchiveFormats["Archive Format Handlers<br/>ArcFormats/*.cs"]
        ImageFormats["Image Format Handlers<br/>Image*.cs"]
        AudioFormats["Audio Format Handlers<br/>Audio*.cs"]
    end
    
    subgraph "Application Layer"
        GUI["GARbro GUI<br/>File Operations"]
        CLI["Command Line Tools<br/>GarExtract, GarConvert"]
    end
    
    BinaryOps --> ArchiveFormats
    BinaryOps --> ImageFormats
    BinaryOps --> AudioFormats
    
    Compression --> ArchiveFormats
    Compression --> ImageFormats
    
    Checksums --> ArchiveFormats
    Checksums --> Compression
    
    StringUtils --> ArchiveFormats
    StringUtils --> ImageFormats
    StringUtils --> AudioFormats
    
    ArchiveFormats --> GUI
    ImageFormats --> GUI
    AudioFormats --> GUI
    
    ArchiveFormats --> CLI
    ImageFormats --> CLI
    AudioFormats --> CLI
```

Sources: [GameRes/Utility.cs:1-374](), [GameRes/Checksum.cs:1-301](), [GameRes/ZLibStream.cs:1-251]()

## Binary Operations and Utilities

The `GameRes.Utility` namespace provides essential binary data manipulation capabilities used throughout the codebase. These utilities handle endian conversion, string operations, and low-level data processing.

### Binary Data Manipulation

The `Binary` class provides fundamental operations for working with binary data:

```mermaid
classDiagram
    class Binary {
        +BigEndian(uint) uint
        +BigEndian(int) int
        +BigEndian(ushort) ushort
        +BigEndian(short) short
        +BigEndian(ulong) ulong
        +BigEndian(long) long
        +AsciiEqual(byte[], string) bool
        +AsciiEqual(byte[], int, string) bool
        +CopyOverlapped(byte[], int, int, int) void
        +GetCString(byte[], int, int, Encoding) string
        +GetCString(byte[], int, int) string
        +GetCString(byte[], int) string
        +RotR(uint, int) uint
        +RotL(uint, int) uint
        +RotByteR(byte, int) byte
        +RotByteL(byte, int) byte
    }
    
    class BigEndian {
        +ToUInt16(TArray, int) ushort
        +ToInt16(TArray, int) short
        +ToUInt32(TArray, int) uint
        +ToInt32(TArray, int) int
        +Pack(ushort, byte[], int) void
        +Pack(uint, byte[], int) void
        +Pack(ulong, byte[], int) void
    }
    
    class LittleEndian {
        +ToUInt16(TArray, int) ushort
        +ToInt16(TArray, int) short
        +ToUInt32(TArray, int) uint
        +ToInt32(TArray, int) int
        +ToUInt64(TArray, int) ulong
        +ToInt64(TArray, int) long
        +Pack(ushort, byte[], int) void
        +Pack(uint, byte[], int) void
        +Pack(ulong, byte[], int) void
    }
    
    class AsciiString {
        +Value byte[]
        +Length int
        +ToString() string
        +Equals(object) bool
        +GetHashCode() int
    }
```

Key operations include:

- **Endian Conversion**: The `BigEndian()` methods convert values between little-endian and big-endian representations [GameRes/Utility.cs:33-57]()
- **String Comparison**: `AsciiEqual()` compares byte arrays with ASCII strings without creating temporary string objects [GameRes/Utility.cs:59-72]()
- **Overlapped Copying**: `CopyOverlapped()` handles potentially overlapping memory copies, essential for compression algorithms [GameRes/Utility.cs:80-96]()
- **C-String Extraction**: `GetCString()` extracts null-terminated strings from byte arrays with specified encodings [GameRes/Utility.cs:103-119]()
- **Bit Rotation**: `RotR()` and `RotL()` methods perform bit rotation operations used in cryptographic algorithms [GameRes/Utility.cs:121-155]()

### Endian Conversion Classes

The `BigEndian` and `LittleEndian` classes provide specialized methods for reading and writing multi-byte values:

- **BigEndian**: Converts data from big-endian byte order [GameRes/Utility.cs:158-214]()
- **LittleEndian**: Converts data from little-endian byte order [GameRes/Utility.cs:216-282]()

Both classes support generic array types implementing `IList<byte>`, allowing operation on various container types.

Sources: [GameRes/Utility.cs:31-282]()

### Checksum Algorithms

The checksum system provides data integrity verification through multiple algorithms:

```mermaid
graph TB
    ICheckSum["ICheckSum Interface<br/>+Value uint<br/>+Update(byte[], int, int)"]
    
    Crc32["Crc32 Class<br/>Static CRC table<br/>UpdateCrc()<br/>Compute()"]
    
    Adler32["Adler32 Class<br/>BASE = 65521<br/>NMAX = 5552<br/>Unsafe operations"]
    
    CheckedStream["CheckedStream Class<br/>Wraps Stream<br/>Calculates checksum<br/>during I/O operations"]
    
    ICheckSum <|-- Crc32
    ICheckSum <|-- Adler32
    CheckedStream --> ICheckSum
```

#### CRC32 Implementation

The `Crc32` class implements the standard CRC32 algorithm:
- Uses a pre-computed 256-entry lookup table [GameRes/Checksum.cs:39-60]()
- Provides both static and instance methods [GameRes/Checksum.cs:66-86]()
- Initialized with `0xffffffff` and returns the 1's complement [GameRes/Checksum.cs:80-81]()

#### Adler32 Implementation

The `Adler32` class implements the Adler-32 checksum used by zlib:
- Uses unsafe code for performance optimization [GameRes/Checksum.cs:119-244]()
- Implements modulo arithmetic with prime base 65521 [GameRes/Checksum.cs:112]()
- Processes data in optimized chunks for better performance [GameRes/Checksum.cs:163-188]()

#### CheckedStream Wrapper

The `CheckedStream` class wraps any stream to automatically calculate checksums during I/O operations [GameRes/Checksum.cs:247-300]().

Sources: [GameRes/Checksum.cs:1-301]()

### Compression Infrastructure

The compression system provides unified interfaces for various compression algorithms:

```mermaid
graph TB
    subgraph "Compression Enums"
        CompressionMode["CompressionMode<br/>Compress<br/>Decompress"]
        CompressionLevel["CompressionLevel<br/>NoCompression = 0<br/>BestSpeed = 1<br/>BestCompression = 9<br/>Default = 6"]
    end
    
    subgraph "ZLib Implementation"
        ZLibStream["ZLibStream<br/>RFC 1950 compatible<br/>Wraps DeflateStream<br/>Handles zlib headers"]
        ZLibCompressor["ZLibCompressor<br/>Static helper methods<br/>Compress(Stream)<br/>DeCompress(Stream)"]
    end
    
    subgraph "Checksum Integration"
        CheckedStream2["CheckedStream<br/>Adler32 calculation<br/>for compression"]
    end
    
    CompressionMode --> ZLibStream
    CompressionLevel --> ZLibStream
    ZLibStream --> CheckedStream2
    ZLibCompressor --> ZLibStream
```

#### ZLibStream Implementation

The `ZLibStream` class provides RFC 1950 compatible zlib compression:

- **Header Validation**: Validates zlib magic bytes (0x78 or 0x58) and checksum [GameRes/ZLibStream.cs:100-103]()
- **Compression**: Writes zlib headers and Adler32 checksum [GameRes/ZLibStream.cs:108-133]()
- **Decompression**: Strips zlib headers and validates format [GameRes/ZLibStream.cs:98-106]()
- **Checksum Integration**: Uses `CheckedStream` with `Adler32` for integrity verification [GameRes/ZLibStream.cs:131-142]()

#### ZLibCompressor Utility

The `ZLibCompressor` class provides high-level compression methods:
- `Compress()`: Compresses a stream to a new `MemoryStream` [GameRes/ZLibStream.cs:229-238]()
- `DeCompress()`: Decompresses a stream to a new `MemoryStream` [GameRes/ZLibStream.cs:240-249]()

Sources: [GameRes/ZLibStream.cs:1-251]()

## Image Format Support

While GARbro primarily focuses on game-specific formats, it provides infrastructure for handling standard image formats and custom format decoders.

### Standard Format Integration

The system integrates with standard image formats through format-specific handlers that use the utility infrastructure:

```mermaid
graph TB
    subgraph "Standard Formats"
        BmpSupport["BMP Format Handler<br/>Bmp.ReadMetaData()<br/>Bmp.Read()"]
        PngSupport["PNG Format Handler<br/>Built-in .NET support"]
        TgaSupport["TGA Format Handler<br/>Custom implementation"]
        JpegSupport["JPEG Format Handler<br/>Built-in .NET support"]
    end
    
    subgraph "Custom Format Pipeline"
        ObfuscatedBmp["Obfuscated BMP<br/>ALO Format<br/>Strip headers"]
        CompressedBmp["Compressed BMP<br/>GPS Format<br/>ZBM Format"]
        CustomFormats["Game-Specific<br/>Format Decoders"]
    end
    
    subgraph "Utility Integration"
        BinaryUtils["Binary Utilities<br/>Header manipulation<br/>Data transformation"]
        CompressionUtils["Compression<br/>LzssStream<br/>ZLibStream"]
        StreamUtils["Stream Utilities<br/>StreamRegion<br/>PrefixStream"]
    end
    
    BinaryUtils --> ObfuscatedBmp
    BinaryUtils --> CompressedBmp
    CompressionUtils --> CompressedBmp
    StreamUtils --> ObfuscatedBmp
    StreamUtils --> CompressedBmp
    
    ObfuscatedBmp --> BmpSupport
    CompressedBmp --> BmpSupport
    CustomFormats --> BmpSupport
```

### Obfuscated Format Handling

Many game formats are simply obfuscated versions of standard formats. The ALO format demonstrates this pattern:

1. **Header Reconstruction**: Replace null bytes with BMP signature [ArcFormats/BeF/ImageALO.cs:58-61]()
2. **Stream Composition**: Use `PrefixStream` to prepend correct headers [ArcFormats/BeF/ImageALO.cs:59-60]()
3. **Standard Decoder**: Pass reconstructed stream to standard BMP decoder [ArcFormats/BeF/ImageALO.cs:52-53]()

### Compressed Format Pipeline

Compressed image formats like GPS and ZBM follow a decompression-then-decode pattern:

1. **Format Detection**: Check signatures and validate headers [ArcFormats/Abel/ImageGPS.cs:58-78]()
2. **Decompression**: Apply appropriate decompression algorithm [ArcFormats/Abel/ImageGPS.cs:108-123]()
3. **Standard Decoding**: Use standard image decoders on decompressed data [ArcFormats/Abel/ImageGPS.cs:98-100]()

Sources: [ArcFormats/BeF/ImageALO.cs:1-76](), [ArcFormats/Abel/ImageGPS.cs:1-154](), [ArcFormats/Crowd/ImageZBM.cs:1-86]()

## Common Archive Utilities

Archive format handlers share common patterns and utilities for file detection, data extraction, and format validation.

### Format Detection Patterns

Archive formats typically follow standardized detection patterns:

```mermaid
graph TB
    subgraph "Detection Pipeline"
        SignatureCheck["Signature Verification<br/>ArcView.AsciiEqual()<br/>Header validation"]
        CountValidation["Entry Count Validation<br/>IsSaneCount()<br/>Bounds checking"]
        OffsetValidation["Offset Validation<br/>CheckPlacement()<br/>MaxOffset bounds"]
        IndexValidation["Index Structure<br/>Size calculations<br/>Integrity checks"]
    end
    
    subgraph "Common Utilities"
        AsciiEqual["AsciiString Operations<br/>Binary.AsciiEqual()<br/>No string allocation"]
        GetCString["C-String Extraction<br/>Binary.GetCString()<br/>Encoding handling"]
        CopyOverlapped["Overlapped Copy<br/>Binary.CopyOverlapped()<br/>Decompression support"]
    end
    
    subgraph "Stream Operations"
        StreamRegion["StreamRegion<br/>Bounded access<br/>Offset management"]
        BinMemoryStream["BinMemoryStream<br/>In-memory data<br/>Named streams"]
        PrefixStream["PrefixStream<br/>Header reconstruction<br/>Stream composition"]
    end
    
    SignatureCheck --> AsciiEqual
    IndexValidation --> GetCString
    IndexValidation --> CopyOverlapped
    
    CountValidation --> StreamRegion
    OffsetValidation --> BinMemoryStream
    SignatureCheck --> PrefixStream
```

### Archive Entry Processing

The ARC format handler demonstrates common archive processing patterns:

1. **Header Validation**: Check signature and validate basic structure [ArcFormats/Abel/ArcARC.cs:53-62]()
2. **Index Decompression**: Extract compressed directory information [ArcFormats/Abel/ArcARC.cs:64-66]()
3. **Entry Creation**: Parse individual entries with name extraction [ArcFormats/Abel/ArcARC.cs:68-82]()
4. **Format-Specific Processing**: Handle special file types and compression [ArcFormats/Abel/ArcARC.cs:87-124]()

### String and Encoding Utilities

The `AsciiString` class provides efficient string operations for format handlers:

- **Zero-Allocation Comparison**: Compare byte arrays with strings without creating temporary objects [GameRes/Utility.cs:349-366]()
- **Hash Code Optimization**: Implements efficient hash calculation for dictionary operations [GameRes/Utility.cs:319-327]()
- **Operator Overloading**: Provides natural comparison syntax [GameRes/Utility.cs:329-366]()

### Compression Integration

Archive formats frequently use compression, with utilities providing seamless integration:

- **LZSS Decompression**: Widely used algorithm with frame-based processing [ArcFormats/Abel/ArcARC.cs:119-121]()
- **ZLib Integration**: Standard compression with checksum validation [ArcFormats/BeF/AudioVZY.cs:59-71]()
- **Custom Algorithms**: Format-specific compression schemes [ArcFormats/Abel/ImageGPS.cs:125-152]()

Sources: [ArcFormats/Abel/ArcARC.cs:1-126](), [GameRes/Utility.cs:284-374](), [ArcFormats/BeF/AudioVZY.cs:1-73]()

---

# Page: Binary Operations and Utilities

# Binary Operations and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/Abel/ArcARC.cs](ArcFormats/Abel/ArcARC.cs)
- [ArcFormats/Abel/ImageGPS.cs](ArcFormats/Abel/ImageGPS.cs)
- [ArcFormats/BeF/AudioVZY.cs](ArcFormats/BeF/AudioVZY.cs)
- [ArcFormats/BeF/ImageALO.cs](ArcFormats/BeF/ImageALO.cs)
- [ArcFormats/Crowd/ImageZBM.cs](ArcFormats/Crowd/ImageZBM.cs)
- [GameRes/Checksum.cs](GameRes/Checksum.cs)
- [GameRes/Utility.cs](GameRes/Utility.cs)
- [GameRes/ZLibStream.cs](GameRes/ZLibStream.cs)

</details>



This page documents the low-level binary manipulation, endian conversion, compression algorithms, and data processing utilities that form the foundation of GARbro's format handling capabilities. These utilities provide essential building blocks for reading and writing binary data in the various game archive and resource formats.

For higher-level archive operations, see [Common Archive Utilities](#6.3). For image-specific binary handling, see [Image Format Support](#6.2).

## Core Binary Operations

The `Binary` class in [GameRes/Utility.cs:31-156]() provides fundamental binary manipulation functions used throughout the codebase for data transformation and processing.

### Endian Conversion Functions

The Binary class includes methods for converting between little-endian and big-endian byte order:

| Function | Purpose | Input/Output |
|----------|---------|--------------|
| `BigEndian(uint)` | Convert uint to big-endian | Returns reordered bytes |
| `BigEndian(ushort)` | Convert ushort to big-endian | Returns byte-swapped value |
| `BigEndian(ulong)` | Convert ulong to big-endian | Handles 64-bit values |

**Binary Operations Architecture**
```mermaid
graph TB
    subgraph "Binary Class"
        BigEndianConv["BigEndian()"]
        RotationOps["RotR(), RotL()"]
        StringOps["GetCString()"]
        CopyOps["CopyOverlapped()"]
        CompareOps["AsciiEqual()"]
    end
    
    subgraph "Format Handlers"
        ArcReaders["Archive Readers"]
        ImageDecoders["Image Decoders"]
        AudioHandlers["Audio Handlers"]
    end
    
    subgraph "Data Sources"
        BinaryData["Raw Binary Data"]
        ArchiveFiles["Archive Files"]
        ResourceStreams["Resource Streams"]
    end
    
    BinaryData --> BigEndianConv
    BinaryData --> StringOps
    BinaryData --> CompareOps
    
    BigEndianConv --> ArcReaders
    StringOps --> ArcReaders
    CopyOps --> ImageDecoders
    RotationOps --> AudioHandlers
    
    ArchiveFiles --> BinaryData
    ResourceStreams --> BinaryData
```

Sources: [GameRes/Utility.cs:33-57]()

### Bit Rotation Operations

The Binary class provides bit rotation functions for cryptographic and data manipulation operations:

- `RotR(uint, int)` and `RotL(uint, int)` for 32-bit rotation
- `RotR(ulong, int)` and `RotL(ulong, int)` for 64-bit rotation  
- `RotByteR(byte, int)` and `RotByteL(byte, int)` for byte-level rotation

Sources: [GameRes/Utility.cs:121-155]()

### Memory Copy Utilities

The `CopyOverlapped` method [GameRes/Utility.cs:80-96]() handles potentially overlapping memory regions, commonly used in compression algorithms where the destination may overlap with the source region.

Sources: [GameRes/Utility.cs:80-96](), [ArcFormats/Abel/ImageGPS.cs:148]()

## Endian Conversion Systems

GARbro provides dedicated classes for reading and writing multi-byte values in specific byte orders.

**Endian Conversion Architecture**
```mermaid
graph LR
    subgraph "Input Sources"
        ByteArrays["byte[] Arrays"]
        IListByte["IList<byte>"]
        BinaryStreams["Binary Streams"]
    end
    
    subgraph "BigEndian Class"
        BE_ToUInt16["ToUInt16()"]
        BE_ToUInt32["ToUInt32()"]
        BE_Pack["Pack() Methods"]
    end
    
    subgraph "LittleEndian Class"
        LE_ToUInt16["ToUInt16()"]
        LE_ToUInt32["ToUInt32()"]
        LE_ToUInt64["ToUInt64()"]
        LE_Pack["Pack() Methods"]
    end
    
    subgraph "Format Applications"
        NetworkFormats["Network Protocols"]
        FileHeaders["File Headers"]
        ArchiveIndices["Archive Indices"]
    end
    
    ByteArrays --> BE_ToUInt16
    ByteArrays --> LE_ToUInt16
    IListByte --> BE_ToUInt32
    IListByte --> LE_ToUInt32
    
    BE_Pack --> NetworkFormats
    LE_Pack --> FileHeaders
    LE_ToUInt64 --> ArchiveIndices
```

Sources: [GameRes/Utility.cs:158-214](), [GameRes/Utility.cs:216-282]()

### BigEndian Class Operations

The `BigEndian` class [GameRes/Utility.cs:158-214]() provides methods for reading and writing big-endian formatted data:

- `ToUInt16<TArray>`, `ToUInt32<TArray>` for reading values
- `Pack(ushort/uint/ulong)` methods for writing values to byte arrays

### LittleEndian Class Operations

The `LittleEndian` class [GameRes/Utility.cs:216-282]() mirrors the BigEndian functionality but for little-endian data, additionally providing 64-bit support with `ToUInt64<TArray>` and `ToInt64<TArray>` methods.

Sources: [GameRes/Utility.cs:216-282]()

## String Handling Utilities

### C-String Extraction

The `GetCString` methods [GameRes/Utility.cs:103-119]() extract null-terminated strings from byte arrays, supporting various encodings and length limits. This is essential for reading file names and metadata from binary formats.

### AsciiString Class

The `AsciiString` class [GameRes/Utility.cs:284-367]() provides an optimized representation for ASCII strings in binary contexts:

- Stores strings as byte arrays to avoid encoding overhead
- Implements equality operators with strings and other AsciiString instances
- Provides efficient comparison without string object construction

**String Processing Flow**
```mermaid
graph TD
    subgraph "Input Data"
        RawBytes["Raw Byte Arrays"]
        BinaryStreams["Binary Streams"]
    end
    
    subgraph "String Utilities"
        GetCString["GetCString()"]
        AsciiEqual["AsciiEqual()"]
        AsciiString["AsciiString Class"]
    end
    
    subgraph "Applications"
        FileNames["File Name Extraction"]
        FormatSigs["Format Signatures"]
        Metadata["Metadata Reading"]
    end
    
    RawBytes --> GetCString
    RawBytes --> AsciiEqual
    BinaryStreams --> AsciiString
    
    GetCString --> FileNames
    AsciiEqual --> FormatSigs
    AsciiString --> Metadata
```

Sources: [GameRes/Utility.cs:59-72](), [GameRes/Utility.cs:103-119](), [GameRes/Utility.cs:284-367]()

## Checksum Algorithms

The [GameRes/Checksum.cs]() file implements industry-standard checksum algorithms used for data integrity verification.

### CRC32 Implementation

The `Crc32` class [GameRes/Checksum.cs:36-87]() implements the standard CRC32 algorithm:

- Pre-computed lookup table for performance [GameRes/Checksum.cs:39-60]()
- Static methods for one-shot computation
- Instance methods for streaming calculation

### Adler32 Implementation  

The `Adler32` class [GameRes/Checksum.cs:110-245]() provides the Adler32 checksum used by zlib:

- Optimized unsafe code implementation for performance
- Unrolled loops for processing efficiency
- Compatible with zlib specifications

### CheckedStream Wrapper

The `CheckedStream` class [GameRes/Checksum.cs:247-301]() wraps any stream to automatically compute checksums during read/write operations.

**Checksum System Architecture**
```mermaid
graph TB
    subgraph "Checksum Interfaces"
        ICheckSum["ICheckSum Interface"]
    end
    
    subgraph "Algorithms"
        Crc32["Crc32 Class"]
        Adler32["Adler32 Class"]
    end
    
    subgraph "Stream Integration"
        CheckedStream["CheckedStream"]
        BaseStream["Base Stream"]
    end
    
    subgraph "Usage Contexts"
        ZLibStreams["ZLib Compression"]
        DataValidation["Data Validation"]
        IntegrityChecks["Archive Integrity"]
    end
    
    ICheckSum --> Crc32
    ICheckSum --> Adler32
    
    Crc32 --> CheckedStream
    Adler32 --> CheckedStream
    BaseStream --> CheckedStream
    
    CheckedStream --> ZLibStreams
    Crc32 --> DataValidation
    Adler32 --> IntegrityChecks
```

Sources: [GameRes/Checksum.cs:30-34](), [GameRes/Checksum.cs:36-87](), [GameRes/Checksum.cs:110-245](), [GameRes/Checksum.cs:247-301]()

## Compression Utilities

### ZLib Stream Implementation

The `ZLibStream` class [GameRes/ZLibStream.cs:60-225]() provides RFC 1950 compliant zlib compression/decompression:

- Wraps .NET's `DeflateStream` with proper zlib headers and checksums
- Supports both compression and decompression modes
- Automatically handles Adler32 checksum calculation

### Compression Level Support

The implementation supports various compression levels [GameRes/ZLibStream.cs:42-58]() mapping to .NET's compression system while maintaining zlib compatibility.

### ZLibCompressor Utility

The `ZLibCompressor` class [GameRes/ZLibStream.cs:227-250]() provides convenience methods for complete compression/decompression operations on streams.

Sources: [GameRes/ZLibStream.cs:60-225](), [GameRes/ZLibStream.cs:227-250]()

## Data Processing Patterns

### Overlapped Memory Operations

Many format handlers use the `CopyOverlapped` function for decompression algorithms where output data references previous output. Examples include:

- RLE decompression in GPS format [ArcFormats/Abel/ImageGPS.cs:148]()
- LZSS-style compression schemes

### Binary Format Detection

Format handlers frequently use binary utilities for signature detection and validation:

- ASCII comparison without string allocation [ArcFormats/BeF/AudioVZY.cs:42]()
- Endian-aware header reading [ArcFormats/Abel/ArcARC.cs:53-62]()

**Data Processing Pipeline**
```mermaid
graph LR
    subgraph "Raw Data Input"
        FileData["File Data"]
        StreamData["Stream Data"]
    end
    
    subgraph "Binary Processing"
        EndianConv["Endian Conversion"]
        StringExtract["String Extraction"] 
        Checksums["Checksum Calculation"]
        Compression["Compression/Decompression"]
    end
    
    subgraph "Format Recognition"
        SigCheck["Signature Checking"]
        HeaderParse["Header Parsing"]
        Validation["Data Validation"]
    end
    
    subgraph "Output Processing"
        ResourceData["Resource Data"]
        Metadata["Extracted Metadata"]
    end
    
    FileData --> EndianConv
    StreamData --> StringExtract
    FileData --> Checksums
    StreamData --> Compression
    
    EndianConv --> SigCheck
    StringExtract --> HeaderParse
    Checksums --> Validation
    Compression --> HeaderParse
    
    SigCheck --> ResourceData
    HeaderParse --> Metadata
    Validation --> ResourceData
```

Sources: [ArcFormats/Abel/ArcARC.cs:73](), [ArcFormats/BeF/AudioVZY.cs:42-47](), [ArcFormats/Crowd/ImageZBM.cs:52-53]()

These binary utilities form the foundation that enables GARbro to handle the diverse binary formats found in game archives, providing efficient and reliable low-level operations for the higher-level format handlers.

---

# Page: Image Format Support

# Image Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/ImageMNG.cs](ArcFormats/ImageMNG.cs)
- [ArcFormats/Malie/ImageMGF.cs](ArcFormats/Malie/ImageMGF.cs)
- [ArcFormats/Morning/ArcPAK.cs](ArcFormats/Morning/ArcPAK.cs)
- [ArcFormats/NekoSDK/ArcDAT.cs](ArcFormats/NekoSDK/ArcDAT.cs)
- [ArcFormats/NekoSDK/ImageALP.cs](ArcFormats/NekoSDK/ImageALP.cs)
- [ArcFormats/Palette/ImagePGA.cs](ArcFormats/Palette/ImagePGA.cs)
- [GameRes/ImageBMP.cs](GameRes/ImageBMP.cs)
- [GameRes/ImageJPEG.cs](GameRes/ImageJPEG.cs)
- [GameRes/ImagePNG.cs](GameRes/ImagePNG.cs)
- [GameRes/ImageTGA.cs](GameRes/ImageTGA.cs)
- [GameRes/ImageTIFF.cs](GameRes/ImageTIFF.cs)

</details>



GARbro provides a comprehensive image format support system that handles both standard image formats (BMP, PNG, TGA, JPEG, TIFF) and game-specific image format variants. The system uses an extensible architecture based on the Managed Extensibility Framework (MEF) to allow modular format handlers while providing unified access through the `ImageFormat` abstraction.

For information about archive format handling, see [Archive Format Support](#4.1). For details about the core resource abstractions, see [GameRes Core Library](#2.1).

## Core Image Format Architecture

The image format system is built around the `ImageFormat` abstract base class, which defines the contract for all image format handlers. Each format provides metadata reading, image decoding, and optional encoding capabilities.

### ImageFormat Base Class Structure

```mermaid
classDiagram
    class ImageFormat {
        +string Tag
        +string Description  
        +uint Signature
        +bool CanWrite
        +ImageMetaData ReadMetaData(IBinaryStream)
        +ImageData Read(IBinaryStream, ImageMetaData)
        +Write(Stream, ImageData)
    }
    
    class ImageMetaData {
        +uint Width
        +uint Height
        +int BPP
        +int OffsetX
        +int OffsetY
        +string FileName
    }
    
    class ImageData {
        +BitmapSource Bitmap
        +ImageMetaData Info
        +int OffsetX
        +int OffsetY
    }
    
    ImageFormat --> ImageMetaData : "reads"
    ImageFormat --> ImageData : "creates"
    ImageData --> ImageMetaData : "contains"
```

Sources: [GameRes/ImageBMP.cs:51-157](), [GameRes/ImagePNG.cs:38-192](), [GameRes/ImageTGA.cs:47-169]()

### MEF Plugin Discovery System

All image formats are discovered and loaded through MEF exports, allowing for modular format support:

```mermaid
graph TD
    MEFContainer["MEF Container"] --> FormatCatalog["FormatCatalog"]
    
    subgraph "Core Formats"
        BmpFormat["BmpFormat<br/>[Export(typeof(ImageFormat))]<br/>Priority: 10"]
        PngFormat["PngFormat<br/>[Export(typeof(ImageFormat))]<br/>Priority: 100"]
        TgaFormat["TgaFormat<br/>[Export(typeof(ImageFormat))]"]
        JpegFormat["JpegFormat<br/>[Export(typeof(ImageFormat))]<br/>Priority: 10"]
        TifFormat["TifFormat<br/>[Export(typeof(ImageFormat))]"]
    end
    
    subgraph "Game-Specific Formats"
        MngFormat["MngFormat<br/>[Export(typeof(ImageFormat))]"]
        PgaFormat["PgaFormat : PngFormat<br/>[Export(typeof(ImageFormat))]"]
        MgfFormat["MgfFormat : PngFormat<br/>[Export(typeof(ImageFormat))]"]
    end
    
    FormatCatalog --> BmpFormat
    FormatCatalog --> PngFormat
    FormatCatalog --> TgaFormat
    FormatCatalog --> JpegFormat
    FormatCatalog --> TifFormat
    FormatCatalog --> MngFormat
    FormatCatalog --> PgaFormat  
    FormatCatalog --> MgfFormat
```

Sources: [GameRes/ImageBMP.cs:49-50](), [GameRes/ImagePNG.cs:36-37](), [ArcFormats/ImageMNG.cs:42-43](), [ArcFormats/Palette/ImagePGA.cs:31-32]()

## Standard Image Format Implementations

### BMP Format with Extension System

The BMP format implementation includes an extensible system for handling format variants through the `IBmpExtension` interface:

```mermaid
graph LR
    BmpFormat["BmpFormat"] --> IBmpExtension["IBmpExtension Interface"]
    IBmpExtension --> BitmapWithAlpha["BitmapWithAlpha<br/>[Export(typeof(IBmpExtension))]"]
    IBmpExtension --> AlpBitmap["AlpBitmap<br/>[Export(typeof(IBmpExtension))]<br/>NekoSDK Alpha Channel"]
    
    BmpFormat --> BmpBitmapDecoder["WPF BmpBitmapDecoder"]
    BmpFormat --> EnableExtensions["LocalResourceSetting<br/>BMPEnableExtensions"]
```

The `BmpFormat` class uses MEF to import all available `IBmpExtension` implementations and attempts to process them when extensions are enabled.

Sources: [GameRes/ImageBMP.cs:44-99](), [GameRes/ImageBMP.cs:159-235](), [ArcFormats/NekoSDK/ImageALP.cs:34-109]()

### PNG Format as Foundation

PNG serves as the foundation format, with many game-specific formats being PNG variants:

```mermaid
classDiagram
    class PngFormat {
        +Tag = "PNG"
        +Signature = 0x474e5089
        +Priority = 100
        +HeaderBytes
        +ReadMetaData()
        +Read()
        +Write()
        +FindChunk()
    }
    
    class PgaFormat {
        +Tag = "PGA" 
        +Signature = 0x50414750
        +DeobfuscateStream()
    }
    
    class MgfFormat {
        +Tag = "MGF"
        +Signature = 0x696C614D
    }
    
    PngFormat <|-- PgaFormat : "extends"
    PngFormat <|-- MgfFormat : "extends"
```

Sources: [GameRes/ImagePNG.cs:38-192](), [ArcFormats/Palette/ImagePGA.cs:32-80](), [ArcFormats/Malie/ImageMGF.cs:35-74]()

## Format Detection and Processing Pipeline

The image format system uses a multi-stage detection and processing pipeline:

```mermaid
flowchart TD
    RawData["Raw Image Data"] --> SignatureCheck["Signature Detection"]
    SignatureCheck --> FormatCatalog["FormatCatalog.FindFormats()"]
    FormatCatalog --> MetaDataRead["ImageFormat.ReadMetaData()"]
    
    MetaDataRead --> ValidFormat{"Valid Format?"}
    ValidFormat -->|Yes| ImageRead["ImageFormat.Read()"]
    ValidFormat -->|No| NextFormat["Try Next Format"]
    NextFormat --> MetaDataRead
    
    ImageRead --> WPFDecoder["WPF Bitmap Decoder"]
    ImageRead --> CustomDecoder["Custom Format Decoder"]
    
    WPFDecoder --> BitmapSource["BitmapSource"]
    CustomDecoder --> BitmapSource
    BitmapSource --> ImageData["ImageData Result"]
    
    subgraph "WPF Decoders"
        PngBitmapDecoder["PngBitmapDecoder"]
        BmpBitmapDecoder["BmpBitmapDecoder"] 
        JpegBitmapDecoder["JpegBitmapDecoder"]
        TiffBitmapDecoder["TiffBitmapDecoder"]
    end
    
    WPFDecoder --> PngBitmapDecoder
    WPFDecoder --> BmpBitmapDecoder
    WPFDecoder --> JpegBitmapDecoder
    WPFDecoder --> TiffBitmapDecoder
```

Sources: [GameRes/ImagePNG.cs:47-54](), [GameRes/ImageBMP.cs:74-99](), [GameRes/ImageJPEG.cs:59-66]()

## Image Metadata Processing

Each format implements specialized metadata extraction tailored to its structure:

| Format | Metadata Class | Key Properties | Special Handling |
|--------|---------------|----------------|------------------|
| BMP | `BmpMetaData` | `ImageLength`, `ImageOffset` | Extension system support |
| TGA | `TgaMetaData` | `ImageType`, `ColormapType`, `Descriptor` | Colormap and compression detection |
| MNG | `MngMetaData` | `PngOffset` | Multi-frame container |
| Standard | `ImageMetaData` | `Width`, `Height`, `BPP`, `OffsetX`, `OffsetY` | Base properties |

Sources: [GameRes/ImageBMP.cs:38-42](), [GameRes/ImageTGA.cs:36-45](), [ArcFormats/ImageMNG.cs:34-37]()

## Format-Specific Processing Examples

### TGA Format with Compression Support

The TGA format implementation demonstrates complex format handling with multiple image types and compression schemes:

```mermaid
graph TD
    TgaMetaData["TgaMetaData"] --> Reader["TgaFormat.Reader"]
    Reader --> ImageType{"Image Type"}
    
    ImageType -->|1,2,3| ReadRaw["ReadRaw()<br/>Uncompressed"]
    ImageType -->|10,11| ReadRLE["ReadRLE()<br/>Run-Length Encoded"]
    ImageType -->|9,32,33| NotImplemented["Huffman/Delta<br/>Not Implemented"]
    
    ReadRaw --> FlipCheck{"Descriptor & 0x20"}
    ReadRLE --> FlipCheck
    FlipCheck -->|0| FlipVertical["Flip Vertically"]
    FlipCheck -->|1| KeepOrientation["Keep Orientation"]
    
    FlipVertical --> PixelData["Final Pixel Data"]
    KeepOrientation --> PixelData
```

Sources: [GameRes/ImageTGA.cs:243-326](), [GameRes/ImageTGA.cs:268-284](), [GameRes/ImageTGA.cs:286-326]()

### PNG Chunk Processing

The PNG format handler includes specialized chunk processing for extended features:

```mermaid
graph LR
    PngStream["PNG Stream"] --> ChunkReader["Chunk Reader"]
    ChunkReader --> IHDR["IHDR Chunk<br/>Image Header"]
    ChunkReader --> oFFs["oFFs Chunk<br/>Image Offset"]
    ChunkReader --> IDAT["IDAT Chunk<br/>Image Data"]
    
    IHDR --> ImageMetaData["ImageMetaData<br/>Width, Height, BPP"]
    oFFs --> OffsetData["OffsetX, OffsetY"]
    IDAT --> EndProcessing["End Processing"]
    
    OffsetData --> ImageMetaData
```

Sources: [GameRes/ImagePNG.cs:121-169](), [GameRes/ImagePNG.cs:149-167]()

## Game-Specific Format Extensions

### Obfuscated PNG Variants

Several game engines use obfuscated PNG formats that require preprocessing:

```mermaid
graph TD
    ObfuscatedFile["Obfuscated File"] --> HeaderCheck["Check Custom Signature"]
    HeaderCheck --> PgaFormat["PGA Format<br/>Signature: PGAP"]
    HeaderCheck --> MgfFormat["MGF Format<br/>Signature: Mali"]
    
    PgaFormat --> PgaDeobfuscate["XOR with 'PGAECODE'"]
    MgfFormat --> MgfDeobfuscate["Replace 'MalieGF' with PNG header"]
    
    PgaDeobfuscate --> PngStream["Standard PNG Stream"]
    MgfDeobfuscate --> PngStream
    PngStream --> PngDecoder["PNG Decoder"]
```

Sources: [ArcFormats/Palette/ImagePGA.cs:69-79](), [ArcFormats/Malie/ImageMGF.cs:42-62]()

### Alpha Channel Extensions

The NekoSDK BMP extension demonstrates how game-specific enhancements are implemented:

```mermaid
flowchart TD
    BmpFile["BMP File"] --> AlpCheck["Check for .alp file"]
    AlpCheck -->|Found| ReadAlpha["Read Alpha Channel"]
    AlpCheck -->|Not Found| StandardBmp["Standard BMP Processing"]
    
    ReadAlpha --> AlphaData["Alpha Channel Data"]
    BmpFile --> BmpData["RGB Image Data"]
    
    AlphaData --> Combine["Combine RGB + Alpha"]
    BmpData --> Combine
    Combine --> BgraOutput["BGRA32 Output"]
    
    StandardBmp --> BgrOutput["BGR24/BGR32 Output"]
```

Sources: [ArcFormats/NekoSDK/ImageALP.cs:37-84](), [ArcFormats/NekoSDK/ImageALP.cs:86-108]()

---

# Page: Common Archive Utilities

# Common Archive Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/ArcAVC.cs](ArcFormats/ArcAVC.cs)
- [ArcFormats/ArcCommon.cs](ArcFormats/ArcCommon.cs)
- [ArcFormats/BlackCyc/AudioVAW.cs](ArcFormats/BlackCyc/AudioVAW.cs)
- [ArcFormats/HuffmanCompression.cs](ArcFormats/HuffmanCompression.cs)

</details>



This document covers the shared utility functions and classes that provide common functionality across the GARbro format handling system. These utilities handle format detection, string manipulation, specialized operations, and other cross-cutting concerns used by multiple archive and format implementations.

For information about core binary operations and data processing, see [Binary Operations and Utilities](#6.1). For details about image format handling, see [Image Format Support](#6.2).

## AutoEntry System

The `AutoEntry` class provides lazy evaluation of archive entry properties, enabling efficient format detection and type determination without immediate processing overhead.

```mermaid
graph TD
    A[AutoEntry] --> B["Lazy<IResource> m_res"]
    A --> C["Lazy<string> m_name"]  
    A --> D["Lazy<string> m_type"]
    
    B --> E[DetectFileType]
    E --> F[FormatCatalog.LookupSignature]
    E --> G["Special Cases<br/>(OGG, WAV, BMP)"]
    
    C --> H[GetName]
    H --> I["Path.ChangeExtension"]
    
    D --> J[GetEntryType]
    
    K[Create] --> A
    K --> L["ArcView file<br/>offset<br/>base_name"]
```

The `AutoEntry` class implements deferred resource type detection through lazy evaluation patterns. When an entry is created, type detection is deferred until the `Type` or `Name` properties are accessed.

**Core Components:**

- **AutoEntry Constructor**: Takes a base name and type detection function [ArcFormats/ArcCommon.cs:51-56]()
- **Create Method**: Factory method that creates entries with signature-based detection [ArcFormats/ArcCommon.cs:58-61]()  
- **DetectFileType**: Analyzes file signatures to determine resource type [ArcFormats/ArcCommon.cs:63-79]()

The detection process handles special cases for common formats like OGG audio, WAV audio, and BMP images before falling back to the general format catalog lookup.

Sources: [ArcFormats/ArcCommon.cs:34-95]()

## String Extension Utilities

The `StringExtensions` class provides specialized string manipulation methods optimized for filename and extension handling in archive contexts.

```mermaid
graph LR
    A[StringExtensions] --> B[HasExtension]
    A --> C[HasAnyOfExtensions]
    A --> D[GetExtensionIndex]
    A --> E[ToLowerAscii]
    A --> F[ToLowerShiftJis]
    
    B --> G["Case-insensitive<br/>extension matching"]
    C --> H["Multiple extension<br/>checking"]
    D --> I["Path-aware extension<br/>index calculation"]
    E --> J["ASCII lowercase<br/>conversion"]
    F --> K["Shift-JIS lowercase<br/>conversion"]
```

**Key Methods:**

| Method | Purpose | Implementation Details |
|--------|---------|----------------------|
| `HasExtension` | Check single extension match | Handles both dot-prefixed and plain extensions [ArcFormats/ArcCommon.cs:102-114]() |
| `HasAnyOfExtensions` | Check multiple extension matches | Optimized for batch extension checking [ArcFormats/ArcCommon.cs:119-137]() |
| `GetExtensionIndex` | Find extension start position | Path-separator aware calculation [ArcFormats/ArcCommon.cs:139-154]() |
| `ToLowerAscii` | ASCII-only lowercase | Optimized for ASCII character range [ArcFormats/ArcCommon.cs:159-180]() |
| `ToLowerShiftJis` | Shift-JIS lowercase | Handles multi-byte character encoding [ArcFormats/ArcCommon.cs:185-202]() |

The extension methods handle edge cases like paths ending with separators and properly distinguish between file extensions and path components.

Sources: [ArcFormats/ArcCommon.cs:97-203]()

## Format Detection System

The format detection system integrates with the AutoEntry mechanism to provide signature-based file type identification.

```mermaid
flowchart TD
    A["File Signature<br/>(uint32)"] --> B[DetectFileType]
    B --> C{"Signature == 0"}
    C -->|Yes| D[Return null]
    C -->|No| E[Check Special Cases]
    
    E --> F{"OGG Audio<br/>Signature Match"}
    F -->|Yes| G[Return OggAudio.Instance]
    F -->|No| H{"WAV Audio<br/>Signature Match"}
    
    H -->|Yes| I[Return AudioFormat.Wav]
    H -->|No| J{"BMP Image<br/>(0x4D42 & 0xFFFF)"}
    
    J -->|Yes| K[Return ImageFormat.Bmp]
    J -->|No| L[FormatCatalog.LookupSignature]
    
    L --> M{"Multiple Matches<br/>(Ambiguous)"}
    M -->|Yes| N[Return null]
    M -->|No| O{"No Matches"}
    O -->|Yes| N
    O -->|No| P[Return Single Match]
```

The detection process prioritizes common formats with well-known signatures before consulting the comprehensive format catalog. This approach optimizes for performance while maintaining accuracy.

**Detection Priority:**
1. Null signature check (invalid files)
2. Audio formats (OGG, WAV)
3. Common image formats (BMP)
4. Format catalog lookup
5. Ambiguity resolution

Sources: [ArcFormats/ArcCommon.cs:63-79]()

## Specialized Utility Classes

### MMX Operations

The `MMX` class provides MMX-style packed arithmetic operations for image processing and data manipulation.

```mermaid
graph TD
    A[MMX] --> B[PAddB]
    A --> C[PAddW] 
    A --> D[PAddD]
    A --> E[PSubB]
    A --> F[PSubW]
    A --> G[PSubD]
    A --> H[PSllD]
    A --> I[PSrlD]
    
    B --> J["Packed byte addition<br/>(8x8-bit)"]
    C --> K["Packed word addition<br/>(4x16-bit)"]
    D --> L["Packed dword addition<br/>(2x32-bit)"]
    E --> M["Packed byte subtraction"]
    F --> N["Packed word subtraction"] 
    G --> O["Packed dword subtraction"]
    H --> P["Packed left shift"]
    I --> Q["Packed right shift"]
```

**Operation Types:**

| Operation Class | Methods | Data Types Supported |
|----------------|---------|---------------------|
| Addition | `PAddB`, `PAddW`, `PAddD` | 8-bit, 16-bit, 32-bit packed |
| Subtraction | `PSubB`, `PSubW`, `PSubD` | 8-bit, 16-bit, 32-bit packed |
| Bit Shifting | `PSllD`, `PSrlD` | 32-bit packed left/right |

### Debug Utilities

The `Dump` class provides conditional debugging support for data inspection during development.

```mermaid
graph LR
    A[Dump] --> B[DirectoryName]
    A --> C[Write]
    
    B --> D["User Profile Directory<br/>Default Target"]
    C --> E["Conditional DEBUG<br/>Compilation"]
    C --> F["File.Create<br/>Binary Output"]
```

The `Write` method only executes in DEBUG builds, preventing performance impact in release versions.

Sources: [ArcFormats/ArcCommon.cs:245-343]()

## Compression Utilities

The system includes Huffman compression support as a common utility across multiple archive formats.

```mermaid
graph TD
    A[HuffmanStream] --> B[PackedStream]
    B --> C[HuffmanDecompressor]
    
    C --> D[Initialize]
    C --> E[Unpack]
    C --> F[CreateTree]
    
    D --> G[MsbBitStream]
    E --> H["Symbol Decoding<br/>Loop"]
    F --> I["Huffman Tree<br/>Construction"]
    
    J[HuffmanDecoder] --> K["Standalone<br/>Decoder"]
    K --> L["BinMemoryStream<br/>Integration"]
```

**Key Components:**

- **HuffmanStream**: Stream wrapper for Huffman-compressed data [ArcFormats/HuffmanCompression.cs:31-36]()
- **HuffmanDecompressor**: Core decompression logic with tree construction [ArcFormats/HuffmanCompression.cs:38-109]()
- **HuffmanDecoder**: Standalone decoder for byte array operations [ArcFormats/HuffmanCompression.cs:111-140]()

The decompressor builds Huffman trees dynamically and supports variable-length symbol encoding with bit-stream input processing.

Sources: [ArcFormats/HuffmanCompression.cs:25-141]()

## Integration with Format Handlers

These utilities integrate throughout the format handling system, providing consistent behavior across different archive implementations.

```mermaid
graph TB
    A["Format Handlers<br/>(ArcFormats)"] --> B[AutoEntry]
    A --> C[StringExtensions]
    A --> D[MMX Operations]
    A --> E[Compression Utils]
    
    B --> F["Lazy Type Detection<br/>Performance Optimization"]
    C --> G["Filename Processing<br/>Extension Matching"]
    D --> H["Image Processing<br/>Pixel Manipulation"]
    E --> I["Data Decompression<br/>Multiple Algorithms"]
    
    J[FormatCatalog] --> B
    K[VFS] --> C
    L["Image Decoders"] --> D
    M["Archive Readers"] --> E
```

The utilities serve as foundational components that higher-level format handlers depend on for consistent behavior and performance optimization.

Sources: [ArcFormats/ArcCommon.cs:1-359](), [ArcFormats/HuffmanCompression.cs:1-141]()