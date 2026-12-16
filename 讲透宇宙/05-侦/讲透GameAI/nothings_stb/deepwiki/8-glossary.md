<!-- source: DeepWiki mcp.deepwiki.com · repo nothings/stb · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- stb_divide.h
- stb_ds.h
- stb_dxt.h
- stb_image.h
- stb_image_write.h
- stb_rect_pack.h
- stb_sprintf.h
- stb_textedit.h
- stb_truetype.h
- stb_vorbis.c
- stb_voxel_render.h
- tests/caveview/cave_mesher.c
- tests/test_vorbis.c
- tools/README.footer.md
- tools/README.header.md

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the STB libraries. STB is a collection of single-file public domain libraries for C/C++ [README.md:3-6]().

## Core Concepts

### Single-Header Implementation
A design pattern where a library's declaration and implementation are contained within a single `.h` file. The implementation is guarded by a specific macro (e.g., `STB_IMAGE_IMPLEMENTATION`) which must be defined in exactly one C or C++ source file to instantiate the code [README.md:66-80]().

### Public Domain / MIT Dual-License
The legal framework for the STB libraries. Most files are dedicated to the public domain but also provide an MIT license for users whose legal departments require a standard open-source license [README.md:54-62]().

### STBI__CONTEXT
An internal abstraction in `stb_image.h` used to manage image data input. It allows the library to decode images from files, memory buffers, or arbitrary I/O callbacks [stb_image.h:38-39]().

### Stretchy Buffer
A common idiom in STB (and the name of a specific utility `stretchy_buffer.h`) referring to typesafe dynamic arrays in C that grow automatically. This pattern is formalized in `stb_ds.h` [stb_ds.h:3-4]().

Sources: [README.md:3-6](), [README.md:54-80](), [stb_image.h:38-39](), [stb_ds.h:3-4]()

## Graphics and Image Processing

### DXT / BC (Block Compression)
Lossy texture compression formats. `stb_dxt.h` provides real-time compression for DXT1 (BC1), DXT5 (BC3), BC4, and BC5 [stb_dxt.h:1-2](), [stb_dxt.h:58-60]().

### PCA / Power Iteration
An algorithm used in `stb_dxt.h` for endpoint selection during compression. High-quality mode (`STB_DXT_HIGHQUAL`) performs multiple refinement steps to improve visual fidelity [stb_dxt.h:23-24](), [stb_dxt.h:56]().

### Skyline Bottom-Left
The 2D rectangle packing algorithm used in `stb_rect_pack.h`. It is used to efficiently pack glyphs into a texture atlas [stb_rect_pack.h:24](), [stb_rect_pack.h:31]().

### SDF (Signed Distance Field)
A technique for rendering fonts and shapes where pixels store the distance to the nearest edge. `stb_truetype.h` can render glyphs into SDF bitmaps for high-quality scaling [stb_truetype.h:18](), [stb_truetype.h:71]().

### Voxel Meshing
The process of converting a 3D grid of "voxels" into a triangle mesh. `stb_voxel_render.h` implements this, including visibility culling and ambient occlusion [stb_voxel_render.h:13-17]().

### Code Entity Association: Image Pipeline
The following diagram bridges the natural language concepts of image loading to the internal code entities in `stb_image.h`.

```mermaid
graph TD
    UserRequest["User Request"] --> stbi_load["stbi_load()"]
    stbi_load --> stbi__load_main["stbi__load_main()"]
    stbi__load_main --> stbi__get_context["stbi__get_context()"]
    stbi__get_context --> stbi__context["stbi__context"]
    stbi__context --> JPEGDecoder["JPEG Decoder"]
    stbi__context --> PNGDecoder["PNG Decoder"]
    stbi__context --> BMPDecoder["BMP Decoder"]
    
    subgraph stb_image_internals["stb_image.h Entities"]
        stbi_load
        stbi__load_main
        stbi__context
    end
```
Sources: [stb_dxt.h:1-2](), [stb_dxt.h:23-24](), [stb_dxt.h:56](), [stb_dxt.h:58-60](), [stb_rect_pack.h:24](), [stb_rect_pack.h:31](), [stb_truetype.h:18](), [stb_truetype.h:71](), [stb_voxel_render.h:13-17](), [stb_image.h:38-40](), [stb_image.h:141-146]()

## Audio Processing

### Floor 0 / Floor 1
In Ogg Vorbis, the "floor" represents the spectral envelope of the audio. `stb_vorbis.c` supports Floor 1 but not the obsolete Floor 0 [stb_vorbis.c:16]().

### Pushdata vs. Pulldata API
Two different ways to interface with the Vorbis decoder. The Pulldata API is used when the decoder can request more data from a file/buffer; the Pushdata API is used when the application "pushes" chunks of an Ogg stream to the decoder as they become available [stb_vorbis.c:172-181]().

Sources: [stb_vorbis.c:16](), [stb_vorbis.c:172-181]()

## Data Structures (`stb_ds.h`)

### Hidden Header
`stb_ds.h` dynamic arrays use a "pointer-to-data" approach where metadata (length, capacity) is stored in a hidden header immediately preceding the memory address returned to the user [stb_ds.h:73-77]().

### SipHash
A family of pseudorandom functions used for secure hashing. `stb_ds.h` uses a weakened variant by default for speed but can be configured to use `SipHash-2-4` for security against hash-flooding attacks [stb_ds.h:34-42]().

### Code Entity Association: Dynamic Arrays
This diagram shows how user-facing macros map to the underlying memory management in `stb_ds.h`.

```mermaid
graph LR
    UserArray["User Array (T*)"] -- "arrput()" --> stbds_arrputp["stbds_arrputp()"]
    stbds_arrputp -- "Check Capacity" --> stbds_arrmrow["stbds_arrmrow()"]
    stbds_arrmrow -- "Realloc" --> STBDS_REALLOC["STBDS_REALLOC"]
    UserArray -- "arrlen()" --> stbds_header["stbds_header()"]
    
    subgraph stb_ds_internals["stb_ds.h Internals"]
        stbds_arrputp
        stbds_arrmrow
        stbds_header
    end
```
Sources: [stb_ds.h:34-46](), [stb_ds.h:73-77](), [stb_ds.h:85-100]()

## UI and Text Editing

### STB_TexteditState
The primary structure in `stb_textedit.h` that tracks cursor position, selection, and undo/redo history for a text widget [stb_textedit.h:72-76]().

### Row Layout (STB_TEXTEDIT_LAYOUTROW)
A user-provided callback for `stb_textedit.h` that calculates the visual layout of a line, enabling the library to handle multi-line text navigation and word-wrapping [stb_textedit.h:126-127]().

Sources: [stb_textedit.h:72-76](), [stb_textedit.h:126-127]()

## Utility Jargon

### SI Suffixes
Formatting extension in `stb_sprintf.h` using the `%$` specifier to automatically convert numbers to human-readable strings with metric suffixes (e.g., "k", "M", "G") [stb_sprintf.h:108-114]().

### Double-Double Precision
An internal floating-point representation in `stb_sprintf.h` using two doubles to achieve ~105 bits of precision, ensuring round-trip perfect float-to-ASCII conversion [stb_sprintf.h:88-91]().

### Stride
In `stb_image_write.h`, the distance in bytes from the first byte of a row of pixels to the first byte of the next row. This allows writing sub-rectangles of larger images [stb_image_write.h:85-87](), [stb_image_write.h:92-94]().

Sources: [stb_sprintf.h:88-91](), [stb_sprintf.h:108-114](), [stb_image_write.h:85-87](), [stb_image_write.h:92-94]()

## Summary of Terms

| Term | Relevant File | Key Struct/Function |
| :--- | :--- | :--- |
| **Glyph Index** | `stb_truetype.h` | `stbtt_FindGlyphIndex` [stb_truetype.h:158-160]() |
| **Oversampling** | `stb_truetype.h` | `stbtt_PackSetOversampling` [stb_truetype.h:110]() |
| **Tombstone** | `stb_ds.h` | Internal hash map deletion marker |
| **Linear/sRGB** | `stb_image_resize2.h` | `stbir_resize_uint8_srgb` [README.md:30]() |
| **Leak Dump** | `stb_leakcheck.h` | `stb_leakcheck_dumpmem` [README.md:44]() |
| **Baseline** | `stb_truetype.h` | Vertical coordinate 0 for glyph shapes [stb_truetype.h:161-163]() |
| **Codepoint** | `stb_truetype.h` | Unicode character ID [stb_truetype.h:149-153]() |

Sources: [stb_truetype.h:110](), [stb_truetype.h:149-163](), [README.md:30](), [README.md:44]()