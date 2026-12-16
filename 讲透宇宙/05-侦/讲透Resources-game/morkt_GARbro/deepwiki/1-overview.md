<!-- source: DeepWiki mcp.deepwiki.com · repo morkt/GARbro · page 1 Overview · fetched 2026-11-16 -->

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

