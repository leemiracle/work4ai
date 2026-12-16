<!-- source: DeepWiki mcp.deepwiki.com · repo morkt/GARbro · page 4 Format Handling Libraries · fetched 2026-11-16 -->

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

