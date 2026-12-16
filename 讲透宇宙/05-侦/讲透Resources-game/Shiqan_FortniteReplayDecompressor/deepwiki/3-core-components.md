<!-- source: DeepWiki mcp.deepwiki.com · repo Shiqan/FortniteReplayDecompressor · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader/FortniteReplayBuilder.cs](src/FortniteReplayReader/FortniteReplayBuilder.cs)
- [src/Unreal.Core.Test/FGameplayTagContainerTest.cs](src/Unreal.Core.Test/FGameplayTagContainerTest.cs)
- [src/Unreal.Core/BinaryReader.cs](src/Unreal.Core/BinaryReader.cs)
- [src/Unreal.Core/BitReader.cs](src/Unreal.Core/BitReader.cs)
- [src/Unreal.Core/FArchive.cs](src/Unreal.Core/FArchive.cs)
- [src/Unreal.Core/FBitArchive.cs](src/Unreal.Core/FBitArchive.cs)
- [src/Unreal.Core/Models/FGameplayTag.cs](src/Unreal.Core/Models/FGameplayTag.cs)
- [src/Unreal.Core/Models/NetGuidCache.cs](src/Unreal.Core/Models/NetGuidCache.cs)
- [src/Unreal.Core/NetBitReader.cs](src/Unreal.Core/NetBitReader.cs)
- [src/Unreal.Core/NetFieldParser.cs](src/Unreal.Core/NetFieldParser.cs)
- [src/Unreal.Core/ReplayReader.cs](src/Unreal.Core/ReplayReader.cs)

</details>



This document provides a comprehensive overview of the main system components that form the foundation of the FortniteReplayDecompressor library. It covers the core architectural elements responsible for parsing, decrypting, decompressing, and deserializing Unreal Engine replay files into structured C# objects.

For information about the overall data processing pipeline, see [Architecture](#2). For details about specific data models and their network export attributes, see [Data Models](#4).

## Component Architecture Overview

The core system is built around several key components that work together to transform binary replay data into structured objects:

**System Architecture Diagram**
```mermaid
graph TB
    subgraph "Entry Points"
        FR["FortniteReplayReader"]
        CR["ConsoleReader"]
    end
    
    subgraph "Core Processing Layer"
        RR["ReplayReader&lt;T&gt;<br/>Abstract Base"]
        FRB["FortniteReplayBuilder<br/>Data Aggregator"]
    end
    
    subgraph "Binary Reading Infrastructure"
        BR["BinaryReader<br/>Standard Archives"]
        BitR["BitReader<br/>Bit-level Operations"]
        NBR["NetBitReader<br/>Network Serialization"]
    end
    
    subgraph "Network Processing"
        NFP["NetFieldParser<br/>Property Deserialization"]
        NGC["NetGuidCache<br/>GUID Resolution"]
    end
    
    subgraph "Infrastructure Services"
        UE["Unreal.Encryption<br/>DecryptBuffer()"]
        OS["OozSharp<br/>Oodle.DecompressReplayData()"]
    end
    
    FR --> RR
    CR --> FR
    RR --> FRB
    RR --> BR
    RR --> BitR
    RR --> NBR
    RR --> NFP
    RR --> NGC
    RR --> UE
    RR --> OS
    
    NFP --> NGC
    NBR --> NFP
    BitR --> NBR
```

Sources: [src/Unreal.Core/ReplayReader.cs:17-100](), [src/FortniteReplayReader/FortniteReplayReader.cs:22-44]()

## ReplayReader System Foundation

The `ReplayReader<T>` abstract class serves as the core orchestrator for all replay processing operations. It implements the complete parsing pipeline from raw binary data to structured objects. For details, see [ReplayReader System](#3.1).

### Key Responsibilities

| Component | Primary Function | Key Methods |
|-----------|------------------|-------------|
| `ReplayReader<T>` | Orchestrates parsing pipeline | `ReadReplay()`, `ReadReplayChunks()`, `ReadReplayData()` |
| `FortniteReplayReader` | Game-specific implementation | `OnExportRead()`, `OnChannelOpened()`, `DecryptBuffer()` |
| `FortniteReplayBuilder` | Aggregates game data | `UpdateGameState()`, `UpdateTeamData()`, `Build()` |

### Core Processing Flow

**Replay Parsing Sequence**
```mermaid
flowchart TD
    RR["ReplayReader&lt;T&gt;.ReadReplay()"]
    RI["ReadReplayInfo()<br/>File Metadata"]
    RC["ReadReplayChunks()<br/>Process Data Chunks"]
    
    RR --> RI
    RR --> RC
    
    RC --> RH["ReadReplayHeader()<br/>Network Versions"]
    RC --> RD["ReadReplayData()<br/>Network Packets"]
    RC --> RE["ReadEvent()<br/>Game Events"]
    RC --> RCP["ReadCheckpoint()<br/>State Snapshots"]
    
    RD --> DB["DecryptBuffer()<br/>AES Decryption"]
    RD --> DC["Decompress()<br/>Oodle Decompression"]
    RD --> RDF["ReadDemoFrameIntoPlaybackPackets()"]
    
    RDF --> RP["ReadPacket()<br/>Individual Network Packets"]
    RP --> RRP["ReceivedRawPacket()<br/>Process Bunches"]
```

Sources: [src/Unreal.Core/ReplayReader.cs:106-116](), [src/Unreal.Core/ReplayReader.cs:162-177](), [src/Unreal.Core/ReplayReader.cs:312-355]()

## Binary Data Reading Infrastructure

The system employs a three-tier approach to binary data reading, each optimized for different use cases and data formats. For details, see [Binary Data Reading](#3.2).

### Archive Hierarchy

The binary reading infrastructure follows a clear inheritance hierarchy designed for different data access patterns:

**FArchive Class Hierarchy**
```mermaid
graph TB
    FA["FArchive<br/>Abstract Base<br/>Position, CanRead(), AtEnd()"]
    FBA["FBitArchive<br/>Bit Operations<br/>ReadBit(), ReadBits(), Mark()/Pop()"]
    BR["BinaryReader<br/>Standard Archives<br/>ReadBytes(), ReadUInt32(), ReadFString()"]
    BitR["BitReader<br/>Bit-level Reading<br/>ReadBitsToInt(), ReadSerializedInt()"]
    NBR["NetBitReader<br/>Network Serialization<br/>SerializeRepMovement(), SerializePropertyXXX()"]
    
    FA --> FBA
    FA --> BR
    FBA --> BitR
    BitR --> NBR
    
    FA -.-> VersionInfo["NetworkVersion<br/>EngineNetworkVersion<br/>ReplayHeaderFlags"]
    BitR -.-> BufferMgmt["Buffer: ReadOnlyMemory&lt;byte&gt;<br/>Position: int<br/>LastBit: int"]
    NBR -.-> NetOps["SerializePropertyFloat()<br/>SerializePropertyVector()<br/>SerializeRepMovement()"]
```

### Specialized Reading Operations

| Reader Type | Specialized For | Key Methods |
|-------------|----------------|-------------|
| `BinaryReader` | Standard data types, strings | `ReadUInt32()`, `ReadFString()`, `ReadIntPacked()` |
| `BitReader` | Bit-precise operations | `ReadBit()`, `ReadBitsToInt()`, `ReadSerializedInt()` |
| `NetBitReader` | Network property serialization | `SerializeRepMovement()`, `SerializePropertyVector()`, `SerializePropertyQuantizedVector()` |

Sources: [src/Unreal.Core/FArchive.cs:12-43](), [src/Unreal.Core/BitReader.cs:14-85](), [src/Unreal.Core/NetBitReader.cs:11-40](), [src/Unreal.Core/BinaryReader.cs:12-45]()

## Network Field Processing Engine

The network field processing system handles the complex task of deserializing network-replicated properties using reflection and attribute-driven configuration. For details, see [Network Field Parsing](#3.3).

### NetFieldParser Architecture

**Property Deserialization Engine**
```mermaid
graph LR
    subgraph "Configuration Phase"
        T["Types with<br/>NetFieldExportGroupAttribute"]
        NFP_INIT["NetFieldParser()<br/>Constructor"]
        NFGI["NetFieldGroupInfo<br/>Properties & Handles"]
    end
    
    subgraph "Runtime Processing"
        NFL["NetFieldExport<br/>Property Metadata"]
        NFP_READ["NetFieldParser.ReadField()"]
        ST["SetType()<br/>Property Assignment"]
    end
    
    subgraph "Data Resolution"
        NGC["NetGuidCache<br/>GUID to PathName"]
        RES["IResolvable.Resolve()"]
    end
    
    T --> NFP_INIT
    NFP_INIT --> NFGI
    NFL --> NFP_READ
    NFP_READ --> ST
    ST --> NGC
    NGC --> RES
    
    NFGI -.-> LOOKUP["Properties: KeyList&lt;string, NetFieldInfo&gt;<br/>Handles: Dictionary&lt;uint, NetFieldInfo&gt;"]
    NGC -.-> CACHE["NetGuidToPathName<br/>NetFieldExportGroupMap<br/>ExternalData"]
```

### Property Type Mapping

The `NetFieldParser` maintains comprehensive mappings between Unreal Engine property types and C# representations:

| RepLayoutCmdType | C# Handler | NetBitReader Method |
|------------------|------------|-------------------|
| `PropertyBool` | `bool` | `SerializePropertyBool()` |
| `PropertyFloat` | `float` | `SerializePropertyFloat()` |
| `PropertyVector` | `FVector` | `SerializePropertyVector()` |
| `RepMovement` | `FRepMovement` | `SerializeRepMovement()` |
| `DynamicArray` | `Array` | `ReadArrayField()` |
| `PropertyObject` | `uint` | `SerializePropertyObject()` |

Sources: [src/Unreal.Core/NetFieldParser.cs:18-127](), [src/Unreal.Core/NetFieldParser.cs:356-445](), [src/Unreal.Core/Models/NetGuidCache.cs:12-71]()

## FortniteReplayBuilder

The `FortniteReplayBuilder` is responsible for aggregating raw network exports into the final `FortniteReplay` structure. It manages the correlation between actor channels, player states, and pawns. For details, see [FortniteReplayBuilder](#3.4).

### Key Logic Patterns
- **Channel Tracking**: Maps network channel indices to actor GUIDs using `_actorToChannel` and `_channelToActor` [src/FortniteReplayReader/FortniteReplayBuilder.cs:19-20]().
- **Late Binding**: Queues `PlayerPawn` updates if the corresponding `PlayerState` has not been received yet via `_queuedPlayerPawns` [src/FortniteReplayReader/FortniteReplayBuilder.cs:26-27]().
- **Data Consolidation**: Merges disparate network updates into `GameData`, `MapData`, and `TeamData` collections [src/FortniteReplayReader/FortniteReplayBuilder.cs:15-17]().

Sources: [src/FortniteReplayReader/FortniteReplayBuilder.cs:13-68]()

## Compression and Encryption

Replay data is typically stored in compressed chunks, and some portions may be encrypted. For details, see [Compression and Encryption](#3.5).

- **Encryption**: Uses `DecryptBuffer` to handle AES-ECB decryption of replay chunks [src/Unreal.Core/ReplayReader.cs:176-176]().
- **Compression**: Implements Oodle (Kraken/Mermaid) decompression via `OozSharp` to expand `FArchive` data [src/Unreal.Core/ReplayReader.cs:177-177]().

Sources: [src/Unreal.Core/ReplayReader.cs:162-180]()

## Component Interaction Flow

The following diagram illustrates how the core components interact during replay processing:

**System Interaction Sequence**
```mermaid
sequenceDiagram
    participant FR as FortniteReplayReader
    participant RR as ReplayReader&lt;T&gt;
    participant BR as BinaryReader
    participant NFP as NetFieldParser
    participant NGC as NetGuidCache
    participant FRB as FortniteReplayBuilder
    
    FR->>RR: ReadReplay(archive)
    RR->>BR: ReadReplayChunks()
    BR->>RR: ReadReplayData(chunk)
    RR->>RR: DecryptBuffer() / Decompress()
    RR->>RR: ReadDemoFrameIntoPlaybackPackets()
    RR->>RR: ReceivedRawPacket()
    RR->>NFP: ReadField(export, handle)
    NFP->>NGC: Resolve(netguid)
    NGC-->>NFP: PathName / TagName
    NFP->>NFP: SetType() / CreateSetter()
    NFP-->>RR: Updated object
    RR->>FR: OnExportRead(exportGroup)
    FR->>FRB: UpdatePlayerPawn() / UpdateGameState()
    FRB-->>FR: Aggregated data
```

Sources: [src/Unreal.Core/ReplayReader.cs:106-116](), [src/Unreal.Core/NetFieldParser.cs:281-354](), [src/FortniteReplayReader/FortniteReplayBuilder.cs:59-68]()

---

