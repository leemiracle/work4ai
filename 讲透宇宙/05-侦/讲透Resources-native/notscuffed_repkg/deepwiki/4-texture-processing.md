<!-- source: DeepWiki mcp.deepwiki.com · repo notscuffed/repkg · page 4 Texture Processing · fetched 2026-11-16 -->

# Texture Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Application/Texture/TexImageContainerReader.cs](RePKG.Application/Texture/TexImageContainerReader.cs)
- [RePKG.Application/Texture/TexImageReader.cs](RePKG.Application/Texture/TexImageReader.cs)
- [RePKG.Core/Texture/Enums/FreeImageFormat.cs](RePKG.Core/Texture/Enums/FreeImageFormat.cs)
- [RePKG.Core/Texture/Enums/MipmapFormat.cs](RePKG.Core/Texture/Enums/MipmapFormat.cs)
- [RePKG.Core/Texture/Enums/TexFlags.cs](RePKG.Core/Texture/Enums/TexFlags.cs)
- [RePKG.Core/Texture/Enums/TexImageContainerVersion.cs](RePKG.Core/Texture/Enums/TexImageContainerVersion.cs)
- [RePKG.Core/Texture/Helpers/EnumExtensions.cs](RePKG.Core/Texture/Helpers/EnumExtensions.cs)
- [RePKG.Core/Texture/Helpers/MipmapFormatExtensions.cs](RePKG.Core/Texture/Helpers/MipmapFormatExtensions.cs)
- [RePKG.Core/Texture/Helpers/TexMipmapFormatGetter.cs](RePKG.Core/Texture/Helpers/TexMipmapFormatGetter.cs)
- [RePKG.Core/Texture/Interfaces/Data/ITex.cs](RePKG.Core/Texture/Interfaces/Data/ITex.cs)
- [RePKG.Core/Texture/Tex.cs](RePKG.Core/Texture/Tex.cs)
- [RePKG.Tests/TexDecompressingTests.cs](RePKG.Tests/TexDecompressingTests.cs)
- [RePKG.Tests/TexWriterTests.cs](RePKG.Tests/TexWriterTests.cs)

</details>



## Overview

The Texture Processing component of RePKG is responsible for reading, writing, and converting texture files used by Wallpaper Engine. This system handles various texture formats and container versions, providing functionality to extract image data from TEX files and convert them to standard image formats like PNG, GIF, and MP4.

For information about package processing, which may contain texture files, see [Package Processing](#3).

Sources: RePKG.Tests/TexDecompressingTests.cs, RePKG.Application/Texture/TexToImageConverter.cs

## Texture Data Model

The texture data model in RePKG consists of a hierarchical structure of interfaces and classes that represent different aspects of texture files.

### Texture Class Hierarchy

```mermaid
classDiagram
    class "ITex" {
        +string Magic1
        +string Magic2
        +ITexHeader Header
        +ITexImageContainer ImagesContainer
        +ITexFrameInfoContainer FrameInfoContainer
        +bool IsGif
        +bool IsVideoTexture
        +ITexImage FirstImage
        +bool HasFlag(TexFlags flag)
    }
    
    class "ITexHeader" {
        +TexFormat Format
        +TexFlags Flags
        +int ImageWidth
        +int ImageHeight
    }
    
    class "ITexImageContainer" {
        +string Magic
        +List~ITexImage~ Images
        +FreeImageFormat ImageFormat
        +TexImageContainerVersion ImageContainerVersion
    }
    
    class "ITexImage" {
        +List~ITexMipmap~ Mipmaps
        +ITexMipmap FirstMipmap
    }
    
    class "ITexMipmap" {
        +int Width
        +int Height
        +byte[] Bytes
        +bool IsLZ4Compressed
        +int DecompressedBytesCount
        +MipmapFormat Format
    }
    
    class "ITexFrameInfoContainer" {
        +string Magic
        +List~ITexFrameInfo~ Frames
        +int GifWidth
        +int GifHeight
    }
    
    class "ITexFrameInfo" {
        +int ImageId
        +float Frametime
        +float X
        +float Y
        +float Width
        +float Height
    }
    
    "ITex" *-- "ITexHeader" : contains
    "ITex" *-- "ITexImageContainer" : contains
    "ITex" *-- "ITexFrameInfoContainer" : contains
    "ITexImageContainer" *-- "ITexImage" : contains
    "ITexImage" *-- "ITexMipmap" : contains
    "ITexFrameInfoContainer" *-- "ITexFrameInfo" : contains
```

Sources: RePKG.Core/Texture/Interfaces/Data/ITex.cs, RePKG.Core/Texture/Tex.cs

### Key Components

- **ITex**: The main interface representing a texture file, containing header information and image data
- **ITexHeader**: Contains metadata about the texture like format, dimensions, and flags
- **ITexImageContainer**: Contains a collection of images and information about the container format
- **ITexImage**: Represents an image with multiple mipmap levels
- **ITexMipmap**: Contains the actual image data for a specific mipmap level
- **ITexFrameInfoContainer**: Contains frame information for animated textures (GIFs)
- **ITexFrameInfo**: Information about a single frame in an animated texture

Sources: RePKG.Core/Texture/Interfaces/Data/ITex.cs, RePKG.Core/Texture/Tex.cs

## Texture Reading Process

The texture reading process involves several specialized reader classes that work together to parse the different sections of a TEX file.

### Texture Reading Pipeline

```mermaid
flowchart TD
    subgraph "Input"
        input[".tex file"] --> reader["TexReader"]
    end
    
    subgraph "Reading Process"
        reader --> headerReader["TexHeaderReader"]
        reader --> imageContainerReader["TexImageContainerReader"]
        reader --> frameInfoReader["TexFrameInfoContainerReader"]
        
        imageContainerReader --> imageReader["TexImageReader"]
        imageReader --> mipmapDecompressor["TexMipmapDecompressor"]
    end
    
    subgraph "Output"
        headerReader --> texHeader["TexHeader"]
        imageContainerReader --> texImageContainer["TexImageContainer"]
        frameInfoReader --> texFrameInfoContainer["TexFrameInfoContainer"]
        
        texHeader --> texObject["Tex object"]
        texImageContainer --> texObject
        texFrameInfoContainer --> texObject
    end
```

Sources: RePKG.Application/Texture/TexReader.cs, RePKG.Tests/TexDecompressingTests.cs

### Container Versions

Texture image containers come in four versions, indicated by the magic string at the beginning of the container section:

| Version | Magic String | Description |
|---------|--------------|-------------|
| Version1 | TEXB0001 | Basic texture container |
| Version2 | TEXB0002 | Supports compressed mipmaps |
| Version3 | TEXB0003 | Adds support for image formats |
| Version4 | TEXB0004 | Adds support for MP4 videos |

Sources: RePKG.Application/Texture/TexImageContainerReader.cs, RePKG.Core/Texture/Enums/TexImageContainerVersion.cs

### Reading Process Details

1. **TexReader**: Coordinates the reading of all parts of the texture file
2. **TexHeaderReader**: Reads the header section containing format, dimensions, and flags
3. **TexImageContainerReader**: Reads the container magic and metadata, then delegates to TexImageReader
4. **TexImageReader**: Reads individual images and their mipmaps, handling different versions
5. **TexMipmapDecompressor**: Decompresses the mipmap data if it's compressed

Sources: RePKG.Application/Texture/TexImageContainerReader.cs, RePKG.Application/Texture/TexImageReader.cs

## Supported Texture Formats

RePKG supports various texture formats for both raw pixel data and compressed textures.

### Raw Pixel Formats

| Format | Description |
|--------|-------------|
| RGBA8888 | 4 bytes per pixel (Red, Green, Blue, Alpha) |
| R8 | 1 byte per pixel (Red channel only) |
| RG88 | 2 bytes per pixel (Red and Green channels) |

### Compressed Formats

| Format | Description |
|--------|-------------|
| DXT1 | Block compression format (1:8 compression ratio) |
| DXT3 | Block compression format (1:4 compression ratio) |
| DXT5 | Block compression format (1:4 compression ratio) |

### Special Types

- **GIF Textures**: Identified by the `IsGif` flag in `TexFlags`
- **Video Textures**: Identified by the `IsVideoTexture` flag in `TexFlags`

Sources: RePKG.Core/Texture/Enums/TexFormat.cs, RePKG.Core/Texture/Enums/MipmapFormat.cs, RePKG.Core/Texture/Enums/TexFlags.cs

## Texture Conversion

The TexToImageConverter class is responsible for converting texture data into standard image formats.

### Conversion Pipeline

```mermaid
flowchart LR
    subgraph "Input"
        tex["Tex Object"] --> converter["TexToImageConverter"]
    end
    
    subgraph "Processing"
        converter --> formatDetection["Format Detection"]
        formatDetection --> |"Static Image"| pngConversion["PNG Conversion"]
        formatDetection --> |"Animated (IsGif)"| gifConversion["GIF Conversion"]
        formatDetection --> |"Video (IsVideoTexture)"| mp4Extraction["MP4 Extraction"]
    end
    
    subgraph "Output"
        pngConversion --> pngResult["PNG Image"]
        gifConversion --> gifResult["GIF Image"]
        mp4Extraction --> mp4Result["MP4 Video"]
    end
```

Sources: RePKG.Tests/TexDecompressingTests.cs

### Format Detection

The conversion process begins by examining the `TexFlags` in the header:

1. If `IsGif` flag is set, the texture is processed as an animated GIF
2. If `IsVideoTexture` flag is set, the texture is processed as a video
3. Otherwise, it's processed as a static image

Sources: RePKG.Core/Texture/Tex.cs, RePKG.Core/Texture/Enums/TexFlags.cs

## Testing and Validation

The system includes tests for validation of texture reading, writing, and conversion to ensure correct handling of all supported formats.

### Texture Decompression Tests

The `TexDecompressingTests` class validates texture decompression for various formats and versions, ensuring that:

1. The texture can be successfully read
2. The decompressed pixel data is correct
3. The texture can be converted to an image format

### Texture Writer Tests

The `TexWriterTests` class validates that:

1. Textures can be written to a binary format
2. The written texture matches the original when read back

Sources: RePKG.Tests/TexDecompressingTests.cs, RePKG.Tests/TexWriterTests.cs

## Implementation Details

### Reading Different Container Versions

The `TexImageContainerReader` class reads texture containers based on their version, identified by the magic string:

```
switch (container.Magic)
{
    case "TEXB0001":
    case "TEXB0002":
        break;
    case "TEXB0003":
        container.ImageFormat = (FreeImageFormat) reader.ReadInt32();
        break;
    case "TEXB0004":
        var format = (FreeImageFormat)reader.ReadInt32();
        var isVideoMp4 = reader.ReadInt32() == 1;
        if (format == FreeImageFormat.FIF_UNKNOWN)
        {
            if (isVideoMp4)
            {
                format = FreeImageFormat.FIF_MP4;
            }
        }
        container.ImageFormat = format;
        break;
    default:
        throw new UnknownMagicException(nameof(TexImageContainerReader), container.Magic);
}
```

Sources: RePKG.Application/Texture/TexImageContainerReader.cs

### Reading Mipmaps

The `TexImageReader` uses different methods to read mipmaps based on the container version:

```mermaid
flowchart TD
    start["PickMipmapReader"] --> containerVersion{"Container Version?"}
    
    containerVersion --> |"Version1"| readV1["ReadMipmapV1"]
    containerVersion --> |"Version2/3"| readV2V3["ReadMipmapV2And3"]
    containerVersion --> |"Version4"| readV4["ReadMipmapV4"]
    
    readV1 --> |"Width, Height, Bytes"| mipmapV1["TexMipmap"]
    readV2V3 --> |"Width, Height, IsLZ4Compressed, DecompressedBytesCount, Bytes"| mipmapV2V3["TexMipmap"]
    readV4 --> |"Additional params, Width, Height, IsLZ4Compressed, DecompressedBytesCount, Bytes"| mipmapV4["TexMipmap"]
```

Sources: RePKG.Application/Texture/TexImageReader.cs

---

