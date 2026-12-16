<!-- source: DeepWiki mcp.deepwiki.com · repo nothings/stb · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- tools/README.footer.md
- tools/README.header.md
- tools/README.list
- tools/make_readme.c

</details>



This page provides a comprehensive introduction to the STB libraries, a collection of single-file public domain (or MIT licensed) utilities for C/C++ programming. It covers the library philosophy, organization, usage patterns, and key components.

## What are STB Libraries?

STB libraries are a collection of standalone, single-header utilities designed for simplicity and ease of integration in C/C++ projects [README.md:6-8](). Each library is self-contained in a single file and focuses on a specific functionality, requiring no additional dependencies or complex build systems [README.md:6-8]().

The libraries are primarily created by Sean T. Barrett (hence "STB"), with specific exceptions noted in the repository documentation such as `stb_dxt` by Fabian Giesen, `stb_image_resize2` and `stb_sprintf` by Jeff Roberts, and the original `stb_image_resize` by Jorge L. Rodriguez [README.md:18-20]().

## Library Organization

The STB libraries are organized into several functional categories:

**STB Library Category Mapping**
```mermaid
graph TD
    subgraph "STB_Library_Categories"
        direction TB
        
        subgraph "Audio_Processing"
            stb_vorbis_c["stb_vorbis.c"]
            stb_hexwave_h["stb_hexwave.h"]
        end
        
        subgraph "Graphics_Processing" 
            stb_image_h["stb_image.h"]
            stb_image_write_h["stb_image_write.h"]
            stb_image_resize2_h["stb_image_resize2.h"]
            stb_dxt_h["stb_dxt.h"]
        end
        
        subgraph "Text_and_Font"
            stb_truetype_h["stb_truetype.h"]
            stb_textedit_h["stb_textedit.h"]
            stb_rect_pack_h["stb_rect_pack.h"]
            stb_easy_font_h["stb_easy_font.h"]
        end
        
        subgraph "Utility_and_Math"
            stb_ds_h["stb_ds.h"]
            stb_sprintf_h["stb_sprintf.h"]
            stb_divide_h["stb_divide.h"]
            stb_leakcheck_h["stb_leakcheck.h"]
        end
        
        subgraph "Game_Dev_and_Parsing"
            stb_perlin_h["stb_perlin.h"]
            stb_tilemap_editor_h["stb_tilemap_editor.h"]
            stb_voxel_render_h["stb_voxel_render.h"]
            stb_c_lexer_h["stb_c_lexer.h"]
            stb_herringbone_wang_tile_h["stb_herringbone_wang_tile.h"]
        end
    end
```
Sources: [README.md:21-45]()

### Core Libraries

The collection contains 21 libraries totaling over 50,000 lines of C code [README.md:47-48]().

| Library | Version | Category | Purpose |
|---------|---------|----------|---------|
| `stb_image.h` | 2.30 | Graphics | Image loading/decoding: JPG, PNG, TGA, BMP, PSD, GIF, HDR, PIC [README.md:27]() |
| `stb_image_write.h` | 1.16 | Graphics | Image writing to disk: PNG, TGA, BMP [README.md:29]() |
| `stb_image_resize2.h` | 2.18b | Graphics | High-quality image resizing [README.md:30]() |
| `stb_truetype.h` | 1.26 | Graphics | Parse and rasterize TrueType fonts [README.md:28]() |
| `stb_ds.h` | 0.67 | Utility | Typesafe dynamic arrays and hash tables [README.md:33]() |
| `stb_vorbis.c` | 1.22 | Audio | Ogg Vorbis decoding [README.md:25]() |

Sources: [README.md:21-45]()

## Single-Header Design Pattern

A distinguishing feature of STB libraries is their single-header file architecture [README.md:66-69](). This design pattern makes the libraries extremely easy to integrate into any C/C++ project without build system complexity [README.md:66-69]().

**Implementation Logic Flow**
```mermaid
flowchart TD
    subgraph "Single_Header_Pattern"
        UserSource["User .c/.cpp Source File"] --> DefineMacro["#define STB_IMAGE_IMPLEMENTATION"]
        DefineMacro --> IncludeHeader["#include 'stb_image.h'"]
        
        subgraph "stb_image_h_File_Structure"
            HeaderStart["Start of File"] --> DeclSection["Public API Declarations"]
            DeclSection --> Guard{"#ifdef STB_IMAGE_IMPLEMENTATION"}
            Guard -->|Defined| ImplSection["Library Implementation Code"]
            Guard -->|Not Defined| EndFile["End of File (Header Only)"]
        end
        
        IncludeHeader --> HeaderStart
    end
```
Sources: [README.md:64-80](), [tools/README.footer.md:16-31]()

The key principles of this design pattern are:
1. **Dual-Purpose Files**: Files act as headers by default but contain the full source code [README.md:67-69]().
2. **Implementation Macros**: A specific macro (e.g., `STB_IMAGE_IMPLEMENTATION`) must be defined in **exactly one** source file to compile the executable code [README.md:71-78]().
3. **Ease of Deployment**: Eliminates the need for linking compiled `.lib` or `.a` files, which is particularly useful on Windows where standard library directories and runtime compatibility often cause issues [tools/README.footer.md:81-92]().

For detailed integration steps, see [Installation and Usage](#1.1).

Sources: [README.md:64-80](), [tools/README.footer.md:81-92]()

## Philosophy and Licensing

The STB libraries prioritize ease of use and integration over exhaustive feature sets or maximum performance [README.md:107-114]().

### Licensing
All STB libraries are dual-licensed under:
1. **Public Domain**: Unrestricted use for any purpose [LICENSE:21-31]().
2. **MIT License**: Provided for jurisdictions or legal departments that do not recognize public domain dedications [LICENSE:3-19]().

### Portability and Standards
Libraries are generally written in C for compatibility with older compilers (such as MSVC 6) and are designed to compile cleanly in both C and C++ environments [README.md:33](), [tools/README.footer.md:127-135]().

For more on the project's technical constraints, SIMD handling, and security posture, see [Design Philosophy](#1.2).

Sources: [README.md:8-9](), [LICENSE:1-37](), [tools/README.footer.md:121-135]()

## Related Pages

- **[Installation and Usage](#1.1)**: Detailed guide on implementation macros, C++ compatibility, static linkage, and the `deprecated/` directory.
- **[Design Philosophy](#1.2)**: In-depth look at licensing rationale, C89 portability, SIMD handling, security philosophy, and the `docs/` guides.
- **[Image Processing](#2)**: Overview of loading, writing, and resizing subsystems.
- **[Testing and Quality Assurance](#7)**: Information on the test suite and fuzzing infrastructure.

Sources: [README.md:54-62](), [LICENSE:1-37](), [README.md:8-9]()

---

