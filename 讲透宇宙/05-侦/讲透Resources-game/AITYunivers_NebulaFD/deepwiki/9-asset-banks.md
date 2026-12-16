<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · page 9 Asset Banks · fetched 2026-11-16 -->

# Asset Banks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs](Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageOffsets.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs](Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs](Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundOffsets.cs)

</details>



Asset Banks are centralized repositories within `PackageData` that store all shared multimedia and data resources used by a Clickteam Fusion application. Unlike object-specific data, these assets are stored in global banks and referenced by unique handles (IDs) throughout the frames and events.

## Overview of Bank Types

The `PackageData` class serves as the primary container for these banks. During the `ReadCCN` process, the system populates these structures to be later used by tools like the `MFAParser` or `AssetDumper`.

| Bank Class | Purpose | Data Managed |
| :--- | :--- | :--- |
| `ImageBank` | Visual assets | Bitmaps, Hotspots, Transparency, Graphic Modes |
| `SoundBank` | Audio assets | WAV/RIFF samples, ADPCM data, external references |
| `MusicBank` | Background music | MIDI or MOD files |
| `FontBank` | Text styling | Font faces, sizes, and attributes |
| `TrueTypeFontBank` | Embedded fonts | TTF files extracted from mobile packages |
| `ShaderBank` | Visual effects | HLSL/XML shader definitions and parameters |
| `BinaryFiles` | Embedded data | Raw binary files included in the application |
| `PackData` | Compressed storage | Generic data chunks used in older or specific formats |

### Data Association Logic

The relationship between raw binary chunks and high-level bank objects is managed via "Offset" chunks. In Fusion 1.5 or specific mobile formats, the bank data is often separate from the lookup table.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Asset Reference"] -- "referenced by" --> B["Unique Handle"]
        B -- "looked up in" --> C["Global Bank"]
    end

    subgraph "Code Entity Space"
        C1["PackageData"] -- "contains" --> C2["ImageBank"]
        C1 -- "contains" --> C3["SoundBank"]
        C1 -- "contains" --> C4["FontBank"]
        
        D1["ImageOffsets"] -- "points to" --> C2
        D2["SoundOffsets"] -- "points to" --> C3
        D3["FontOffsets"] -- "points to" --> C4
        
        E1["ChunkID: 0x5555"] --> D1
        E2["ChunkID: 0x5557"] --> D2
        E3["ChunkID: 0x5556"] --> D3
    end
    
    A --> E1
```
**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/ImageOffsets.cs:12-27](), [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundOffsets.cs:12-27](), [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs:12-27]()

---

## Audio and Font Banks
These banks handle the storage and reconstruction of media. `SoundBank` is particularly complex as it must handle platform-specific formats (Android, iOS, Flash) and reconstruct valid RIFF/WAVE headers from raw sample data.

*   **SoundBank**: Manages `Sound` chunks and maintains a dictionary of `ExternalFiles` for mobile deployments [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs:9-13]().
*   **FontBank**: Stores `Font` definitions. In mobile formats (Android/iOS), fonts are typically uncompressed, whereas desktop versions use compression [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs:28-32]().
*   **TrueTypeFontBank**: Specifically for embedded `.ttf` files found in APK or IPA packages.

For details, see [Audio and Font Banks](#9.1).

---

## Shader Banks
The `ShaderBank` (Chunk ID `0x2243`) stores visual effect definitions used for ink effects and transitions. Modern Fusion 2.5+ applications on Windows utilize an offset-based lookup for shaders [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:15-39]().

*   **MFAShaderLookup**: A list used during MFA reconstruction to map internal handles back to named shader files [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:11]().
*   **DX9ShaderBank**: A fallback bank for DirectX 9 specific shader storage, accessed via the `ShaderBank` indexer if the primary bank does not contain the requested handle [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:69-91]().

For details, see [Shader Banks](#9.2).

---

## Binary and Pack Data
Applications can embed raw files (e.g., CSV, JSON, or custom binary data) that are stored in the `BinaryFiles` bank. These are often referenced by extensions or the "Binary Data" tab in the Fusion editor.

```mermaid
graph LR
    subgraph "Nebula.Core Data Structures"
        PD["PackageData"]
        BF["BinaryFiles Bank"]
        PK["PackData Bank"]
    end

    subgraph "File Operations"
        RD["ReadCCN()"]
        WD["AssetDumper.BinaryFileDumper"]
    end

    PD --> BF
    PD --> PK
    RD -- "populates" --> BF
    WD -- "extracts from" --> BF
```

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:41](), [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs:23](), [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs:19]()

---

