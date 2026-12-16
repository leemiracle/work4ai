<!-- source: DeepWiki mcp.deepwiki.com · repo morkt/GARbro · page 5 Major Format Systems · fetched 2026-11-16 -->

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

