<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · page 4 Package Formats · fetched 2026-11-16 -->

# Package Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs](Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs)
- [Nebula.Core/Data/Chunks/Chunk.cs](Nebula.Core/Data/Chunks/Chunk.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs)
- [Nebula.Core/Data/PackageData.cs](Nebula.Core/Data/PackageData.cs)
- [Nebula.Core/Data/PackageReaders/CCNPackageData.cs](Nebula.Core/Data/PackageReaders/CCNPackageData.cs)
- [Nebula.Core/Data/PackageReaders/KNPPackageData.cs](Nebula.Core/Data/PackageReaders/KNPPackageData.cs)
- [Nebula.Core/Data/PackageReaders/MFAPackageData.cs](Nebula.Core/Data/PackageReaders/MFAPackageData.cs)
- [Nebula.Core/Utilities/Parameters.cs](Nebula.Core/Utilities/Parameters.cs)

</details>



This document provides a high-level overview of the supported package formats in NebulaFD. NebulaFD is designed to handle multiple iterations of Clickteam engine files, ranging from legacy Klik & Play titles to modern Clickteam Fusion 2.5+ projects. The system distinguishes between **chunk-based** formats (used in compiled runtimes) and **bank-based** formats (used in editor source files).

For detailed information about specific formats, see the following child pages:
- [CTF25 CCN Format](#4.1) — Compiled applications and executables.
- [CTF25 MFA Format](#4.2) — Project source files (Edit-time).
- [Other Package Formats](#4.3) — Legacy KNP (.gam/.img), ANM, and AGMI formats.

---

## Format Overview

NebulaFD identifies formats primarily through header signatures and internal structure. All format readers populate a common `PackageData` base class to ensure compatibility with the tool pipeline.

| Format | Header Signature | Structure Type | Primary Use Case |
|--------|-----------------|----------------|------------------|
| **CTF25.CCN** | `PAMU` / `PAME` | Chunk-based | Compiled applications, executables |
| **CTF25.MFA** | `MFU2` | Bank-based | Project source files (.mfa) |
| **KNP** | `GAM` | Offset-based | Klik & Play / Games Factory 1.x |

**Sources:** [Nebula.Core/Data/PackageData.cs:24-29](), [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:16-17](), [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:30-33](), [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:42-42]()

---

## PackageData Base Class

All format readers (implementations of `PackageData`) are responsible for populating a standardized set of asset banks and application metadata. This abstraction allows tools like the `AssetDumper` to function regardless of the source file format.

```csharp
public abstract class PackageData
{
    public AppHeader AppHeader = new();                 // 0x2223
    public ImageBank ImageBank = new();                 // 0x6666
    public SoundBank SoundBank = new();                 // 0x6668
    public List<Frame> Frames = new();                  // 0x3333
    public abstract void Read(ByteReader reader);
}
```

**Sources:** [Nebula.Core/Data/PackageData.cs:19-74]()

---

## Architectural Comparison

The codebase handles two fundamentally different ways of organizing binary data:

### 1. Chunk-Based Architecture (CCN)
Used by the `CCNPackageData` reader. This format consists of a stream of self-describing blocks. Each block has a `ChunkID`, a `Size`, and a `Flag` (indicating encryption or compression). The parser uses a `ChunkJumpTable` to instantiate the correct class for each ID.

```mermaid
graph TD
    subgraph CCN_Parsing ["CCN Chunk Streaming"]
        CCN_Start["Read Header (PAMU)"]
        CCN_Loop["While HasMemory(8)"]
        CCN_Init["Chunk.InitChunk(reader)"]
        CCN_Decrypt["Decryption.TransformChunk()"]
        CCN_Route["ChunkJumpTable(ID)"]
        CCN_Read["chunk.ReadCCN()"]
        
        CCN_Start --> CCN_Loop
        CCN_Loop --> CCN_Init
        CCN_Init --> CCN_Decrypt
        CCN_Decrypt --> CCN_Route
        CCN_Route --> CCN_Read
        CCN_Read --> CCN_Loop
    end
```
**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:52-79](), [Nebula.Core/Data/Chunks/Chunk.cs:23-76]()

### 2. Bank-Based Architecture (MFA)
Used by the `MFAPackageData` reader. Unlike CCN, the MFA format is sequential and deterministic. It reads specific "Banks" (Images, Sounds, Fonts) in a hardcoded order before reaching frame and object data.

```mermaid
graph TD
    subgraph MFA_Parsing ["MFA Sequential Banks"]
        MFA_Start["Read Header (MFU2)"]
        MFA_Fonts["FontBank.ReadMFA()"]
        MFA_Sounds["SoundBank.ReadMFA()"]
        MFA_Icons["IconBank.ReadMFA()"]
        MFA_Images["ImageBank.ReadMFA()"]
        MFA_Frames["Frame.ReadMFA() loop"]
        
        MFA_Start --> MFA_Fonts
        MFA_Fonts --> MFA_Sounds
        MFA_Sounds --> MFA_Icons
        MFA_Icons --> MFA_Images
        MFA_Images --> MFA_Frames
    end
```
**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:27-142]()

---

## Format Detection Logic

The system detects the appropriate reader by inspecting the first few bytes of the stream and checking for nested containers (like Windows EXEs or Packed archives).

| Signature | Detection Result | Logic |
|-----------|------------------|-------|
| `MZ` | Executable | Calls `SkipEXEHeader()` to find embedded data. |
| `wwww` | Packed Data | Calls `SkipPackData()` to reach the inner CCN. |
| `PAMU` | CCN (Unicode) | Sets `NebulaCore._yunicode = true`. |
| `PAME` | CCN (Non-Unicode)| Sets `NebulaCore._yunicode = false`. |
| `MFU2` | MFA Project | Sets `NebulaCore.MFA = true`. |

**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:43-46](), [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:30-32]()

---

## Configuration & Overrides

The parsing behavior for all formats can be modified via `config.json`, which is managed by the `Parameters` class. This allows developers to skip heavy assets or force specific encoding modes during research.

| Parameter | Code Symbol | Purpose |
|-----------|-------------|---------|
| `ignore_images` | `DontIncludeImages` | Skips image bank parsing to save memory. |
| `force_unicode` | `ForceUnicode` | Overrides header detection for text encoding. |
| `override_runtime_version` | `OverrideRuntimeVersion` | Forces a specific build number for conditional logic. |
| `dump_all_chunks` | `DumpAllChunks` | Saves every raw chunk to disk for hex analysis. |

**Sources:** [Nebula.Core/Utilities/Parameters.cs:8-43](), [Nebula.Core/Data/Chunks/Chunk.cs:62-68]()

---

## Legacy and Other Formats

NebulaFD also provides limited support for legacy formats through the `KNPPackageData` reader. This reader handles multi-file games (e.g., `.gam` + `.img` + `.snd`) by sequentially loading each component into the standard `PackageData` banks.

- **KNP (.gam)**: Contains application metadata and frame structures.
- **KNP (.img)**: Contains the image bank with legacy RLE compression.
- **AGMI**: Temporary internal format headers encountered during certain unpacking phases.

**Sources:** [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:26-35](), [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:59-59]()

---

