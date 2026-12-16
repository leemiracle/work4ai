<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · page 12 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs](Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs](Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayer.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayer.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs)
- [Nebula.Core/Data/PackageReaders/CCNPackageData.cs](Nebula.Core/Data/PackageReaders/CCNPackageData.cs)
- [Nebula.Core/Memory/BitDict.cs](Nebula.Core/Memory/BitDict.cs)
- [Nebula.Core/Memory/ByteReader.cs](Nebula.Core/Memory/ByteReader.cs)
- [Nebula.Core/NebulaCore.cs](Nebula.Core/NebulaCore.cs)
- [Nebula.Core/Utilities/Enums.cs](Nebula.Core/Utilities/Enums.cs)
- [Nebula.Core/Utilities/ImageTranslatorCPU.cs](Nebula.Core/Utilities/ImageTranslatorCPU.cs)
- [Nebula.Core/Utilities/ImageTranslatorGPU.cs](Nebula.Core/Utilities/ImageTranslatorGPU.cs)
- [Nebula.Core/Utilities/Parameters.cs](Nebula.Core/Utilities/Parameters.cs)
- [README.md](README.md)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used within the NebulaFD project. It bridges the gap between Clickteam Fusion 2.5 technical jargon and the internal C# abstractions used to decompile and translate these formats.

## Domain Terms & Jargon

### Clickteam Fusion Specifics
*   **CCN**: The compiled distribution format for Clickteam Fusion applications. It is a chunk-based binary format used by the runtime [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:8-9]().
*   **MFA**: The source project format for Clickteam Fusion. Unlike CCN, it uses a sequential "bank" system for assets [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:121-122]().
*   **Chunk**: The fundamental unit of data in a CCN file. Each chunk has an ID and a data payload [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:54-55]().
*   **Bank**: A collection of specific asset types (Images, Sounds, Fonts) used primarily in MFA files to allow global referencing by handle [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:1-10]().
*   **Handle**: A unique numerical identifier (often `uint` or `ushort`) used to reference an asset within a bank [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:8-9]().
*   **Qualifier**: A grouping mechanism for objects, allowing events to target multiple object types simultaneously [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:65-78]().

### NebulaFD Abstractions
*   **BitDict**: A utility class used to manage bitwise flags as a dictionary-like interface, mapping bit positions to human-readable names [Nebula.Core/Memory/BitDict.cs:1-10]().
*   **ByteReader / ByteWriter**: Extended binary I/O classes that handle Fusion-specific logic like Yunicode strings and platform-dependent double precision [Nebula.Core/Memory/ByteReader.cs:7-12]().
*   **Yunicode**: A portmanteau of "Yunivers" and "Unicode." It refers to Nebula's internal handling of Fusion's 16-bit character encoding, which varies based on the `_yunicode` flag in the global state [Nebula.Core/NebulaCore.cs:54-55]().

---

## Core Data Mapping
The following diagram illustrates how natural language domain concepts map to specific classes and data structures within the `Nebula.Core` namespace.

### Concept to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Compiled Game"]
        B["Source Project"]
        C["Game Asset"]
        D["Logic Unit"]
    end

    subgraph "Code Entity Space"
        A --- E["CCNPackageData"]
        B --- F["MFAPackageData"]
        C --- G["Chunk"]
        C --- H["Sound"]
        C --- I["Image"]
        D --- J["Action"]
        D --- K["Condition"]
    end

    E -- "inherits" --> L["PackageData"]
    G -- "base class for" --> H
    G -- "base class for" --> I
    J -- "inherits" --> M["ACEventBase"]
    K -- "inherits" --> M
```
**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:8-9](), [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:6-7](), [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:10-11](), [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:8-9]().

---

## Binary Format Terminology

| Term | Implementation | Description |
| :--- | :--- | :--- |
| **Graphic Mode** | `Image.GraphicMode` | Defines the pixel format (e.g., Mode 4 is 24-bit + Alpha, Mode 8 is 32-bit 2.5+) [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:13-27](). |
| **RLE / RLET** | `Image.Flags` | Run-Length Encoding types used for image compression. RLET includes transparency [Nebula.Core/Utilities/ImageTranslatorCPU.cs:56-57](). |
| **Action Point** | `Image.ActionPointX/Y` | The coordinates where projectiles or other objects are spawned relative to the image [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:37-38](). |
| **Hotspot** | `Image.HotspotX/Y` | The rotation and placement pivot point of an image [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:35-36](). |
| **Chunk ID** | `Chunk.ChunkID` | A 16-bit identifier used to route binary data to the correct parser class [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:55-57](). |

---

## Global State Identifiers
The `NebulaCore` static class maintains the environment state which dictates how parsers behave.

| Flag | Code Reference | Effect |
| :--- | :--- | :--- |
| **Fusion** | `NebulaCore.Fusion` | A float (e.g., 1.5, 2.0, 2.5) that changes structure offsets [Nebula.Core/NebulaCore.cs:23](). |
| **Build** | `NebulaCore.Build` | The specific Clickteam build number (e.g., 280, 296) [Nebula.Core/NebulaCore.cs:53](). |
| **Platform** | `NebulaCore.Windows`, `Android`, etc. | Booleans that toggle platform-specific logic like Android Mode 0 images [Nebula.Core/NebulaCore.cs:28-33](). |
| **Seeded** | `NebulaCore.Seeded` | Indicates if the application uses a custom encryption seed [Nebula.Core/NebulaCore.cs:25](). |

### Global State Flow
```mermaid
flowchart LR
    "CCNPackageData.Read" -- "Sets" --> "NebulaCore.Build"
    "CCNPackageData.Read" -- "Sets" --> "NebulaCore.Fusion"
    "CCNPackageData.Read" -- "Sets" --> "NebulaCore.Yunicode"
    
    subgraph "Conditional Parsing"
        "NebulaCore.Fusion" -- "1.5f" --> "Action.ReadCCN (Short ObjectType)"
        "NebulaCore.Fusion" -- "2.5f" --> "Action.ReadCCN (Int ObjectType)"
        "NebulaCore.Android" -- "True" --> "Sound.ReadCCN (Handle Mapping)"
    end
```
**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:23-47](), [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:19-28](), [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:33-35](), [Nebula.Core/NebulaCore.cs:23-33]().

---

## Image Translation Terms
*   **Stride**: The width of a single row of pixels in bytes, including padding [Nebula.Core/Utilities/ImageTranslatorCPU.cs:50]().
*   **Padding**: Extra bytes added to the end of pixel rows to align data to specific boundaries (usually 2 or 4 bytes) [Nebula.Core/Utilities/ImageTranslatorCPU.cs:9-37]().
*   **Alpha Mask**: A separate 8-bit grayscale channel stored after the color data in certain graphic modes [Nebula.Core/Utilities/ImageTranslatorCPU.cs:124-126]().
*   **LZX Decompression**: A compression algorithm used in later Fusion 2.5 builds, handled by `Decompressor.DecompressBlock` [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:111-112]().

**Sources:**
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs]()
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs]()
- [Nebula.Core/Data/PackageReaders/CCNPackageData.cs]()
- [Nebula.Core/Utilities/Parameters.cs]()
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs]()
- [Nebula.Core/Memory/ByteReader.cs]()
- [Nebula.Core/Utilities/ImageTranslatorCPU.cs]()
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs]()
- [Nebula.Core/NebulaCore.cs]()
- [Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs]()