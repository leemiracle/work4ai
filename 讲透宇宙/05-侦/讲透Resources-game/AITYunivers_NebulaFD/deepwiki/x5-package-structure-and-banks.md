<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · extra page Package Structure and Banks · fetched 2026-11-16 -->

# Package Structure and Banks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAFrameChunks/MFAFolders.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAFrameChunks/MFAFolders.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAFrameChunks/MFAFrameChunkList.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAFrameChunks/MFAFrameChunkList.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs)
- [Nebula.Core/Data/PackageData.cs](Nebula.Core/Data/PackageData.cs)
- [Nebula.Core/Data/PackageReaders/KNPPackageData.cs](Nebula.Core/Data/PackageReaders/KNPPackageData.cs)
- [Nebula.Core/Data/PackageReaders/MFAPackageData.cs](Nebula.Core/Data/PackageReaders/MFAPackageData.cs)

</details>



## Purpose and Scope

This document describes the structure of the MFA (Multimedia Fusion Archive) package format, identified by the `MFU2` header signature. It covers header validation, sequential parsing order, bank types, and metadata fields. The MFA format uses a bank-based architecture where data is organized into sequential, typed sections that are read in a predefined order.

For information about the CCN chunk-based format, see [4.1.1 Package Structure and Parsing](). For detailed frame item structure within the `FrameBank`, see [4.2.2 Frame Items](). For image processing details, see [6. Image Processing]().

---

## Format Overview

The MFA format differs architecturally from CCN's chunk-based approach. Instead of reading a stream of self-describing chunks, the MFA parser follows a fixed sequential structure where specific banks are read in a predetermined order.

| Characteristic | MFA Format |
|----------------|------------|
| **Magic Header** | `MFU2` (4 ASCII bytes) |
| **Architecture** | Sequential bank-based + MFA-specific chunks |
| **Encoding** | Unicode strings (UTF-16) |
| **Structure** | Fixed parsing order |
| **Primary Implementation** | `MFAPackageData.cs` |

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:17-32](), [Nebula.Core/Data/PackageData.cs:19-74]()

---

## Header Validation

### MFU2 Header Structure

The MFA package begins with a fixed header that identifies the format and version. The `MFAPackageData.Read` method performs format detection by examining the first 4 bytes:

[Nebula.Core/Data/PackageReaders/MFAPackageData.cs:30-31]()

If the header is `MFU2`, the system enables `NebulaCore._yunicode` and sets the `NebulaCore.MFA` flag to true:

[Nebula.Core/Data/PackageReaders/MFAPackageData.cs:31-32]()

```
Offset | Size | Type   | Field
-------|------|--------|------------------
0x00   | 4    | ASCII  | Magic ("MFU2")
0x04   | 2    | UShort | RuntimeVersion
0x06   | 2    | UShort | RuntimeSubversion
0x08   | 4    | Int32  | ProductVersion
0x0C   | 4    | Int32  | ProductBuild
```

Version information is read immediately after header validation:

[Nebula.Core/Data/PackageReaders/MFAPackageData.cs:35-41]()

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:30-41]()

---

## Metadata Section

Following the header, the parser reads metadata containing application-level information. Unlike CCN, MFA strings are typically read using `ReadAutoYuniversal()`.

### Primary Metadata

```csharp
AppName = reader.ReadAutoYuniversal();
reader.ReadAutoYuniversal(); // Unknown/Skipped
EditorFilename = reader.ReadAutoYuniversal();
int stampLength = reader.ReadInt();
byte[] stamp = reader.ReadBytes(stampLength);
```

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:43-48]()

### Extended Metadata and App Properties

After the initial asset banks are processed, the parser returns to read extended metadata fields:

| Field | Type | Transformation |
|-------|------|----------------|
| `Author` | String | `ReadAutoYuniversal()` |
| `Copyright` | String | `ReadAutoYuniversal()` |
| `AppWidth` | Int32 | Cast to Short |
| `AppHeight` | Int32 | Cast to Short |
| `InitScore` | Int32 | `(val + 1) * -1` |
| `InitLives` | Int32 | `(val + 1) * -1` |

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:65-81]()

---

## Sequential Bank Structure

### Bank Parsing Order

The MFA format requires banks to be read in a strict sequence. Each bank is identified by a 4-byte ASCII marker (e.g., `ATNF`, `APMS`) which is usually skipped before calling the bank's `ReadMFA` method.

```mermaid
graph TD
    Start["MFAPackageData.Read(reader)"]
    Header["Read MFU2 Header<br/>runtimeVersion, ProductBuild"]
    Meta1["Read Metadata<br/>appName, editorFilename, stamp"]
    
    FontBank["ATNF: FontBank.ReadMFA(reader)"]
    SoundBank["APMS: SoundBank.ReadMFA(reader)"]
    MusicBank["ASUM: MusicBank.ReadMFA(reader)"]
    IconBank["AGMI: IconBank.ReadMFA(reader)"]
    ImageBank["AGMI: ImageBank.ReadMFA(reader)"]
    
    Meta2["Read Extended Metadata<br/>Author, Copyright, AppHeader,<br/>TargetFilename, About"]
    
    BinaryFileBank["BinaryFiles.ReadMFA(reader)"]
    
    Controls["Read Control Type/Keys"]
    MenuBar["MenuBar.ReadMFA(reader)"]
    Globals["GlobalValues.ReadMFA<br/>GlobalStrings.ReadMFA<br/>GlobalEvents.ReadMFA"]
    
    Qualifiers["Qualifiers.ReadMFA(reader)"]
    Extensions["Extensions.ReadMFA(reader)"]
    Frames["Read FrameOffsets<br/>Frame.ReadMFA(reader) loop"]
    
    MFAChunks["MFA Object Chunk Loop<br/>Chunk.InitMFAChunk(reader)"]
    End["FinishParsing()"]
    
    Start --> Header --> Meta1
    Meta1 --> FontBank --> SoundBank --> MusicBank --> IconBank --> ImageBank
    ImageBank --> Meta2 --> BinaryFileBank --> Controls --> MenuBar --> Globals
    Globals --> Qualifiers --> Extensions --> Frames --> MFAChunks --> End
```

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:50-156]()

### Bank Implementation Details

- **FontBank (`ATNF`)**: Reads font definitions. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:50-51]()
- **SoundBank (`APMS`)**: Reads sound samples. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:53-54]()
- **MusicBank (`ASUM`)**: Reads music tracks. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:56-57]()
- **IconBank (`AGMI`)**: Stores application-level icons. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:59-60]()
- **ImageBank (`AGMI`)**: Stores the main image assets for objects. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:62-63]()
- **BinaryFileBank**: Reads embedded binary data. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:88]()

---

## Frame Bank and Offsets

Unlike CCN where frames are chunks, MFA uses a lookup table of offsets. The parser reads an array of integers, then seeks to each offset to parse the `Frame` object.

[Nebula.Core/Data/PackageReaders/MFAPackageData.cs:128-142]()

1. Read `FrameOffsets` count and array.
2. Store `returnOffset` to resume parsing after the frame loop.
3. For each offset:
    - `reader.Seek(offset)`
    - `frame.ReadMFA(reader)`
4. `reader.Seek(returnOffset)` to continue to MFA chunks.

---

## MFA-Specific Chunks

After the banks and frames are processed, the MFA format uses a chunk-based tail for additional metadata. These are initialized via `Chunk.InitMFAChunk(reader)`.

[Nebula.Core/Data/PackageReaders/MFAPackageData.cs:144-154]()

### Key MFA Chunks

| Chunk Class | ID | Purpose |
|-------------|----|---------|
| `MFAAppIcon` | `0x009A` | Maps IconBank handles to specific resolutions (16, 32, 64, 128, 256). |
| `MFAExtraFlags` | - | Stores additional application flags. |
| `MFAModulePath` | - | Path to the runtime modules. |
| `Last` | `0x0000` | Terminates the MFA chunk loop. |

**Sources:** [Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs:10-14](), [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:152-153]()

---

## Code Entity Mapping

This diagram bridges the MFA data structures to their implementation classes.

```mermaid
classDiagram
    class MFAPackageData {
        +ImageBank IconBank
        +FrameEvents GlobalEvents
        +MFAQualifiers Qualifiers
        +int[] FrameOffsets
        +Read(ByteReader reader)
        +FinishParsing()
    }
    class PackageData {
        <<Abstract>>
        +ImageBank ImageBank
        +SoundBank SoundBank
        +AppHeader AppHeader
        +List~Frame~ Frames
    }
    class MFAAppIcon {
        +uint[] IconHandles
        +ReadMFA(reader)
    }
    class MFAExtensionObject {
        +string Name
        +string FileName
        +byte[] Data
        +ReadMFA(reader)
    }

    MFAPackageData --|> PackageData
    MFAPackageData ..> MFAAppIcon : parses in loop
    MFAPackageData ..> MFAExtensionObject : mapped in FinishParsing
```

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:17-25](), [Nebula.Core/Data/PackageData.cs:19-72](), [Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs:6-14](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:5-20]()

---

