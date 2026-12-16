<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · page 11 Application Metadata Chunks · fetched 2026-11-16 -->

# Application Metadata Chunks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/About.cs](Nebula.Core/Data/Chunks/AppChunks/About.cs)
- [Nebula.Core/Data/Chunks/AppChunks/AppCodePage.cs](Nebula.Core/Data/Chunks/AppChunks/AppCodePage.cs)
- [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs](Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs)
- [Nebula.Core/Data/Chunks/AppChunks/AppName.cs](Nebula.Core/Data/Chunks/AppChunks/AppName.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Author.cs](Nebula.Core/Data/Chunks/AppChunks/Author.cs)
- [Nebula.Core/Data/Chunks/AppChunks/BinaryFiles.cs](Nebula.Core/Data/Chunks/AppChunks/BinaryFiles.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Copyright.cs](Nebula.Core/Data/Chunks/AppChunks/Copyright.cs)
- [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs](Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs)
- [Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs](Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs](Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Extension.cs](Nebula.Core/Data/Chunks/AppChunks/Extension.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs](Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtensionsPath.cs](Nebula.Core/Data/Chunks/AppChunks/ExtensionsPath.cs)
- [Nebula.Core/Data/Chunks/AppChunks/GlobalStrings.cs](Nebula.Core/Data/Chunks/AppChunks/GlobalStrings.cs)
- [Nebula.Core/Data/Chunks/AppChunks/HelpFile.cs](Nebula.Core/Data/Chunks/AppChunks/HelpFile.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Protection.cs](Nebula.Core/Data/Chunks/AppChunks/Protection.cs)
- [Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs](Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs)
- [Nebula.Core/Data/Chunks/AppChunks/TargetFilename.cs](Nebula.Core/Data/Chunks/AppChunks/TargetFilename.cs)
- [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs](Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs](Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs)
- [Nebula.Core/Data/Chunks/Chunk.cs](Nebula.Core/Data/Chunks/Chunk.cs)
- [Nebula.Core/Data/Chunks/ChunkList.cs](Nebula.Core/Data/Chunks/ChunkList.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameInstances.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameInstances.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/FrameItems.cs](Nebula.Core/Data/Chunks/ObjectChunks/FrameItems.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectShaders.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectShaders.cs)
- [Nebula.Core/Memory/Decryption.cs](Nebula.Core/Memory/Decryption.cs)

</details>



Application Metadata Chunks (AppChunks) are specialized data structures within the Clickteam Fusion 2.5 binary format that store global configuration, identity information, and environmental flags for an application. These chunks are processed early in the loading sequence as they often contain data required to initialize the decryption system or determine the target platform.

## Global Chunk Registry

The `ChunkList` class maintains a `ChunkJumpTable` which maps short-integers (Chunk IDs) to specific class types. This table is used by the `Chunk.InitChunk` factory method to instantiate the correct object during binary deserialization.

| Chunk ID | Class Type | Description |
| :--- | :--- | :--- |
| `0x2223` | `AppHeader` | Core dimensions, frame rate, and display flags. |
| `0x2245` | `ExtendedHeader` | Build type, platform detection, and D3D flags. |
| `0x224F` | `EngineVer` | Fusion versioning and Steam integration info. |
| `0x2234` | `Extensions` | Registry of MFX plugins used in the application. |
| `0x2232` | `GlobalValues` | Global numeric variables. |
| `0x2233` | `GlobalStrings` | Global string variables. |
| `0x2238` | `BinaryFiles` | Embedded external files. |

Sources: [Nebula.Core/Data/Chunks/ChunkList.cs:17-129](), [Nebula.Core/Data/Chunks/Chunk.cs:23-76]()

## Core Application Headers

### AppHeader (0x2223)
The `AppHeader` chunk defines the fundamental properties of the application window and runtime behavior. It utilizes several `BitDict` objects to manage flags for display, graphics, and runtime controls.

*   **Dimensions**: Stores `AppWidth` and `AppHeight` [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:106-107]().
*   **Performance**: Defines `FrameRate` (FPS) and `GraphicMode` (Color depth) [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:100-110]().
*   **Controls**: Contains `ControlType` and `ControlKeys` arrays for 4 players [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:113-123]().
*   **Flags**:
    *   `Flags`: Machine-independent speed, full-screen switching, and menu bar visibility [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:10-24]().
    *   `NewFlags`: V-Sync, Run when minimized, and visual theme settings [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:26-40]().

### ExtendedHeader (0x2245)
This chunk is critical for platform detection. The `BuildType` field is used to set global platform flags in `NebulaCore`.

*   **Platform Logic**:
    *   `BuildType` 0-2: Sets `NebulaCore.Windows = true` [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:72-76]().
    *   `BuildType` 12, 20, 34: Sets `NebulaCore.Android = true` [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:80-84]().
    *   `BuildType` 13-15: Sets `NebulaCore.iOS = true` [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:85-89]().
    *   `BuildType` >= 70: Detects modern consoles and potentially Fusion 3 [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:98-104]().
*   **Rendering**: Contains `CompressionFlags` and `ExtraFlags` for Direct3D and collision logic [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:40-53]().

Sources: [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:8-132](), [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:7-114]()

## Identity and Security

Metadata chunks such as `AppName`, `Author`, `Copyright`, and `EditorFilename` are not just for display; they are frequently used to generate the decryption key for protected chunks.

### Decryption Key Generation
The `EditorFilename` chunk triggers key generation. If the application is packed, the `Decryption.MakeKey` method combines `AppName`, `Copyright`, and `EditorFilename` to initialize the RC4-like `decodeBuffer` used in `TransformChunk`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Identity"]
        B["Security Key"]
        C["File Origin"]
    end

    subgraph "Code Entity Space"
        A --> AppName["AppName.cs"]
        A --> Copyright["Copyright.cs"]
        C --> EditorFilename["EditorFilename.cs"]
        
        AppName & Copyright & EditorFilename --> MakeKey["Decryption.MakeKey()"]
        MakeKey --> InitTable["Decryption.InitDecryptionTable()"]
        InitTable --> DecodeBuffer["decodeBuffer[256]"]
    end
```

Sources: [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:14-28](), [Nebula.Core/Memory/Decryption.cs:37-44](), [Nebula.Core/Memory/Decryption.cs:69-84]()

## Extension Registry

Fusion applications rely on external MFX plugins. The `Extensions` (0x2234) and `ExtensionsMini` (0x2228) chunks store the registry of these plugins.

*   **Extension Object**: Each plugin is represented by an `Extension` class containing its `Name`, `FileName`, `MagicNumber` (ID), and `Handle` [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:6-15]().
*   **Handle Mapping**: Chunks like `ObjectCommon` reference extensions via the `Handle` defined here [Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs:23-26]().
*   **Format Differences**: MFA format stores these with explicit Unicode flags, while CCN uses `Yuniversal` (auto-detecting encoding) [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:21-49]().

Sources: [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:6-65](), [Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs:5-28]()

## Global Variables and Strings

Global data is managed through pairs of chunks: one for the values and one for the names (banks).

*   **GlobalValues (0x2232)**: Stores an array of integers or floats.
*   **GlobalStrings (0x2233)**: Stores an array of strings. In MFA format, this chunk also reads associated names from `GlobalStringNames` [Nebula.Core/Data/Chunks/AppChunks/GlobalStrings.cs:27-37]().
*   **Name Banks**: `GlobalValueNames` (0x223C) and `GlobalStringNames` (0x223D) provide the labels seen in the Fusion editor.

Sources: [Nebula.Core/Data/Chunks/AppChunks/GlobalStrings.cs:5-55](), [Nebula.Core/Data/Chunks/ChunkList.cs:36-47]()

## Binary Assets and Files

### BinaryFiles (0x2238)
The `BinaryFiles` chunk acts as a container for embedded assets that are not images or sounds (e.g., configuration files, shaders, or data tables).
*   Each file is wrapped in a `BinaryFile` object.
*   The `ExeOnly` (0x2240) chunk indicates whether these files should only be extracted/used by the standalone executable [Nebula.Core/Data/Chunks/ChunkList.cs:42-50]().

### TrueTypeFontInfo (0x2258)
While fonts are stored in banks, the `TrueTypeFontInfo` chunk provides the metadata mapping for TTF assets. It maps file offsets to font names within the `TrueTypeFontBank` [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs:13-27]().

Sources: [Nebula.Core/Data/Chunks/AppChunks/BinaryFiles.cs:1-10](), [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs:5-43]()

## Metadata Flow Diagram

The following diagram illustrates how application metadata drives the global state of the decompiler.

```mermaid
flowchart TD
    subgraph "Binary Stream"
        CH["Chunk.InitChunk"]
    end

    subgraph "App Metadata Chunks"
        AH["AppHeader (0x2223)"]
        EH["ExtendedHeader (0x2245)"]
        EV["EngineVer (0x224F)"]
        EF["EditorFilename (0x222E)"]
    end

    subgraph "NebulaCore Global State"
        WIN["NebulaCore.Windows"]
        AND["NebulaCore.Android"]
        BLD["NebulaCore.Build"]
        KEY["Decryption.DecryptionKey"]
    end

    CH --> AH & EH & EV & EF
    
    EH -- "BuildType" --> WIN
    EH -- "BuildType" --> AND
    EV -- "EngineVersion" --> BLD
    EF -- "AppName + Copyright" --> KEY
    
    style WIN stroke-dasharray: 5 5
    style AND stroke-dasharray: 5 5
```

Sources: [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:66-105](), [Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs:23-42](), [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:14-28]()

---

