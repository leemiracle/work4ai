<!-- source: DeepWiki mcp.deepwiki.com · repo AssetRipper/AssetRipper · extra page Texture Processing · fetched 2026-11-16 -->

# Texture Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Export.Modules.Textures/BmpWriter.cs](Source/AssetRipper.Export.Modules.Textures/BmpWriter.cs)
- [Source/AssetRipper.Export.Modules.Textures/CrunchHandler.cs](Source/AssetRipper.Export.Modules.Textures/CrunchHandler.cs)
- [Source/AssetRipper.Export.Modules.Textures/DirectBitmap.cs](Source/AssetRipper.Export.Modules.Textures/DirectBitmap.cs)
- [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs](Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs)
- [Source/AssetRipper.Export.Modules.Textures/EmptyDirectBitmap.cs](Source/AssetRipper.Export.Modules.Textures/EmptyDirectBitmap.cs)
- [Source/AssetRipper.Export.Modules.Textures/TerrainHeatmap.cs](Source/AssetRipper.Export.Modules.Textures/TerrainHeatmap.cs)
- [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs](Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs](Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs)
- [Source/AssetRipper.Numerics/VectorExtensions.cs](Source/AssetRipper.Numerics/VectorExtensions.cs)
- [Source/AssetRipper.Processing/Textures/SpriteProcessor.ObjectFactory.cs](Source/AssetRipper.Processing/Textures/SpriteProcessor.ObjectFactory.cs)
- [Source/AssetRipper.Processing/Textures/SpriteProcessor.cs](Source/AssetRipper.Processing/Textures/SpriteProcessor.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/GraphicsFormatExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/GraphicsFormatExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/MeshOutlineGenerator.cs](Source/AssetRipper.SourceGenerated.Extensions/MeshOutlineGenerator.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SpriteExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/SpriteExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs](Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Texture2DArrayExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/Texture2DArrayExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Texture3DExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/Texture3DExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/TextureImporterExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/TextureImporterExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/TierGraphicsSettingsEditorExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/TierGraphicsSettingsEditorExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/TierSettingsExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/TierSettingsExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/TrailModuleExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/TrailModuleExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/UVModuleExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/UVModuleExtensions.cs)
- [Source/AssetRipper.Tests/DirectBitmapTests.cs](Source/AssetRipper.Tests/DirectBitmapTests.cs)

</details>



## Purpose and Scope
This document covers AssetRipper's texture processing system (`AssetRipper.Export.Modules.Textures` and related extensions), which handles the conversion of Unity texture assets from their internal binary formats to standard image formats for export. The system supports a wide range of texture formats including compressed formats (DXT, ASTC, ETC, PVRTC, BC, ATC, YUY2), uncompressed formats (RGB, RGBA variants), platform-specific optimizations like Nintendo Switch swizzling (`SwitchSwizzle`), crunched compression handling (`CrunchHandler`), terrain heatmap generation, and generates corresponding metadata via `ImporterFactory`.

## System Architecture

The texture processing system follows a pipeline architecture where textures flow through format detection, decompression, conversion, and export stages.

### Texture Conversion Data Flow
```mermaid
graph TB
    subgraph "Input Layer"
        ITexture2D["ITexture2D"]
        ITexture3D["ITexture3D"]
        ITexture2DArray["ITexture2DArray"]
        ICubemapArray["ICubemapArray"]
        TextureData["Raw Texture Data<br/>GetImageData()"]
    end
    
    subgraph "Format Detection"
        FormatResolver["TextureFormat Detection<br/>Format_C28E / GraphicsFormat"]
        PlatformHandler["Platform-Specific Handling<br/>SwitchSwizzle<br/>Xbox360 Byte Swapping"]
    end
    
    subgraph "Decompression Layer"
        CrunchHandler["CrunchHandler"]
        FormatDecoders["Format-Specific Decoders<br/>ASTC, DXT, ETC, PVRTC<br/>BC, ATC, YUY2"]
        RgbConverter["RgbConverter<br/>Uncompressed Formats"]
    end
    
    subgraph "Bitmap Generation"
        DirectBitmap["DirectBitmap&lt;TColor, TChannel&gt;<br/>In-Memory Representation"]
        PostProcessing["Post-Processing<br/>FlipY(), UnpackNormal()"]
    end
    
    subgraph "Export Layer"
        ImageFormats["Export Formats<br/>PNG, JPEG, BMP<br/>EXR, HDR, TGA"]
    end
    
    ITexture2D --> FormatResolver
    ITexture3D --> FormatResolver
    ITexture2DArray --> FormatResolver
    ICubemapArray --> FormatResolver
    TextureData --> FormatResolver
    FormatResolver --> PlatformHandler
    PlatformHandler --> CrunchHandler
    CrunchHandler --> FormatDecoders
    CrunchHandler --> RgbConverter
    FormatDecoders --> DirectBitmap
    RgbConverter --> DirectBitmap
    DirectBitmap --> PostProcessing
    PostProcessing --> ImageFormats
```
Sources: [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:24-184](), [Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs:79-113]()

## Core Components

### TextureConverter
The `TextureConverter` class is the central dispatcher for all texture conversion operations. It contains logic to convert various Unity texture interfaces into a `DirectBitmap` [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:24-49]().

*   **Entry Points:** `TryConvertToBitmap` overloads for `ITexture2D`, `ITexture3D`, `ITexture2DArray`, and `ICubemapArray` [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:33-49]().
*   **Normal Map Handling:** If a texture's lightmap format is `NormalmapDXT5nm`, the system automatically calls `UnpackNormal(bitmap)` to reconstruct the blue channel [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:78-81](), [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:175-178]().
*   **Coordinate Correction:** Most textures (except Cubemaps) undergo a `FlipY()` operation to align Unity's bottom-left origin with standard top-left image origins [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:169-172]().

Sources: [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:24-184]()

### DirectBitmap System
`DirectBitmap` provides a high-performance, in-memory representation of image data, allowing direct manipulation of pixel buffers.

| Class | Role | Implementation Detail |
| :--- | :--- | :--- |
| `DirectBitmap` | Abstract base | Defines `FlipX`, `FlipY`, `Transpose`, and `SaveAs...` methods [Source/AssetRipper.Export.Modules.Textures/DirectBitmap.cs:5-130](). |
| `DirectBitmap<TColor, TChannel>` | Typed implementation | Uses `unmanaged` constraints for `TColor` and `TChannel` to allow `MemoryMarshal.Cast` for zero-copy pixel access and fast encoding [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:11-20](). |
| `EmptyDirectBitmap` | Null object | Returned when conversion fails or data is missing [Source/AssetRipper.Export.Modules.Textures/EmptyDirectBitmap.cs:3-54](). |

Sources: [Source/AssetRipper.Export.Modules.Textures/DirectBitmap.cs:5-130](), [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:11-20](), [Source/AssetRipper.Export.Modules.Textures/EmptyDirectBitmap.cs:3-54]()

## Format Support Matrix

AssetRipper supports a comprehensive range of texture formats through specialized decoder libraries and extension helpers (`GraphicsFormatExtensions`).

### Compressed Formats
Supported through `AssetRipper.TextureDecoder` and associated decoders:
*   **DXT/BC:** DXT1, DXT3, DXT5, BC4, BC5, BC6H, BC7 [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:13-14]().
*   **ASTC:** All block sizes from 4x4 to 12x12 [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:11]().
*   **ETC:** ETC_RGB4, ETC2_RGB, ETC2_RGBA1, ETC2_RGBA8 [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:15]().
*   **PVRTC:** RGB/RGBA 2bpp and 4bpp [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:16]().
*   **Crunch:** Handled by `CrunchHandler` which parses crunched texture compression wrappers.

### Uncompressed Formats
Handled via `RgbConverter` and mapping functions like `GraphicsFormatExtensions.ToTextureFormat()` with support for various bit depths and channel configurations:
*   **8-bit:** `Alpha8`, `R8` [Source/AssetRipper.SourceGenerated.Extensions/GraphicsFormatExtensions.cs:20-73](), [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:186-205]().
*   **16-bit:** `ARGB4444`, `RGB565`, `RGBA4444`, `R16`, `RHalf`, `RG16` [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:187-204]().
*   **32-bit:** `RGBA32`, `ARGB32`, `BGRA32_14`, `RG32`, `RGHalf` [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:189-206]().
*   **High Dynamic Range:** `RGBAFloat`, `RGB9e5Float`, `ARGBFloat` [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:191-203]().

Sources: [Source/AssetRipper.SourceGenerated.Extensions/GraphicsFormatExtensions.cs:17-116](), [Source/AssetRipper.Export.Modules.Textures/TextureConverter.cs:183-202]()

## Platform-Specific Handling

### Nintendo Switch Swizzle
Nintendo Switch textures are often stored in a "swizzled" (blocked) memory layout. The `SwitchSwizzle` class provides the `Unswizzle` function to reorder these bytes into a linear layout [Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs:41-148]().

*   **Detection:** Activated if the platform is `BuildTarget.Switch` and a `PlatformBlob` of at least 12 bytes is present [Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs:83-110]().
*   **Implementation:** Iterates through "Gobs" (Groups of Bytes) and reorders them based on the texture's block dimensions and padded dimensions [Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs:41-98]().
*   **Padding Removal:** After unswizzling, the system crops the data to remove padding added for hardware alignment [Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs:100-118]().

### Xbox 360 Byte Swapping
For Xbox 360, certain formats (DXT, ARGB4444, RGB565) require 16-bit byte swapping due to big-endian storage requirements [Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs:135-152]().

Sources: [Source/AssetRipper.SourceGenerated.Extensions/Texture2DExtensions.cs:79-113](), [Source/AssetRipper.SourceGenerated.Extensions/SwitchSwizzle.cs:41-148]()

## Export and Importer Generation

### ImporterFactory
When exporting to a Unity project, AssetRipper generates a `.meta` file containing a `TextureImporter`. The `ImporterFactory` populates this based on the original asset's properties [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs:20-83]().

*   **Max Texture Size:** Calculated by rounding up the largest side to the nearest power of 2, clamped between 2048 and 16384 [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs:85-94]().
*   **Texture Type:** Automatically detects `NormalMap` based on `LightmapFormat` [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs:123-125]().
*   **Shape:** Detects `TextureCube` for Cubemaps vs `Texture2D` or `Texture2DArray` [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs:126-144]().

Sources: [Source/AssetRipper.Export.UnityProjects/Textures/ImporterFactory.cs:18-155]()

### Image Export Formats
`DirectBitmap` supports saving to multiple standard image formats:
*   **PNG:** Uses `FPng` for high-performance encoding when dimensions permit, falling back to `imageWriter` [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:179-209]().
*   **BMP:** Uses `BmpWriter` for fast, uncompressed export [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:132-154]().
*   **EXR:** Uses `ExrWriter` for high-precision HDR data [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:156-159]().
*   **TGA/JPEG/HDR:** Supported via `StbImageWriteSharp` (`imageWriter`) [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:160-217]().

Sources: [Source/AssetRipper.Export.Modules.Textures/DirectBitmap`1.cs:131-218]()

## Terrain Heatmap Generation
The `TerrainHeatmap` class provides specialized logic for generating heatmaps from terrain data, allowing visualization of heightmap or splatmap distributions for exported terrain textures.

Sources: [Source/AssetRipper.Export.Modules.Textures/TerrainHeatmap.cs]()

---

