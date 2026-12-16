<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · extra page Chunk System · fetched 2026-11-16 -->

# Chunk System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs](Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExeOnly.cs](Nebula.Core/Data/Chunks/AppChunks/ExeOnly.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Extension.cs](Nebula.Core/Data/Chunks/AppChunks/Extension.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs](Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs)
- [Nebula.Core/Data/Chunks/Chunk.cs](Nebula.Core/Data/Chunks/Chunk.cs)
- [Nebula.Core/Data/Chunks/ChunkList.cs](Nebula.Core/Data/Chunks/ChunkList.cs)
- [Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs](Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs)
- [Nebula.Core/Data/Chunks/ChunkTypes/DataChunk.cs](Nebula.Core/Data/Chunks/ChunkTypes/DataChunk.cs)
- [Nebula.Core/Data/Chunks/ChunkTypes/IntChunk.cs](Nebula.Core/Data/Chunks/ChunkTypes/IntChunk.cs)
- [Nebula.Core/Data/Chunks/ChunkTypes/StringChunk.cs](Nebula.Core/Data/Chunks/ChunkTypes/StringChunk.cs)
- [Nebula.Core/Data/Chunks/ChunkTypes/UnknownChunk.cs](Nebula.Core/Data/Chunks/ChunkTypes/UnknownChunk.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs)
- [Nebula.Core/Memory/ByteWriter.cs](Nebula.Core/Memory/ByteWriter.cs)

</details>



## Purpose and Scope

The Chunk System provides the fundamental architecture for parsing and serializing data in Clickteam Fusion 2.5 formats. It defines a base infrastructure where all data structures (chunks) extend from a base `Chunk` class, use the `ChunkList` routing table for type identification, and implement standardized read/write methods for both CCN (runtime) and MFA (editor) formats.

This system handles the complexities of chunk-based file formats, including header validation, size tracking, data decompression (Zlib/OPF), and decryption (Mode 2/3).

---

## Architecture Overview

The chunk system implements a routing and serialization architecture that separates metadata management from type-specific logic.

**Chunk Architecture and Data Flow**

```mermaid
graph TB
    subgraph "Registry & Routing"
        CL["ChunkList / MFAChunkList<br/>ChunkJumpTable (Dictionary)"]
    end
    
    subgraph "Base Infrastructure"
        BC["Chunk (Abstract Base Class)<br/>ChunkID, ChunkSize, ChunkData"]
        BC -->|Method| IC["InitChunk / InitMFAChunk<br/>(Factory Methods)"]
        BC -->|Abstract| RS["ReadCCN / ReadMFA<br/>WriteCCN / WriteMFA"]
    end
    
    subgraph "Concrete Implementations"
        SC["Simple Chunks<br/>BoolChunk, IntChunk,<br/>StringChunk, DataChunk"]
        CC["Complex Chunks<br/>AppHeader, Frame,<br/>Extension, ObjectCommon"]
    end
    
    IC -->|Look up ID| CL
    CL -->|Instantiate| BC
    BC -->|Extended by| SC
    BC -->|Extended by| CC
```

**Sources:** [Nebula.Core/Data/Chunks/Chunk.cs:11-22](), [Nebula.Core/Data/Chunks/ChunkList.cs:15-17](), [Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs:5-6]()

---

## Chunk Base Class

`Chunk` is the abstract base class for all data blocks in the system. It manages the physical properties of a chunk (ID, flags, size) and provides the factory logic to handle decompression and decryption before passing data to concrete implementations.

### Class Structure

| Member | Type | Purpose |
|--------|------|---------|
| `ChunkID` | `short` | The unique identifier for the chunk type (e.g., `0x2223` for AppHeader). |
| `ChunkSize` | `int` | The size of the chunk data in the file. |
| `ChunkFlag` | `int` | Flags indicating compression or encryption status. |
| `ChunkData` | `byte[]` | The raw (or processed) byte array containing the chunk payload. |
| `InitChunk` | `static` | Factory method for CCN chunks; handles decryption and decompression. |
| `InitMFAChunk` | `static` | Factory method for MFA chunks. |

**Sources:** [Nebula.Core/Data/Chunks/Chunk.cs:16-21](), [Nebula.Core/Data/Chunks/Chunk.cs:23-24](), [Nebula.Core/Data/Chunks/Chunk.cs:78-79]()

### Initialization and Data Processing

When `InitChunk` is called, it performs the following lifecycle for a CCN chunk:

1. **Header Reading**: Reads the ID (2 bytes), Flag (2 bytes), and Size (4 bytes) [Nebula.Core/Data/Chunks/Chunk.cs:25-27]().
2. **Data Extraction**: Reads the raw bytes into a buffer [Nebula.Core/Data/Chunks/Chunk.cs:30]().
3. **Flag-Based Transformation**:
    - **Flag 0**: Raw data [Nebula.Core/Data/Chunks/Chunk.cs:38-40]().
    - **Flag 1 (Compression)**: Decompresses using `Decompressor.Decompress` (Zlib) or `Decompressor.DecompressOPF` depending on Fusion version [Nebula.Core/Data/Chunks/Chunk.cs:41-46]().
    - **Flag 2 (Encryption)**: Decrypts using `Decryption.TransformChunk` [Nebula.Core/Data/Chunks/Chunk.cs:47-50]().
    - **Flag 3 (Mode 3)**: Decodes using `Decryption.DecodeMode3` [Nebula.Core/Data/Chunks/Chunk.cs:51-53]().
4. **Routing**: Calls `ChunkJumpTable(id)` to instantiate the correct class [Nebula.Core/Data/Chunks/Chunk.cs:57]().

**Sources:** [Nebula.Core/Data/Chunks/Chunk.cs:23-61]()

---

## ChunkList Routing

The `ChunkList` class contains the `ChunkJumpTable`, a dictionary mapping `short` IDs to the `Type` of the concrete class that handles them.

**Code Entity Mapping: Chunk IDs to Classes**

```mermaid
map
    "0x2223" : "AppHeader"
    "0x2224" : "AppName"
    "0x2229" : "FrameItems"
    "0x224F" : "EngineVer"
    "0x3333" : "Frame"
    "0x4446" : "ObjectCommon"
    "0x6666" : "ImageBank"
    "0x7F7F" : "Last"
```

**Sources:** [Nebula.Core/Data/Chunks/ChunkList.cs:17-129]()

---

## Serialization Methods

Every chunk implementation must override four core methods to handle the two supported formats:

- `ReadCCN(ByteReader reader, params object[] extraInfo)`: Deserializes runtime format data [Nebula.Core/Data/Chunks/Chunk.cs:140]().
- `WriteCCN(ByteWriter writer, params object[] extraInfo)`: Serializes into runtime format [Nebula.Core/Data/Chunks/Chunk.cs:141]().
- `ReadMFA(ByteReader reader, params object[] extraInfo)`: Deserializes editor format data [Nebula.Core/Data/Chunks/Chunk.cs:142]().
- `WriteMFA(ByteWriter writer, params object[] extraInfo)`: Serializes into editor format [Nebula.Core/Data/Chunks/Chunk.cs:143]().

The `extraInfo` parameter is often used to pass parent objects or context-sensitive data, such as passing a `Frame` object to `FrameLayers` during reading [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs:31]().

---

## Simple Chunk Types

To reduce boilerplate, the system provides abstract base classes for chunks that only contain a single primitive value.

| Class | Value Type | Common Usage |
|-------|------------|--------------|
| `BoolChunk` | `bool` | Toggle flags like `ExeOnly`. |
| `IntChunk` | `int` | Numeric metadata like `EngineVer`. |
| `ShortChunk` | `short` | Small numeric identifiers. |
| `StringChunk` | `string` | Text metadata like `AppName` or `Author`. |
| `DataChunk` | `byte[]` | Raw binary blobs for `UnknownChunk`. |

### Implementation Example: BoolChunk
`BoolChunk` implements the standard `ReadCCN` by reading a boolean from the `ByteReader` [Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs:9-12]() and `WriteCCN` by writing it back [Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs:19-22]().

### Unknown and Transition Chunks
- **UnknownChunk**: A fallback used when a Chunk ID is not found in the `ChunkJumpTable`. It stores the data as a raw byte array to preserve it during re-serialization [Nebula.Core/Data/Chunks/Chunk.cs:155-157]().
- **TransitionChunk**: Used for frame transitions (Fade In/Out), often referencing external transition files [Nebula.Core/Data/Chunks/ChunkList.cs:35]().

**Sources:** [Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs:5-28](), [Nebula.Core/Data/Chunks/ChunkTypes/IntChunk.cs:5-28](), [Nebula.Core/Data/Chunks/ChunkTypes/StringChunk.cs:5-28](), [Nebula.Core/Data/Chunks/ChunkTypes/DataChunk.cs:5-28]()

---

## Complex Chunk Implementation: Extension

The `Extension` chunk demonstrates how complex chunks handle multi-format serialization. It manages metadata for third-party Clickteam extensions (MFXs).

| Step | CCN Logic (`ReadCCN`) | MFA Logic (`ReadMFA`) |
|------|-----------------------|-----------------------|
| **1** | Reads size and handle [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:25-26](). | Reads handle as Int [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:43](). |
| **2** | Reads Magic Number [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:27](). | Reads FileName/Name via `ReadAutoYuniversal` [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:44-45](). |
| **3** | Reads Version if not "Mini" [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:29-33](). | Reads Magic Number [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:46](). |
| **4** | Reads FileName and SubType [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:35-36](). | Skips Unicode flag [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:48](). |

**Sources:** [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:6-65]()

---

