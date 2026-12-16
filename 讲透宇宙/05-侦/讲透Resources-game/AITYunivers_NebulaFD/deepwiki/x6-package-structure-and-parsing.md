<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · extra page Package Structure and Parsing · fetched 2026-11-16 -->

# Package Structure and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/About.cs](Nebula.Core/Data/Chunks/AppChunks/About.cs)
- [Nebula.Core/Data/Chunks/AppChunks/AppCodePage.cs](Nebula.Core/Data/Chunks/AppChunks/AppCodePage.cs)
- [Nebula.Core/Data/Chunks/AppChunks/AppName.cs](Nebula.Core/Data/Chunks/AppChunks/AppName.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Author.cs](Nebula.Core/Data/Chunks/AppChunks/Author.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Copyright.cs](Nebula.Core/Data/Chunks/AppChunks/Copyright.cs)
- [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs](Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs)
- [Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs](Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs](Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtensionsPath.cs](Nebula.Core/Data/Chunks/AppChunks/ExtensionsPath.cs)
- [Nebula.Core/Data/Chunks/AppChunks/HelpFile.cs](Nebula.Core/Data/Chunks/AppChunks/HelpFile.cs)
- [Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs](Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs)
- [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs](Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs](Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs)
- [Nebula.Core/Data/PackageReaders/CCNPackageData.cs](Nebula.Core/Data/PackageReaders/CCNPackageData.cs)
- [Nebula.Core/Memory/Decryption.cs](Nebula.Core/Memory/Decryption.cs)
- [Nebula.Core/Utilities/Parameters.cs](Nebula.Core/Utilities/Parameters.cs)

</details>



## Purpose and Scope

This document describes the CCN package format validation, parsing initialization, and chunk streaming architecture in the `CTF25.CCN` handler. It covers the detection of CCN files (including those embedded in EXE containers or wrapped with pack data), header validation, version requirements (Runtime 770, Build >= 280), the main chunk reading loop, and decryption key generation.

For details on the chunk type system and individual chunk implementations, see [Chunk System](). For frame-specific and object-specific chunk structures, see [Frame Chunks]() and [Object Chunks]().

---

## Parameters Configuration

The parsing behavior is driven by the `Parameters` class, which loads settings from `config.json`. These flags allow for selective parsing to optimize performance or handle specific edge cases.

### Global Configuration Flags
| Flag | Code Property | Description |
| :--- | :--- | :--- |
| `ignore_images` | `DontIncludeImages` | Skips image data reading. [Nebula.Core/Utilities/Parameters.cs:56-56]() |
| `ignore_fonts` | `DontIncludeFonts` | Skips font data reading. [Nebula.Core/Utilities/Parameters.cs:57-57]() |
| `ignore_sounds` | `DontIncludeSounds` | Skips sound data reading. [Nebula.Core/Utilities/Parameters.cs:58-58]() |
| `ignore_events` | `DontIncludeEvents` | Skips event parsing. [Nebula.Core/Utilities/Parameters.cs:60-60]() |
| `force_unicode` | `ForceUnicode` | Forces UTF-16LE string reading. [Nebula.Core/Utilities/Parameters.cs:66-66]() |
| `override_runtime_version` | `OverrideRuntimeVersion` | Forces a specific build version. [Nebula.Core/Utilities/Parameters.cs:68-68]() |

**Sources**: [Nebula.Core/Utilities/Parameters.cs:7-74]()

---

## Format Detection and Validation

The `CCNPackageData` class handles the core parsing of the CCN structure. Before chunk streaming begins, it validates the `PAMU` header and initializes the global `NebulaCore` state.

### PAMU Header Structure
The CCN format begins with a fixed-size header containing versioning metadata.

| Offset | Size | Field | Description |
| :--- | :--- | :--- | :--- |
| 0 | 4 bytes | `Header` | ASCII "PAMU" or "PAME" (Unicode indicator). [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:16-16]() |
| 4 | 2 bytes | `RuntimeVersion` | Expected to be 770 for Fusion 2.5. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:19-19]() |
| 6 | 2 bytes | `RuntimeSubversion` | Subversion identifier. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:20-20]() |
| 8 | 4 bytes | `ProductVersion` | Version major (e.g., 1 for Fusion 2.0). [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:21-21]() |
| 12 | 4 bytes | `ProductBuild` | The specific build number (e.g., 295). [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:22-22]() |

### Version Logic and Platform Detection
The parser adjusts the `NebulaCore` global state based on header values and specific chunks encountered during the loop.

```mermaid
flowchart TD
    Start["Read(ByteReader)"] --> ReadHeader["Read Header, Versions, Build"]
    ReadHeader --> OverrideCheck{"OverrideRuntimeVersion != -1?"}
    OverrideCheck -- Yes --> SetOverride["NebulaCore.Build = Parameters.OverrideRuntimeVersion"]
    OverrideCheck -- No --> SetBuild["NebulaCore.Build = ProductBuild"]
    
    SetBuild --> FusionCheck{"RuntimeVersion != 769?"}
    FusionCheck -- No --> F15["NebulaCore.Fusion = 1.5f"]
    FusionCheck -- Yes --> BuildCheck{"Build < 280?"}
    BuildCheck -- Yes --> F20["NebulaCore.Fusion = 2.0f + (ProductVersion == 1 ? 0.1f : 0)"]
    
    SetOverride --> UnicodeCheck{"Parameters.ForceUnicode?"}
    F15 --> UnicodeCheck
    F20 --> UnicodeCheck
    
    UnicodeCheck -- Yes --> SetUni["NebulaCore._yunicode = true"]
    UnicodeCheck -- No --> HeaderUni["NebulaCore._yunicode = (Header != 'PAME')"]
    
    SetUni --> Loop["Chunk Reading Loop"]
    HeaderUni --> Loop
```
**Sources**: [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:12-47]()

---

## Chunk Reading Loop

The parser iterates through the file using `Chunk.InitChunk(reader)` to identify chunk boundaries and `ReadCCN(chunkReader)` to process internal data.

### Implementation Flow
1. **Header Identification**: Reads the first 8 bytes of a chunk (ID and Size). [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:54-54]()
2. **State Updates**:
    - `ChunkID == 32494`: Sets `NebulaCore.Seeded = true`. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:57-58]()
    - `ChunkID == 8787`: Sets `NebulaCore.Plus = true`. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:59-60]()
    - `ChunkID == 0x2245`: Encountered `ExtendedHeader`, sets platform flags. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:61-62]()
3. **Termination**: The loop ends when `0x7F7F` (Last Chunk) is reached and followed by null bytes. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:63-64]()

### Platform Detection (`ExtendedHeader`)
The `ExtendedHeader` chunk ([Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:7-131]()) defines the target platform via `BuildType`:

| BuildType | Platform Flag |
| :--- | :--- |
| 0, 1, 2 | `NebulaCore.Windows = true` |
| 10 | `NebulaCore.Flash = true` |
| 12, 20, 34 | `NebulaCore.Android = true` |
| 13, 14, 15 | `NebulaCore.iOS = true` |
| 27, 28 | `NebulaCore.HTML = true` |
| >= 70 | `NebulaCore.Fusion = 3.0f` (Modern Consoles) |

**Sources**: [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:70-105]()

---

## Decryption and Key Generation

CCN files utilize a custom decryption scheme for protected chunks. The key is derived from application metadata.

### Key Components
The key is generated by concatenating `AppName`, `Copyright`, and `EditorFilename`. The order of concatenation depends on the build version:

*   **Build > 285**: `AppName` + `Copyright` + `EditorFilename`. [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:21-22]()
*   **Build <= 285**: `EditorFilename` + `AppName` + `Copyright`. [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:23-24]()

### Key Generation Flow
```mermaid
sequenceDiagram
    participant EF as EditorFilename Chunk
    participant EV as EngineVer Chunk
    participant D as Decryption.MakeKey
    
    EF->>EF: Read String Value
    EF->>D: MakeKey(AppName, Copyright, EditorFilename)
    Note over D: Initializes Decryption Table
    
    EV->>EV: Read Version
    alt Version mismatch and not overridden
        EV->>EV: Revert NebulaCore.Build to EngineVersion
        EV->>D: Regenerate Key (MakeKey)
    end
```
**Sources**: [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:14-28](), [Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs:29-39]()

### Decryption Logic (`DecodeMode3`)
Mode 3 chunks are transformed using the generated table before decompression. If the `ChunkID` is odd and the build is `> 285`, a XOR transformation is applied to the first byte:
`rawData[0] ^= (byte)((chunkId & 0xFF) ^ (chunkId >> 0x8))`.

**Sources**: [Nebula.Core/Memory/Decryption.cs:46-64]()

---

## Data Flow: From File to PackageData

The following diagram illustrates how the raw binary data is mapped to the `PackageData` object model through specific chunk classes.

```mermaid
flowchart LR
    subgraph "Binary Stream"
        B1["PAMU Header"]
        B2["Chunk 0x2229 (AppName)"]
        B3["Chunk 0x222E (EditorFilename)"]
        B4["Chunk 0x2245 (ExtendedHeader)"]
    end

    subgraph "Code Entities"
        CPD["CCNPackageData"]
        AN["AppName Chunk"]
        EF["EditorFilename Chunk"]
        EH["ExtendedHeader Chunk"]
        NC["NebulaCore (Static State)"]
    end

    B1 -->|Read| CPD
    B2 -->|ReadCCN| AN
    B3 -->|ReadCCN| EF
    B4 -->|ReadCCN| EH

    AN -->|Sets| CPD
    EF -->|Triggers| DK["Decryption.MakeKey"]
    EH -->|Sets| NC
    
    style CPD fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:8-82](), [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:14-28](), [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:66-114]()

---

