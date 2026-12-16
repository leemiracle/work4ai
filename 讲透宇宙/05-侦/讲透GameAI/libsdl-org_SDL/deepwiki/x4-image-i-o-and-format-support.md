<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · extra page Image I/O and Format Support · fetched 2026-11-12 -->

# Image I/O and Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/check_stdlib_usage.py
- src/SDL_internal.h
- src/video/SDL_bmp.c
- src/video/SDL_stb.c
- src/video/SDL_stb_c.h
- src/video/SDL_yuv.c
- src/video/stb_image.h
- src/video/yuv2rgb/yuv_rgb.h
- src/video/yuv2rgb/yuv_rgb_common.h
- src/video/yuv2rgb/yuv_rgb_internal.h
- src/video/yuv2rgb/yuv_rgb_lsx.c
- src/video/yuv2rgb/yuv_rgb_lsx.h
- src/video/yuv2rgb/yuv_rgb_sse.c
- src/video/yuv2rgb/yuv_rgb_sse.h
- src/video/yuv2rgb/yuv_rgb_std.c
- src/video/yuv2rgb/yuv_rgb_std.h
- src/video/yuv2rgb/yuv_rgb_std_func.h
- test/testyuv.c
- test/testyuv_cvt.c
- test/testyuv_cvt.h

</details>



This document describes SDL3's built-in image loading and saving capabilities, covering BMP and PNG format support, format auto-detection, and the I/O abstraction layer. For general surface manipulation and blitting operations, see [Optimized Blitting Pipeline](#3.3.2). For pixel format conversion, see [Pixel Format System](#3.3.1).

## Overview and Scope

SDL3 provides native support for loading and saving images in two formats:
- **BMP (Windows Bitmap)**: Full read/write support with native implementation. [src/video/SDL_bmp.c:1-935]()
- **PNG (Portable Network Graphics)**: Read/write support via `stb_image` and `stb_image_write` integration. [src/video/SDL_stb.c:1-230]()

The image I/O system is built on SDL's `SDL_IOStream` abstraction, allowing images to be loaded from files, memory buffers, or custom I/O sources. All image operations return `SDL_Surface` objects in system RAM for CPU-side manipulation. [src/video/SDL_bmp.c:200-215]()

For loading other image formats (JPEG, TIFF, WebP, etc.), applications should use the [SDL_image](https://wiki.libsdl.org/SDL3_image) satellite library. [src/video/SDL_bmp.c:28-30]()

**Sources:** [src/video/SDL_bmp.c:1-35](), [src/video/SDL_stb.c:1-50](), [src/video/stb_image.h:1-42]()

## SDL_IOStream Abstraction Layer

All image loading and saving functions operate on `SDL_IOStream` objects rather than file paths directly. This abstraction provides a unified interface for various data sources.

### Data Flow for Image I/O

```mermaid
graph TB
    subgraph "I/O Sources"
        File["SDL_IOFromFile()<br/>File System"]
        Mem["SDL_IOFromMem()<br/>Memory Buffer"]
        Dynamic["SDL_IOFromDynamicMem()<br/>Growable Buffer"]
        Custom["SDL_IOFromReadWrite()<br/>Custom Callbacks"]
    end

    subgraph "I/O Abstraction"
        IOStream["SDL_IOStream<br/>(Abstract Interface)"]
    end
    
    subgraph "Image Operations"
        LoadBMP["SDL_LoadBMP_IO()"]
        SaveBMP["SDL_SaveBMP_IO()"]
        LoadPNG["SDL_LoadPNG_IO()"]
        SavePNG["SDL_SavePNG_IO()"]
        LoadSurface["SDL_LoadSurface_IO()"]
    end
    
    File --> IOStream
    Mem --> IOStream
    Dynamic --> IOStream
    Custom --> IOStream
    
    IOStream --> LoadBMP
    IOStream --> SaveBMP
    IOStream --> LoadPNG
    IOStream --> SavePNG
    IOStream --> LoadSurface
```

Each loading function accepts a `closeio` parameter that determines whether the `SDL_IOStream` is automatically closed after the operation completes (even on error). [src/video/SDL_bmp.c:200-202]()

**Sources:** [src/video/SDL_bmp.c:200-202](), [src/video/SDL_stb.c:173-190]()

## Format Detection and Auto-Loading

The generic `SDL_LoadSurface()` and `SDL_LoadSurface_IO()` functions automatically detect the image format by examining the file header signature.

### Loader Dispatch Logic

```mermaid
graph LR
    Start["SDL_LoadSurface_IO(src)"]
    DetectBMP["SDL_IsBMP(src)<br/>Check for 'BM' magic"]
    LoadBMP["SDL_LoadBMP_IO(src)"]
    LoadPNG["SDL_LoadPNG_IO(src)"]
    Surface["SDL_Surface*"]
    Error["NULL + SDL_SetError()"]
    
    Start --> DetectBMP
    DetectBMP -->|"magic[0]=='B' &&<br/>magic[1]=='M'"| LoadBMP
    DetectBMP -->|"else"| LoadPNG
    LoadBMP -->|"success"| Surface
    LoadBMP -->|"failure"| Error
    LoadPNG -->|"success"| Surface
    LoadPNG -->|"failure"| Error
```

The detection process involves reading the first 2 bytes from the stream. If they match the BMP signature (`'B'`, `'M'`), the BMP loader is invoked. [src/video/SDL_bmp.c:180-198]()

**Sources:** [src/video/SDL_bmp.c:180-198]()

## BMP Format Support

SDL implements a robust BMP loader and saver supporting multiple Windows DIB (Device Independent Bitmap) header versions.

### BMP Loading Architecture

```mermaid
graph TB
    Start["SDL_LoadBMP_IO(src, closeio)"]
    ValidateMagic["Validate BMP Magic<br/>'BM' signature"]
    ReadFileHeader["Read BITMAPFILEHEADER<br/>14 bytes"]
    ReadInfoHeader["Read BITMAPINFOHEADER<br/>or variants"]
    DetectVersion["Detect Header Version<br/>biSize check"]
    
    subgraph "Header Entities"
        V1["BITMAPCOREHEADER (12)"]
        V2["BITMAPINFOHEADER (40)"]
        V3["BITMAPV2INFOHEADER (52)"]
        V4["BITMAPV3INFOHEADER (56)"]
        V5["BITMAPV4HEADER (108)"]
        V6["BITMAPV5HEADER (124)"]
    end
    
    ParseMasks["Parse Color Masks<br/>BI_BITFIELDS"]
    LoadPalette["Load Color Palette<br/>SDL_Palette"]
    
    subgraph "Decoding Paths"
        Uncompressed["Read Raw Pixels<br/>BI_RGB"]
        RLE4["readRlePixels()<br/>BI_RLE4"]
        RLE8["readRlePixels()<br/>BI_RLE8"]
    end
    
    AlphaCorrect["CorrectAlphaChannel()"]
    CreateSurface["SDL_CreateSurface()"]
    
    Start --> ValidateMagic
    ValidateMagic --> ReadFileHeader
    ReadFileHeader --> ReadInfoHeader
    ReadInfoHeader --> DetectVersion
    DetectVersion --> V1
    DetectVersion --> V2
    DetectVersion --> V3
    DetectVersion --> V4
    DetectVersion --> V5
    DetectVersion --> V6
    
    V2 --> ParseMasks
    V3 --> ParseMasks
    V4 --> ParseMasks
    ParseMasks --> CreateSurface
    CreateSurface --> LoadPalette
    LoadPalette --> Uncompressed
    LoadPalette --> RLE4
    LoadPalette --> RLE8
    Uncompressed --> AlphaCorrect
    AlphaCorrect --> End["Return SDL_Surface*"]
```

**Sources:** [src/video/SDL_bmp.c:200-592]()

### RLE Compression Decoder

For `BI_RLE4` and `BI_RLE8` compressed BMPs, the loader implements a state machine decoder in `readRlePixels`. It handles encoded runs, absolute mode, and escape codes for end-of-line, end-of-bitmap, and delta positioning. [src/video/SDL_bmp.c:66-149]()

### Alpha Channel Correction

Many 32-bit BMPs contain an alpha channel that is uninitialized (all zeros). The function `CorrectAlphaChannel` scans the image; if all alpha values are zero, it forces them to `0xFF` (opaque) to prevent the image from being invisible when rendered. [src/video/SDL_bmp.c:151-178]()

### BMP Saving Architecture

The saver selects the output format based on surface properties. It defaults to `BITMAPV5HEADER` to support alpha transparency unless specific hints are set. [src/video/SDL_bmp.c:594-935]()

| Feature | Support | Notes |
|---------|---------|-------|
| **Bit Depths** | 1, 4, 8, 15, 16, 24, 32 | [src/video/SDL_bmp.c:368-427]() |
| **Compression** | BI_RGB, BI_RLE4, BI_RLE8, BI_BITFIELDS | [src/video/SDL_bmp.c:40-46]() |
| **Header Versions** | Core, V1, V2, V3, V4, V5 | [src/video/SDL_bmp.c:217-350]() |

**Sources:** [src/video/SDL_bmp.c:594-935](), [src/video/SDL_bmp.c:40-46]()

## stb_image Integration

SDL3 integrates `stb_image.h` internally to provide PNG and JPEG decoding support, particularly for the camera subsystem and generic loading.

### PNG and MJPG Loading

The integration is encapsulated in `src/video/SDL_stb.c`. SDL maps its `SDL_IOStream` callbacks to `stbi_io_callbacks` to allow `stb_image` to read directly from SDL's I/O abstraction. [src/video/SDL_stb.c:173-190]()

```mermaid
graph TB
    subgraph "SDL Code Entity Space"
        API["SDL_LoadPNG_IO()"]
        Wrap["SDL_LoadSTB_IO()"]
        Callbacks["stbi_io_callbacks"]
    end

    subgraph "stb_image Space"
        STBLoad["stbi_load_from_callbacks()"]
        PNGDec["PNG Decoder"]
        JPGDec["stbi__jpeg_load()"]
    end

    API --> Wrap
    Wrap --> STBLoad
    STBLoad --> Callbacks
    Callbacks -->|"IMG_LoadSTB_IO_read"| API
    STBLoad --> PNGDec
    STBLoad --> JPGDec
```

**Sources:** [src/video/SDL_stb.c:1-230](), [src/video/stb_image.h:1-150]()

### Format Conversion and YUV Support

The `stb` integration also handles conversion of Motion JPEG (MJPG) data to NV12 or other YUV formats via `SDL_ConvertPixels_STB`. This is used primarily for camera stream processing. [src/video/SDL_stb.c:113-170]()

- **MJPG to NV12**: Uses `stbi__jpeg_load` with a custom `stbi__nv12` destination to decode directly into planar YUV memory. [src/video/SDL_stb.c:86-110]()
- **Intermediate Conversions**: If a non-NV12 YUV format is requested, it decodes to NV12 first and then uses `SDL_ConvertPixelsAndColorspace` for the final conversion. [src/video/SDL_stb.c:140-148]()

**Sources:** [src/video/SDL_stb.c:86-170](), [src/video/SDL_yuv.c:50-182]()

### Security and Capabilities
- **Security**: `stb_image` is a public domain image loader. SDL uses it for PNG and JPEG decoding. [src/video/stb_image.h:1-20]()
- **Limitations**: SDL's `stb` integration specifically enables `STBI_ONLY_PNG` and `STBI_ONLY_JPEG` while disabling other formats like GIF and HDR to minimize footprint. [src/video/SDL_stb.c:57-62]()

## Implementation Details

### BMP Header Parsing
The loader identifies the header version by reading the `biSize` field. It supports the legacy `BITMAPCOREHEADER` (12 bytes) and the modern `BITMAPV5HEADER` (124 bytes). [src/video/SDL_bmp.c:217-350]()

### Palette Management
For indexed BMPs (1, 4, or 8-bit), SDL creates an `SDL_Palette` and populates it with colors read from the file. [src/video/SDL_bmp.c:454-500]()

### Row Padding
BMP files require rows to be aligned to 4-byte boundaries. The loader and saver calculate padding accordingly. [src/video/SDL_bmp.c:519-525]()

**Sources:** [src/video/SDL_bmp.c:217-350](), [src/video/SDL_bmp.c:454-500](), [src/video/SDL_bmp.c:519-525]()

---

