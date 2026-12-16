<!-- source: DeepWiki mcp.deepwiki.com · repo Shiqan/FortniteReplayDecompressor · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader.Test/PlayerElimTest.cs](src/FortniteReplayReader.Test/PlayerElimTest.cs)
- [src/FortniteReplayReader/FortniteReplayReader.cs](src/FortniteReplayReader/FortniteReplayReader.cs)
- [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs](src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs)
- [src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs](src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs)
- [src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs](src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs)
- [src/Unreal.Core/ReplayReader.cs](src/Unreal.Core/ReplayReader.cs)

</details>



This document describes the core architectural patterns and design principles of the FortniteReplayDecompressor system. It covers how the major components interact to process Fortnite replay files from raw binary data into structured C# objects.

For information about specific data models and their properties, see [Data Models](#4). For implementation details of individual components, see [Core Components](#3).

## System Overview

The FortniteReplayDecompressor follows a layered architecture that processes Unreal Engine replay files through a series of specialized components. The system is built around an abstract `ReplayReader<T>` foundation that provides the core replay parsing logic, with `FortniteReplayReader` implementing game-specific functionality.

```mermaid
graph TB
    subgraph "Application Layer"
        CR["ConsoleReader"] --> FRR
        BR["BenchmarkReader"] --> FRR
    end
    
    subgraph "Core Processing Engine"
        FRR["FortniteReplayReader<br/>Game-Specific Parser"]
        RR["ReplayReader&lt;T&gt;<br/>Abstract Base Class"]
        FRB["FortniteReplayBuilder<br/>Data Aggregation"]
        
        FRR --> RR
        FRR --> FRB
    end
    
    subgraph "Network Data Parsing"
        NFP["NetFieldParser<br/>Property Deserialization"]
        NGC["NetGuidCache<br/>Object Reference Resolution"]
        
        RR --> NFP
        RR --> NGC
    end
    
    subgraph "Infrastructure Layer"
        UE["Unreal.Encryption<br/>Decryption Services"]
        OS["OozSharp<br/>Oodle Decompression"]
        
        RR --> UE
        RR --> OS
    end
    
    subgraph "Binary Data Reading"
        BR_BIN["BinaryReader<br/>FArchive Implementation"]
        NBR["NetBitReader<br/>Network Bit Parsing"]
        
        RR --> BR_BIN
        RR --> NBR
    end
    
    subgraph "Data Models"
        FR["FortniteReplay<br/>Final Output"]
        GS["GameState<br/>NetFieldExportGroup"]
        FPS["FortPlayerState<br/>NetFieldExportGroup"]
        PP["PlayerPawn<br/>NetFieldExportGroup"]
        
        FRB --> FR
        NFP --> GS
        NFP --> FPS
        NFP --> PP
    end
```

**High-Level System Architecture**

Sources: [src/Unreal.Core/ReplayReader.cs:17-100](), [src/FortniteReplayReader/FortniteReplayReader.cs:22-44]()

## Core Processing Pipeline

The replay processing follows a well-defined pipeline that transforms raw binary replay files into structured game data through multiple phases of parsing, decryption, decompression, and data modeling.

```mermaid
flowchart TD
    A["Raw .replay File"] --> B["ReadReplayInfo<br/>Metadata Parsing"]
    B --> C["ReadReplayChunks<br/>Chunk Processing Loop"]
    
    C --> D{Chunk Type}
    
    D -->|Header| E["ReadReplayHeader<br/>Version & Engine Info"]
    D -->|ReplayData| F["ReadReplayData<br/>Network Packets"]
    D -->|Checkpoint| G["ReadCheckpoint<br/>Game State Snapshots"]
    D -->|Event| H["ReadEvent<br/>Game Events"]
    
    F --> I["DecryptBuffer<br/>AES Decryption"]
    G --> I
    
    I --> J["Decompress<br/>Oodle Decompression"]
    
    J --> K["ReadDemoFrameIntoPlaybackPackets<br/>Frame Processing"]
    
    K --> L["ReceivedRawPacket<br/>Packet Parsing"]
    
    L --> M["NetBitReader<br/>Binary Data Reading"]
    
    M --> N["NetFieldParser<br/>Property Deserialization"]
    
    N --> O["OnExportRead<br/>Game Object Updates"]
    
    O --> P["FortniteReplayBuilder<br/>Data Aggregation"]
    
    H --> Q["ParseElimination<br/>Player Events"]
    H --> R["ParseMatchStats<br/>Game Statistics"]
    
    P --> S["FortniteReplay<br/>Final Structured Data"]
    Q --> S
    R --> S
```

**Core Data Processing Pipeline**

The pipeline handles four main chunk types from replay files:

- **Header chunks** contain version information and engine compatibility data.
- **ReplayData chunks** contain the actual network packets with game state updates.
- **Checkpoint chunks** provide periodic snapshots for fast-forwarding capabilities.
- **Event chunks** contain discrete game events like player eliminations and statistics.

For details, see [Replay Processing Pipeline](#2.1).

Sources: [src/Unreal.Core/ReplayReader.cs:106-116](), [src/Unreal.Core/ReplayReader.cs:162-180](), [src/FortniteReplayReader/FortniteReplayReader.cs:166-213]()

## Network Data Parsing Architecture

The network data parsing system handles the complex task of deserializing Unreal Engine's network-replicated properties from binary data into strongly-typed C# objects using attribute-driven configuration.

```mermaid
graph TB
    subgraph "Binary Data Layer"
        FA["FArchive<br/>Abstract Interface"]
        BR["BinaryReader<br/>Concrete Implementation"]
        NBR["NetBitReader<br/>Network Bit Reading"]
        
        FA --> BR
        BR --> NBR
    end
    
    subgraph "Network Protocol Layer"
        NFP["NetFieldParser<br/>Property Deserialization"]
        NGC["NetGuidCache<br/>Object Reference Cache"]
        VH["VersionHistory Enums<br/>Backward Compatibility"]
        
        NBR --> NFP
        NFP --> NGC
        NFP --> VH
    end
    
    subgraph "Attribute Configuration"
        NFEG["NetFieldExportGroup<br/>Class-Level Attributes"]
        NFE["NetFieldExport<br/>Property-Level Attributes"]
        NFERPC["NetFieldExportRPC<br/>Function-Level Attributes"]
        
        NFP --> NFEG
        NFEG --> NFE
        NFEG --> NFERPC
    end
    
    subgraph "Game Object Models"
        GS["GameState<br/>Match State & Settings"]
        FPS["FortPlayerState<br/>Player Information"]
        PP["PlayerPawn<br/>Character & Movement"]
        SZI["SafeZoneIndicator<br/>Storm Information"]
        SDL["SupplyDropLlama<br/>Map Objects"]
        
        NFP --> GS
        NFP --> FPS  
        NFP --> PP
        NFP --> SZI
        NFP --> SDL
    end
```

**Network Data Parsing System Architecture**

The parsing system uses a three-tier approach:

1.  **Binary Layer**: `FArchive` and `NetBitReader` handle low-level binary data reading with bit-level precision.
2.  **Protocol Layer**: `NetFieldParser` interprets Unreal's network protocol and manages object references via `NetGuidCache`.
3.  **Model Layer**: Attribute-decorated classes define the structure for parsed data, which are then passed to the `FortniteReplayBuilder`.

For details, see [Network Data Parsing](#2.2).

Sources: [src/Unreal.Core/ReplayReader.cs:60-61](), [src/Unreal.Core/ReplayReader.cs:98-99](), [src/FortniteReplayReader/FortniteReplayReader.cs:100-144]()

## Component Interaction Patterns

The system employs several key patterns for component interaction that maintain separation of concerns while enabling complex data processing workflows.

```mermaid
sequenceDiagram
    participant App as "ConsoleReader"
    participant FRR as "FortniteReplayReader"
    participant RR as "ReplayReader&lt;T&gt;"
    participant NFP as "NetFieldParser"
    participant FRB as "FortniteReplayBuilder"
    participant Models as "NetFieldExport Models"
    
    App->>FRR: ReadReplay(filename)
    FRR->>RR: ReadReplay(archive)
    
    loop For each chunk
        RR->>RR: ReadReplayChunks()
        RR->>RR: DecryptBuffer()
        RR->>RR: Decompress()
        RR->>NFP: Parse network data
        NFP->>Models: Deserialize properties
        Models-->>NFP: Populated objects
        NFP-->>RR: Parsed exports
        RR->>FRR: OnExportRead(channelIndex, exportGroup)
        FRR->>FRB: UpdateGameState() / UpdatePlayerState()
    end
    
    RR-->>FRR: Parsing complete
    FRR->>FRB: Build(replay)
    FRB-->>FRR: FortniteReplay object
    FRR-->>App: Final replay data
```

**Component Interaction Sequence**

Key interaction patterns include:

-   **Template Method Pattern**: `ReplayReader<T>` defines the parsing algorithm with game-specific hooks like `OnExportRead` and `OnNetDeltaRead`.
-   **Observer Pattern**: `OnExportRead()` callbacks allow game-specific processing of parsed data.
-   **Builder Pattern**: `FortniteReplayBuilder` accumulates parsed data and constructs the final object graph.

Sources: [src/Unreal.Core/ReplayReader.cs:106-116](), [src/FortniteReplayReader/FortniteReplayReader.cs:81-144](), [src/FortniteReplayReader/FortniteReplayReader.cs:40-43]()

## Version Compatibility System

The architecture includes a sophisticated version compatibility system that handles the evolution of Unreal Engine's network protocol and Fortnite's game-specific data formats across different game versions.

```mermaid
graph LR
    subgraph "Version Detection"
        RH["ReplayHeader<br/>NetworkVersion"]
        RV["ReplayInfo<br/>FileVersion"]
        ENH["EngineNetworkVersion<br/>Protocol Version"]
    end
    
    subgraph "Compatibility Enums"
        NVH["NetworkVersionHistory<br/>Core Protocol Changes"]
        ENVH["EngineNetworkVersionHistory<br/>Engine-Level Changes"]
        RVH["ReplayVersionHistory<br/>File Format Changes"]
    end
    
    subgraph "Conditional Parsing"
        CP["Conditional Property Reading"]
        CS["Conditional Struct Layouts"]
        CF["Conditional Function Signatures"]
    end
    
    RH --> NVH
    RV --> RVH
    ENH --> ENVH
    
    NVH --> CP
    ENVH --> CS
    RVH --> CF
    
    subgraph "Version-Aware Components"
        NFP_V["NetFieldParser<br/>Version-Aware Parsing"]
        NGC_V["NetGuidCache<br/>Version-Aware Caching"]
        BR_V["Branch Detection<br/>Fortnite Version Parsing"]
    end
    
    CP --> NFP_V
    CS --> NGC_V
    CF --> BR_V
```

**Version Compatibility Architecture**

The system handles version compatibility through:

-   **Multi-level Versioning**: File format (`ReplayVersionHistory`), network protocol (`NetworkVersionHistory`), and engine versions (`EngineNetworkVersionHistory`) are tracked independently.
-   **Branch Detection**: `FortniteReplayReader` extracts major and minor versions from the branch string (e.g., `++Fortnite+Release-11.00`) to gate game-specific parsing logic.
-   **Backward Compatibility**: The reader uses these versions to determine which fields are present in the binary stream.

For details, see [Version Compatibility System](#2.3).

Sources: [src/Unreal.Core/Models/Enums/EngineNetworkVersionHistory.cs:6-49](), [src/Unreal.Core/Models/Enums/NetworkVersionHistory.cs:6-30](), [src/Unreal.Core/Models/Enums/ReplayVersionHistory.cs:8-21](), [src/FortniteReplayReader/FortniteReplayReader.cs:49-63]()

---

