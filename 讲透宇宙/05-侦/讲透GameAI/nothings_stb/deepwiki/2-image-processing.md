<!-- source: DeepWiki mcp.deepwiki.com · repo nothings/stb · page 2 Image Processing · fetched 2026-11-12 -->

# Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- deprecated/stb_image_resize.h
- stb_image.h
- stb_image_resize2.h
- stb_image_resize_test/dotimings.c
- stb_image_resize_test/old_image_resize.h
- stb_image_resize_test/oldir.c
- stb_image_resize_test/stbirtest.c
- stb_image_resize_test/vf_train.c
- stb_image_write.h

</details>



This page provides an overview of the image processing capabilities in the STB library. It covers the suite of single-header libraries designed for loading, saving, resizing, and compressing images with minimal dependencies.

## Core Components

The image processing functionality in STB is divided into four main components:

1.  **Image Loading** — Loading and decoding images from various formats via `stb_image.h`.
2.  **Image Writing** — Encoding and writing images to disk via `stb_image_write.h`.
3.  **Image Resizing** — Scaling images with various filtering options via `stb_image_resize2.h`.
4.  **Texture Compression** — Compressing image data to DXT/BC formats via `stb_dxt.h`.

These components are designed to work independently but can be combined into a complete image processing pipeline.

### Natural Language to Code Entity Space: Image Pipeline

This diagram maps high-level image operations to the specific header files and API families used to implement them.

```mermaid
flowchart LR
    subgraph ImageProcessingLibraries["Image Processing Libraries"]
        direction TB
        stb_image["stb_image.h\n(stbi_load family)"]
        stb_image_write["stb_image_write.h\n(stbi_write family)"]
        stb_image_resize["stb_image_resize2.h\n(stbir_resize family)"]
        stb_dxt["stb_dxt.h\n(stb_compress_dxt family)"]
    end

    inputFile["Input File\n(JPEG, PNG, etc)"] --> stb_image
    stb_image -- "unsigned char*" --> Process["Application Logic"]
    Process -- "Raw Pixels" --> stb_image_write
    Process -- "Resampling" --> stb_image_resize --> stb_image_write
    Process -- "GPU Textures" --> stb_dxt
    stb_image_write --> outputFile["Output File"]
    stb_dxt --> compressed["DXT/BC Block"]

    Sources: [stb_image.h:1-42](), [stb_image_write.h:1-53](), [stb_image_resize2.h:1-32]()
```

Sources: [stb_image.h:1-42](), [stb_image_write.h:1-53](), [stb_image_resize2.h:1-32]()

## Image Loading (stb_image)

The `stb_image.h` library provides functionality to load images from various formats into raw pixel data. It supports standard 8-bit per channel data as well as 16-bit and floating-point (HDR) variants [stb_image.h:23-33]().

*   **Supported Formats**: JPEG (baseline/progressive), PNG (1/2/4/8/16-bit), TGA, BMP, PSD (composited), GIF, HDR, PIC, and PNM [stb_image.h:23-33]().
*   **I/O Abstraction**: Can decode from files, memory buffers, or arbitrary user-defined callbacks via `stbi_io_callbacks` [stb_image.h:38-39]().
*   **SIMD Acceleration**: Includes SSE2 (x86) and NEON (ARM) optimizations for JPEG decoding [stb_image.h:40]().

For details, see [Image Loading (stb_image)](#2.1).

Sources: [stb_image.h:19-42]()

## Image Writing (stb_image_write)

The `stb_image_write.h` library enables saving image data to disk or through a custom callback function. It is designed for simplicity rather than optimal file size compression [stb_image_write.h:17-21]().

*   **Supported Formats**: PNG, BMP, TGA, JPEG, and HDR [stb_image_write.h:45-51]().
*   **Flexible Output**: Provides `_to_func` variants for all writers to allow output to any stream via a `stbi_write_func` callback [stb_image_write.h:55-65]().
*   **Configuration**: Global variables like `stbi_write_png_compression_level` and `stbi_write_tga_with_rle` allow tuning output behavior [stb_image_write.h:67-70]().

For details, see [Image Writing (stb_image_write)](#2.2).

Sources: [stb_image_write.h:13-112]()

## Image Resizing (stb_image_resize)

The `stb_image_resize2.h` library provides high-quality image scaling, replacing the original `stb_image_resize.h` (located in `deprecated/`) with a faster, SIMD-accelerated implementation supporting SSE2, AVX, NEON, and WASM SIMD [stb_image_resize2.h:1-7](), [deprecated/stb_image_resize.h:1-3]().

*   **API Levels**: Offers "Easy", "Medium", and "Extended" complexity APIs [stb_image_resize2.h:33-36]().
*   **Alpha Awareness**: Handles alpha weighting and premultiplied alpha to prevent color bleeding at transparent edges [stb_image_resize2.h:93-117]().
*   **Filter Kernels**: Supports Box, Triangle, Cubic, Catmull-Rom, and Mitchell filters [stb_image_resize_test/stbirtest.c:252-253]().

For details, see [Image Resizing (stb_image_resize)](#2.3).

Sources: [stb_image_resize2.h:1-127](), [deprecated/stb_image_resize.h:1-15](), [stb_image_resize_test/stbirtest.c:252-253]()

## Texture Compression (stb_dxt)

The `stb_dxt.h` library provides real-time DXT/BC block compression for GPU textures.

*   **Supported Formats**: DXT1 (BC1), DXT5 (BC3), and single/dual channel BC4/BC5.
*   **Quality Modes**: Includes a high-quality refinement mode using advanced endpoint selection algorithms.
*   **Algorithm**: Uses PCA-based power iteration for endpoint selection to balance speed and quality.

For details, see [Texture Compression (stb_dxt)](#2.4).

Sources: [stb_image.h:1-42]()

## Implementation and Integration

### Library Design Pattern

All image processing libraries in STB use the single-header implementation macro pattern. This allows the user to include the header in multiple files for declarations, but generate the implementation in exactly one C/C++ file via macros like `STB_IMAGE_IMPLEMENTATION` [stb_image.h:4-13](), `STB_IMAGE_WRITE_IMPLEMENTATION` [stb_image_write.h:5-9](), and `STB_IMAGE_RESIZE_IMPLEMENTATION` [stb_image_resize2.h:9-12]().

### Data Flow Mapping

The following diagram maps the data types and function calls across the different libraries to visualize a standard processing pipeline.

```mermaid
graph TD
    subgraph DataSpace["Data Space"]
        File["Disk / Network"]
        RawPixels["unsigned char* / float*"]
        Blocks["Compressed 4x4 Blocks"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        direction TB
        stbi_load["stbi_load() / stbi_load_16()"]
        stbir_resize["stbir_resize_uint8_srgb()"]
        stbi_write["stbi_write_png() / stbi_write_jpg()"]
    end

    File --> stbi_load
    stbi_load --> RawPixels
    RawPixels --> stbir_resize
    stbir_resize --> RawPixels
    RawPixels --> stbi_write
    stbi_write --> File
    RawPixels --> stb_compress["stb_compress_dxt_block()"]
    stb_compress --> Blocks

    Sources: [stb_image.h:140-147](), [stb_image_write.h:47-51](), [stb_image_resize2.h:17-27]()
```

Sources: [stb_image.h:140-147](), [stb_image_write.h:47-51](), [stb_image_resize2.h:17-27]()

### Customization and Memory

Users can override internal memory management across these libraries by defining appropriate allocation macros prior to including implementation headers.

| Library | Malloc Macro | Free Macro | Realloc Macro |
|---------|--------------|------------|---------------|
| **stb_image** | `STBI_MALLOC` [stb_image.h:16]() | `STBI_FREE` [stb_image.h:16]() | `STBI_REALLOC` [stb_image.h:16]() |
| **stb_image_write** | `STBIW_MALLOC` [stb_image_write.h:26]() | `STBIW_FREE` [stb_image_write.h:26]() | `STBIW_REALLOC` [stb_image_write.h:26]() |
| **stb_image_resize2** | `STBIR_MALLOC` [stb_image_resize2.h:44]() | `STBIR_FREE` [stb_image_resize2.h:45]() | N/A |

Sources: [stb_image.h:15-16](), [stb_image_write.h:25-27](), [stb_image_resize2.h:43-45]()

---

