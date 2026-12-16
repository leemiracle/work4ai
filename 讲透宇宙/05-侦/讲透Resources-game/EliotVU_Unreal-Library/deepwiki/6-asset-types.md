<!-- source: DeepWiki mcp.deepwiki.com · repo EliotVU/Unreal-Library · page 6 Asset Types · fetched 2026-11-16 -->

# Asset Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Classes/UEnumDecompiler.cs](src/Core/Classes/UEnumDecompiler.cs)
- [src/Core/Classes/UMetaData.cs](src/Core/Classes/UMetaData.cs)
- [src/Core/Classes/UTextBufferDecompiler.cs](src/Core/Classes/UTextBufferDecompiler.cs)
- [src/Core/Tables/UImportTableItem.cs](src/Core/Tables/UImportTableItem.cs)
- [src/Core/Tables/UNameTableItem.cs](src/Core/Tables/UNameTableItem.cs)
- [src/Core/Tables/UObjectTableItem.cs](src/Core/Tables/UObjectTableItem.cs)
- [src/Core/Tables/UTableItem.cs](src/Core/Tables/UTableItem.cs)
- [src/Core/Types/UArray.cs](src/Core/Types/UArray.cs)
- [src/Core/Types/UName.cs](src/Core/Types/UName.cs)
- [src/Engine/Classes/UFont.cs](src/Engine/Classes/UFont.cs)
- [src/Engine/Classes/USound.cs](src/Engine/Classes/USound.cs)
- [src/Engine/Classes/UTexture.cs](src/Engine/Classes/UTexture.cs)
- [src/Engine/Classes/UTexture2D.cs](src/Engine/Classes/UTexture2D.cs)
- [src/Engine/Classes/UTexture2DComposite.cs](src/Engine/Classes/UTexture2DComposite.cs)
- [src/Engine/Classes/UTexture3D.cs](src/Engine/Classes/UTexture3D.cs)
- [src/Engine/Classes/UTextureCube.cs](src/Engine/Classes/UTextureCube.cs)
- [src/Engine/Classes/UTextureRenderTarget2D.cs](src/Engine/Classes/UTextureRenderTarget2D.cs)
- [src/Engine/Classes/UTextureRenderTargetCube.cs](src/Engine/Classes/UTextureRenderTargetCube.cs)

</details>



## Purpose and Scope

This document describes how UELib handles non-code Unreal Engine assets such as textures, sounds, and fonts. These asset types inherit from `UObject` but focus on bulk data management and resource serialization rather than executable code. For information about code-based objects like classes and functions, see [Object Model and Hierarchy](#2.2). For details on how binary data is read from packages, see [Stream System](#3.1).

---

## Overview

UELib provides specialized classes for deserializing common Unreal Engine asset types stored in package files. Unlike code objects (`UClass`, `UFunction`, etc.), asset objects primarily manage binary resource data (textures, audio, fonts) rather than executable bytecode. The library supports three major asset categories:

| Asset Category | Primary Classes | Supported Generations | Export Capability |
|----------------|----------------|----------------------|-------------------|
| Textures | `UTexture`, `UTexture2D`, `UTexture3D`, `UTextureCube` | UE1, UE2, UE2.5, UE3 | Limited |
| Audio | `USound`, `UMusic` | UE1, UE2, UE2.5 | Yes (via `IUnrealExportable`) |
| Fonts | `UFont`, `UMultiFont` | UE1, UE2, UE2.5, UE3 | No |

All asset types inherit from `UObject` and utilize the `UBulkData<T>` structure for efficient bulk data storage. Asset classes are registered using the `[UnrealRegisterClass]` attribute and may restrict support to specific engine generations via `[BuildGeneration]` attributes.

**Sources:** [src/Engine/Classes/USound.cs:8-14](), [src/Engine/Classes/UFont.cs:8-10](), [src/Engine/Classes/UTexture.cs:8-10]()

---

## Asset Type Hierarchy

The following diagram illustrates the inheritance relationships between asset classes and their relationship to the core `UObject` type:

```mermaid
graph TB
    UObject["UObject<br/>(Core base class)"]
    
    subgraph "Texture Hierarchy"
        UBitmapMaterial["UBitmapMaterial"]
        UTexture["UTexture<br/>(Base texture)"]
        UTexture2D["UTexture2D<br/>(2D textures)"]
        UTexture3D["UTexture3D<br/>(3D/volume textures)"]
        UTextureCube["UTextureCube<br/>(Cubemap textures)"]
        UTexture2DComposite["UTexture2DComposite<br/>(Composite textures)"]
        UTextureRenderTarget2D["UTextureRenderTarget2D<br/>(Render targets)"]
        UTextureRenderTargetCube["UTextureRenderTargetCube<br/>(Cubemap render targets)"]
    end
    
    subgraph "Audio Hierarchy"
        USound["USound<br/>(Audio assets)"]
        UMusic["UMusic<br/>(Music assets)"]
    end
    
    subgraph "Font Hierarchy"
        UFont["UFont<br/>(Font assets)"]
    end
    
    UObject --> UBitmapMaterial
    UObject --> USound
    UObject --> UFont
    
    UBitmapMaterial --> UTexture
    
    UTexture --> UTexture2D
    UTexture --> UTexture3D
    UTexture --> UTextureCube
    UTexture --> UTexture2DComposite
    UTexture --> UTextureRenderTarget2D
    UTexture --> UTextureRenderTargetCube
    
    USound --> UMusic
```

**Sources:** [src/Engine/Classes/UTexture.cs:10](), [src/Engine/Classes/UTexture2D.cs:12](), [src/Engine/Classes/USound.cs:13-275](), [src/Engine/Classes/UFont.cs:10]()

---

## Texture Assets

### Base Texture Class: UTexture

`UTexture` serves as the base class for all texture types in UELib. It inherits from `UBitmapMaterial` and provides version-dependent serialization logic that differs significantly between UE1/UE2 and UE3 generations.

#### Serialization Differences by Generation

**UE1/UE2/UE2.5 (Version < 600):**
- Uses `UArray<LegacyMipMap>` for mipmap storage [src/Engine/Classes/UTexture.cs:15]()
- Each mipmap contains inline `UBulkData<byte>` and dimension data (`USize`, `VSize`, `UBits`, `VBits`) [src/Engine/Classes/UTexture.cs:118-143]()
- Optional compressed mipmap data if `bHasComp` property is true [src/Engine/Classes/UTexture.cs:46-58]()

**UE3 (Version >= 600):**
- Replaced mipmap storage with `UBulkData<byte> SourceArt` [src/Engine/Classes/UTexture.cs:18]()
- Source art contains uncompressed texture data for editor use
- Actual texture data moved to subclasses like `UTexture2D`

**Game-Specific Variations:**
- **Borderlands 2/Battleborn:** Skip `SourceArt` deserialization for non-`UTexture2D` types [src/Engine/Classes/UTexture.cs:27-34]()
- **Battleborn (LicenseeVersion >= 47):** Use custom `UTextureBaseGBX` serialization path with specialized mipmap arrays [src/Engine/Classes/UTexture.cs:64-116]()

```mermaid
graph LR
    UTexture["UTexture.Deserialize()"]
    
    CheckVersion{"Version >= UE3?"}
    
    subgraph "UE3 Path"
        ReadSourceArt["Read SourceArt<br/>(UBulkData)"]
        CheckGame{"Borderlands/<br/>Battleborn?"}
        SkipSourceArt["Skip SourceArt<br/>(game-specific)"]
    end
    
    subgraph "UE1/UE2 Path"
        CheckCompMips{"bHasComp?"}
        ReadOldMips["Read CompMips<br/>(legacy)"]
        ReadMips["Read Mips array<br/>(LegacyMipMap[])"]
    end
    
    UTexture --> CheckVersion
    CheckVersion -->|Yes| ReadSourceArt
    CheckVersion -->|No| CheckCompMips
    
    ReadSourceArt --> CheckGame
    CheckGame -->|Yes| SkipSourceArt
    CheckGame -->|No| Done["Done"]
    
    CheckCompMips -->|Yes| ReadOldMips
    CheckCompMips -->|No| ReadMips
    ReadOldMips --> ReadMips
    ReadMips --> Done
    SkipSourceArt --> Done
```

**Sources:** [src/Engine/Classes/UTexture.cs:20-62]()

---

### UTexture2D: 2D Textures

`UTexture2D` is the most common texture type, representing standard 2D images used for materials, UI, and sprites. It is only registered for UE3 builds via `[BuildGeneration(BuildGeneration.UE3)]` [src/Engine/Classes/UTexture2D.cs:11]().

#### Key Members

| Member | Type | Purpose | Version Requirement |
|--------|------|---------|---------------------|
| `SizeX`, `SizeY` | `uint` | Texture dimensions in pixels | < DisplacedUTextureProperties |
| `Mips` | `UArray<MipMap2D>` | Array of mipmap levels | All UE3 versions |
| `CachedPVRTCMips` | `UArray<MipMap2D>` | PowerVR compressed mipmaps | >= AddedPVRTCToUTexture2D |
| `CachedATITCMips` | `UArray<MipMap2D>` | ATI compressed mipmaps | >= AddedATITCToUTexture2D |
| `CachedETCMips` | `UArray<MipMap2D>` | Ericsson compressed mipmaps | >= AddedETCToUTexture2D |
| `CachedFlashMipData` | `UBulkData<byte>` | Flash Player optimized data | >= AddedATITCToUTexture2D |
| `TextureFileCacheGuid` | `UGuid` | Reference to external texture cache | >= AddedTextureFileCacheGuidToTexture2D |

#### MipMap2D Structure

Each mipmap level is represented by a `MipMap2D` struct implementing `IUnrealSerializableClass`:

```
struct MipMap2D {
    UBulkData<byte> Data;  // Compressed or uncompressed pixel data
    uint SizeX;             // Width of this mip level
    uint SizeY;             // Height of this mip level
}
```

The `Data` field contains the actual texture pixels, typically in a format like DXT1/DXT5. The data is stored externally and loaded on-demand via bulk data mechanisms.

**Sources:** [src/Engine/Classes/UTexture2D.cs:14-157]()

---

### UTexture3D and UTextureCube

#### UTexture3D: Volume Textures

`UTexture3D` represents volumetric textures with depth dimension, primarily used for special effects like fog volumes or 3D noise textures [src/Engine/Classes/UTexture3D.cs:11]().

**Unique Members:**
- `SizeX`, `SizeY`: Stored directly (no version check in UE3)
- `Mips`: Array of `MipMap3D` structures
- Each `MipMap3D` adds `SizeZ` dimension [src/Engine/Classes/UTexture3D.cs:42-63]()

#### UTextureCube: Cubemap Textures

`UTextureCube` represents six-faced cubemap textures used for skyboxes and environment reflections [src/Engine/Classes/UTextureCube.cs:10]().

**Serialization:**
- Similar to `UTexture2D` but stores `numMips` count instead of array [src/Engine/Classes/UTextureCube.cs:26-38]()
- Actual face data stored in base `UTexture` class
- Game-specific: Battleborn uses `UTextureBaseGBX` path for LicenseeVersion >= 47 [src/Engine/Classes/UTextureCube.cs:17-24]()

**Sources:** [src/Engine/Classes/UTexture3D.cs:1-65](), [src/Engine/Classes/UTextureCube.cs:1-42]()

---

### Specialized Texture Types

#### UTexture2DComposite

`UTexture2DComposite` represents layered composite textures created by combining multiple source textures. It has unique deserialization logic that skips `UTexture2D`'s path and deserializes directly from `UTexture` for version >= 600 [src/Engine/Classes/UTexture2DComposite.cs:16-28]().

This is achieved through a function pointer technique that redirects to the `UTexture.Deserialize()` method:

```csharp
var ptr = typeof(UTexture).GetMethod(nameof(Deserialize)).MethodHandle.GetFunctionPointer();
var deserializeFunc = Marshal.GetDelegateForFunctionPointer<_Deserialize>(ptr);
deserializeFunc();
```

#### UTextureRenderTarget2D and UTextureRenderTargetCube

These classes represent textures used as render targets for dynamic rendering. They store dimension and format information but no actual pixel data, as the data is generated at runtime [src/Engine/Classes/UTextureRenderTarget2D.cs:10-33](), [src/Engine/Classes/UTextureRenderTargetCube.cs:10-34]().

**Sources:** [src/Engine/Classes/UTexture2DComposite.cs:1-30](), [src/Engine/Classes/UTextureRenderTarget2D.cs:1-34](), [src/Engine/Classes/UTextureRenderTargetCube.cs:1-34]()

---

## Sound and Music Assets

### USound: Audio Asset Class

`USound` represents audio resources in UE1/UE2/UE2.5 packages. It is marked with `[BuildGenerationRange(BuildGeneration.UE1, BuildGeneration.UE2_5)]` as sound handling was redesigned in UE3 to use `USoundNodeWave` instead [src/Engine/Classes/USound.cs:12]().

#### Core Members

| Member | Type | Purpose |
|--------|------|---------|
| `FileType` | `UName` | Audio format (e.g., "wav", "ogg") |
| `Likelihood` | `float?` | Selection probability in sound groups |
| `RawData` | `UBulkData<byte>` | Raw audio file data (RIFF/WAV format) |

#### Export Capability

`USound` implements the `IUnrealExportable` interface, enabling extraction of raw audio files:

```csharp
public interface IUnrealExportable {
    IEnumerable<string> ExportableExtensions { get; }
    bool CanExport();
    void SerializeExport(string desiredExportExtension, Stream exportStream);
}
```

The implementation:
1. **ExportableExtensions:** Returns the `FileType` as supported extension [src/Engine/Classes/USound.cs:29]()
2. **CanExport():** Checks if package stream is available and `RawData.StorageSize > 0` [src/Engine/Classes/USound.cs:36-39]()
3. **SerializeExport():** Loads bulk data and writes to export stream [src/Engine/Classes/USound.cs:41-47]()

#### Game-Specific Variations

**Splinter Cell Series:**
Custom sound system with external .bin file references [src/Engine/Classes/USound.cs:52-118]():
- Stores path to external .bin file instead of inline data
- Supports lip-sync data paths for dialogue
- Uses versioned flags for different Splinter Cell titles

**Rainbow Six Series:**
Similar to Splinter Cell with `DareEvent`/`DareGen` file type system [src/Engine/Classes/USound.cs:122-156]()

**Harry Potter:**
Additional metadata: `flags`, `duration`, `numSamples`, `bitsPerSample`, `numChannels`, `sampleRate` [src/Engine/Classes/USound.cs:157-184]()

**Undying:**
Extended metadata with radius and unknown versioned fields [src/Engine/Classes/USound.cs:186-218]()

**Devastation/UT2003/UT2004:**
Includes `Likelihood` float for sound group selection [src/Engine/Classes/USound.cs:220-238]()

```mermaid
graph TB
    Deserialize["USound.Deserialize()"]
    
    CheckGame{"Game-specific<br/>path?"}
    
    subgraph "Standard Path"
        ReadFileType["Read FileType<br/>(UName)"]
        CheckLikelihood{"Has Likelihood?"}
        ReadLikelihood["Read Likelihood<br/>(float)"]
        ReadRawData["Read RawData<br/>(UBulkData)"]
    end
    
    subgraph "Game-Specific Paths"
        SCXPath["Splinter Cell:<br/>Read .bin path,<br/>flags, lip-sync"]
        R6Path["Rainbow Six:<br/>Read DareEvent/<br/>DareGen data"]
        HPPath["Harry Potter:<br/>Read audio metadata"]
        UndyingPath["Undying:<br/>Read extra fields"]
    end
    
    Deserialize --> CheckGame
    CheckGame -->|Standard| ReadFileType
    CheckGame -->|SCX/R6| SCXPath
    CheckGame -->|HP| HPPath
    CheckGame -->|Undying| UndyingPath
    
    ReadFileType --> CheckLikelihood
    CheckLikelihood -->|Yes| ReadLikelihood
    CheckLikelihood -->|No| ReadRawData
    ReadLikelihood --> ReadRawData
    
    SCXPath --> Done
    R6Path --> Done
    HPPath --> ReadFileType
    UndyingPath --> ReadFileType
    ReadRawData --> Done["Done"]
```

**Sources:** [src/Engine/Classes/USound.cs:1-276]()

---

### UMusic: Music Stream Class

`UMusic` is a specialized subclass of `USound` for music files, marked with `[BuildGeneration(BuildGeneration.UE1)]` [src/Engine/Classes/UMusic.cs:274](). It inherits all serialization logic from `USound` but is used to distinguish streaming music from sound effects in UE1 packages.

**Sources:** [src/Engine/Classes/UMusic.cs:270-276]()

---

## Font Assets

### UFont: Font Data Class

`UFont` represents bitmap font assets containing character glyphs stored as texture pages. Font rendering in Unreal Engine uses pre-rendered character images rather than vector fonts [src/Engine/Classes/UFont.cs:10]().

#### Core Members

| Member | Type | Purpose | Version Requirement |
|--------|------|---------|---------------------|
| `Characters` | `UArray<FontCharacter>` | Array of character glyph data | All versions |
| `Textures` | `UArray<UObject>` | Texture pages containing glyphs | All versions |
| `Kerning` | `int` | Horizontal kerning adjustment | >= KerningAddedToUFont |
| `CharRemap` | `UMap<ushort, ushort>` | Character code remapping table | >= CharRemapAddedToUFont |
| `IsRemapped` | `bool` | Whether remapping is active | >= CharRemapAddedToUFont |

#### FontCharacter Structure

Each character glyph is described by a `FontCharacter` struct [src/Engine/Classes/UFont.cs:120-169]():

```
struct FontCharacter {
    int StartU;              // Left UV coordinate in texture
    int StartV;              // Top UV coordinate in texture
    int USize;               // Width in pixels
    int VSize;               // Height in pixels
    byte TextureIndex;       // Index into Textures array (>= FontPagesDisplaced)
    int VerticalOffset;      // Y-offset for baseline alignment (>= VerticalOffsetAddedToUFont)
}
```

#### Version-Specific Serialization

**Pre-FontPagesDisplaced (< version 122):**
Font data organized as `UArray<FontPage>` where each page bundles a texture with its characters [src/Engine/Classes/UFont.cs:28-56]():

```
struct FontPage {
    UTexture Texture;
    UArray<FontCharacter> Characters;
}
```

The deserializer converts this legacy format to the modern flat arrays during load.

**Post-FontPagesDisplaced:**
Direct serialization of `Characters` and `Textures` arrays with `TextureIndex` linking characters to pages [src/Engine/Classes/UFont.cs:58-65]().

**DNF (Duke Nukem Forever):**
Custom font format not yet supported [src/Engine/Classes/UFont.cs:74-79]().

```mermaid
graph TB
    Deserialize["UFont.Deserialize()"]
    
    CheckVersion{"Version check"}
    
    subgraph "Legacy Format (< v122)"
        ReadPages["Read pages array<br/>(FontPage[])"]
        ReadCharsPerPage["Read charactersPerPage"]
        ConvertFormat["Convert to flat<br/>Characters + Textures"]
        CheckEmpty{"Empty font?"}
        ReadName["Read fontName<br/>+ fontHeight"]
    end
    
    subgraph "Modern Format (>= v122)"
        ReadCharacters["Read Characters<br/>(FontCharacter[])"]
        ReadTextures["Read Textures<br/>(UObject[])"]
    end
    
    subgraph "Optional Data"
        CheckKerning{"Has Kerning?"}
        ReadKerning["Read Kerning"]
        CheckRemap{"Has CharRemap?"}
        ReadCharRemap["Read CharRemap"]
        ReadIsRemapped["Read IsRemapped"]
    end
    
    Deserialize --> CheckVersion
    CheckVersion -->|"< v122"| ReadPages
    CheckVersion -->|">= v122 && < CleanupFonts"| ReadCharacters
    CheckVersion -->|">= CleanupFonts"| Done["Done"]
    
    ReadPages --> ReadCharsPerPage
    ReadCharsPerPage --> ConvertFormat
    ConvertFormat --> CheckEmpty
    CheckEmpty -->|Yes| ReadName
    CheckEmpty -->|No| CheckKerning
    ReadName --> CheckKerning
    
    ReadCharacters --> ReadTextures
    ReadTextures --> CheckKerning
    
    CheckKerning -->|Yes| ReadKerning
    CheckKerning -->|No| CheckRemap
    ReadKerning --> CheckRemap
    
    CheckRemap -->|Yes| ReadCharRemap
    CheckRemap -->|No| Done
    ReadCharRemap --> ReadIsRemapped
    ReadIsRemapped --> Done
```

**Sources:** [src/Engine/Classes/UFont.cs:1-171]()

---

## Bulk Data Management

All asset types use the `UBulkData<T>` structure to manage large binary data blobs efficiently. This structure supports:

1. **Deferred Loading:** Asset objects set `ShouldDeserializeOnDemand = true` [src/Engine/Classes/USound.cs:33](), [src/Engine/Classes/UFont.cs:20]()
2. **External Storage:** Bulk data can reference data stored outside the main package file
3. **Compression:** Supports various compression schemes (game-specific)
4. **Stream-based Access:** Data loaded via `LoadData(stream)` method [src/Engine/Classes/USound.cs:44]()

### Bulk Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `ElementData` | `T[]` | In-memory array of elements |
| `StorageSize` | `int` | Byte size of stored data |
| `ElementCount` | `int` | Number of elements |
| `BulkDataFlags` | `uint` | Storage flags |

### Usage Pattern

```csharp
// 1. Deserialize bulk data structure (reads metadata only)
_Buffer.Read(out RawData);

// 2. Later, load actual data on-demand
RawData.LoadData(Package.Stream);

// 3. Access data
byte[] audioBytes = RawData.ElementData;
```

**Sources:** [src/Engine/Classes/USound.cs:25, 44-46](), [src/Engine/Classes/UTexture.cs:120]()

---

## Common Patterns Across Asset Types

### On-Demand Deserialization

All asset classes enable lazy loading via `ShouldDeserializeOnDemand` flag:

```csharp
public USound() {
    ShouldDeserializeOnDemand = true;
}
```

This defers the `Deserialize()` call until explicitly requested via `Load()`, improving package loading performance for asset-heavy packages.

### Table Integration

Asset objects are stored in the export table like any other `UObject`. The table entry provides:
- **ObjectName:** The asset's identifier [src/Core/Tables/UObjectTableItem.cs:28-34]()
- **ClassIndex:** Reference to asset's class (e.g., "Texture2D", "Sound") [src/Core/Tables/UImportTableItem.cs:30-39]()
- **OuterIndex:** Parent object reference [src/Core/Tables/UObjectTableItem.cs:36-44]()

Assets can be located via standard object queries:
```csharp
var sound = package.Exports.Find(exp => exp.ClassName == "Sound");
```

### Name References

Asset properties frequently use `UName` for string references, which stores:
- **Name:** String content from name table [src/Core/Types/UName.cs:21]()
- **Number:** Optional numeric suffix for array elements [src/Core/Types/UName.cs:18-20]()

Examples: `FileType` in `USound` [src/Engine/Classes/USound.cs:17](), texture names in `UFont.FontPage` [src/Engine/Classes/UFont.cs:104]()

**Sources:** [src/Engine/Classes/USound.cs:31-34](), [src/Engine/Classes/UFont.cs:18-21](), [src/Core/Tables/UObjectTableItem.cs:1-157](), [src/Core/Types/UName.cs:1-118]()

---

