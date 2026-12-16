# Page: Overview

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

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- deprecated/stb.h
- deprecated/stb_image.c
- tools/README.footer.md
- tools/README.header.md

</details>



This page provides detailed instructions on how to integrate STB libraries into your projects. It covers the single-header file design pattern, explains the implementation macro system, C vs C++ compatibility, static linkage options, and the organization of legacy versions in the `deprecated/` directory.

## Overview of the Single-Header Library Design

STB libraries are primarily designed as single-header files to simplify integration and deployment. Each library (with the exception of `stb_vorbis.c` [stb_vorbis.c:1-25]()) consists of a single `.h` file containing both the API declarations and the implementation code [README.md:66-69]().

### Header Structure and Data Flow

The following diagram illustrates how the single-header pattern separates the interface from the implementation using the preprocessor.

```mermaid
flowchart TD
    subgraph "Single-Header Library: stb_image.h"
        direction TB
        API["API Section: Function Prototypes, Structs & Enums"]
        
        subgraph "Implementation Guard"
            MacroCheck{"#ifdef STB_IMAGE_IMPLEMENTATION"}
            IMPL["Implementation Section: Function Definitions, Internal Helpers"]
        end
        
        API --> MacroCheck
        MacroCheck -->|"Defined"| IMPL
        MacroCheck -->|"Not Defined"| Skip["End of File"]
    end

    subgraph "Application Code"
        FileA["main.c #include 'stb_image.h'"]
        FileB["stb_impl.c #define STB_IMAGE_IMPLEMENTATION #include 'stb_image.h'"]
    end

    FileA -.->|"Includes API only"| API
    FileB -.->|"Includes API + Code"| IMPL
```

Sources: [README.md:66-80](), [deprecated/stb_image.c:67-74]()

## Basic Installation

Integration requires no build system configuration or external dependencies. Simply copy the header file into your project [README.md:66-67]().

1. **Download**: Obtain the header (e.g., `stb_image.h`, `stb_ds.h`) from the repository.
2. **Include**: Add the file to your source tree.
3. **Instantiate**: Create the implementation in **exactly one** C or C++ source file, preferably one that is not edited frequently to minimize recompilation times [README.md:71-73]().

### The Implementation Macro
To generate the executable code, you must define a specific macro before the `#include` statement. The correct macro is typically documented at the top of each file [README.md:80]().

| Library | Implementation Macro | Source Reference |
| :--- | :--- | :--- |
| `stb_image.h` | `STB_IMAGE_IMPLEMENTATION` | [README.md:77-78]() |
| `stb_ds.h` | `STB_DS_IMPLEMENTATION` | [README.md:33]() |
| `stb_truetype.h` | `STB_TRUETYPE_IMPLEMENTATION` | [README.md:28]() |
| `stb_image_resize2.h` | `STB_IMAGE_RESIZE_IMPLEMENTATION` | [README.md:30]() |
| `stb_hexwave.h` | `STB_HEXWAVE_IMPLEMENTATION` | [stb_hexwave.h:1-26]() |
| `stb.h` (legacy) | `STB_DEFINE` | [deprecated/stb.h:13-19]() |

Sources: [README.md:71-80](), [deprecated/stb.h:13-19](), [stb_hexwave.h:1-26]()

## C vs C++ Compatibility

STB libraries are written in C but are explicitly designed to be compatible with C++ compilers [README.md:6-7](). 

- **C Usage**: Libraries are primarily written in C to ensure ease of use from other languages and compatibility with older compilers like MSVC 6 [tools/README.footer.md:127-135]().
- **C++ Usage**: Libraries like `stb_ds.h` are designed as typesafe containers for C that will compile cleanly in C++ [README.md:33]().

In C++ projects, the implementation should still be created in a single `.cpp` file:
```cpp
// stb_impl.cpp
#define STB_IMAGE_IMPLEMENTATION
#include "stb_image.h" 
```

Sources: [README.md:6-7](), [README.md:33](), [tools/README.footer.md:127-135]()

## Linkage and Static Options

By default, the implementation functions have external linkage. This allows you to include the header in multiple files for API access while the implementation resides in one object file.

### Static Linkage
Some libraries allow for static linkage to limit the scope of the STB functions to a single translation unit. This is often achieved by defining a `_STATIC` macro (e.g., `STB_IMAGE_STATIC` or `RR_SPRINTF_STATIC`) which prefixes function definitions with `static` [deprecated/rrsprintf.h:114-125]().

### Customizing Memory Allocation
Many libraries allow overriding the standard library's `malloc`, `realloc`, and `free` by defining macros before the implementation include. For example, `stb_image` uses `STBI_MALLOC` and related macros [deprecated/stb_image.c:20-22]().

```c
#define STBI_MALLOC(sz)    my_malloc(sz)
#define STBI_REALLOC(p,sz) my_realloc(p,sz)
#define STBI_FREE(p)       my_free(p)
#define STB_IMAGE_IMPLEMENTATION
#include "stb_image.h"
```

Sources: [deprecated/stb_image.c:20-22](), [deprecated/rrsprintf.h:114-125](), [deprecated/stb.h:121-127]()

## Legacy and Deprecated Versions

The `deprecated/` directory contains older versions of libraries or monolithic headers that have been superseded by modern, specialized headers.

### `deprecated/stb.h`
This was the original "Sean's Tool Box" monolithic header. It used the macro `#define STB_DEFINE` to instantiate its utilities [deprecated/stb.h:1-19](). It contains a vast array of utilities (string handling, dictionary types, file I/O) that have since been split into individual files like `stb_ds.h` or `stb_sprintf.h` [deprecated/stb.h:47-53]().

### `deprecated/stb_image.c`
Earlier versions of `stb_image` were provided as a `.c` file. To use it as a header, users were historically instructed to define `STBI_HEADER_FILE_ONLY` [deprecated/stb_image.c:70-72](). Modern usage of `stb_image.h` is the standard.

### `deprecated/rrsprintf.h`
An older version of the sprintf replacement, originally titled `rrsprintf` by Jeff Roberts [deprecated/rrsprintf.h:1-12](). This has been succeeded by the modern `stb_sprintf.h`.

```mermaid
graph LR
    subgraph "Modern Repository"
        DS["stb_ds.h"]
        IMG["stb_image.h"]
        SPR["stb_sprintf.h"]
    end
    
    subgraph "deprecated/ Directory"
        OLD_STB["stb.h Monolithic"]
        OLD_IMG["stb_image.c"]
        OLD_SPR["rrsprintf.h"]
    end
    
    OLD_STB -.->|"Refactored into"| DS
    OLD_STB -.->|"Refactored into"| SPR
    OLD_IMG -.->|"Converted to header-only"| IMG
    OLD_SPR -.->|"Renamed/Updated to"| SPR
```

Sources: [deprecated/stb.h:1-22](), [deprecated/stb_image.c:1-34](), [deprecated/rrsprintf.h:1-12]()

## SIMD and GCC Considerations

When using `stb_image.h`, the library can utilize SSE2 instructions. However, due to the single-header nature, runtime CPU detection is not supported for GCC-based compilers [README.md:91-105]().

- **SSE2 Support**: stb_image will use SSE2 if compiled with `-msse2` [README.md:93-94]().
- **GCC Limitations**: Because runtime detection typically requires multiple source files for different CPU configurations, and STB is header-only, it compiles only one variation [README.md:98-100]().

Sources: [README.md:91-105](), [tools/README.footer.md:42-57]()

---

# Page: Design Philosophy

# Design Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/1-stb_image-doesn-t-load-specific-image-correctly.md
- .github/ISSUE_TEMPLATE/2-bug_report.md
- .github/ISSUE_TEMPLATE/3-feature_request.md
- CONTRIBUTING.md
- docs/other_libs.md
- docs/stb_howto.txt
- docs/why_public_domain.md

</details>



This document explains the core design principles, implementation patterns, licensing rationale, portability rules, security philosophy, and contribution governance that underpin the STB single-file libraries. These principles guide how the libraries are structured, distributed, and integrated into user projects [docs/stb_howto.txt:5-7](). For specific details on integrating the libraries into your project, see [Installation and Usage](#1.1).

## Single-Header Library Architecture

STB libraries follow a distinctive single-file library pattern that makes them uniquely easy to deploy, integrate, and maintain in projects [docs/stb_howto.txt:1-7](). This architecture is a deliberate design choice to reduce friction for users across three vectors: easy to build, easy to invoke, and easy to deploy [docs/stb_howto.txt:127-134]().

### Natural Language to Code Entity: Implementation Pattern
The following diagram maps the conceptual "Single-Header" requirement to the specific code entities used to achieve it.

```mermaid
flowchart TB
    subgraph Natural_Language_Space
        A1["Concept: Single-File Distribution"]
        A2["Concept: Optional Implementation"]
        A3["Concept: Header-only Declarations"]
    end

    subgraph Code_Entity_Space
        direction TB
        B1["stb_image.h / stb_vorbis.c"]
        B2["#define STB_IMAGE_IMPLEMENTATION"]
        B3["#ifndef STBI_H_INCLUDE_STB_IMAGE_H"]
        
        B1 --- B3
        B1 --- B2
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
```
Sources: [docs/stb_howto.txt:1-27]()

## Key Design Principles

The STB libraries are built around a set of core principles that prioritize simplicity, ease of use, and minimal friction for developers [docs/stb_howto.txt:5-7]().

| Design Principle | Description | Benefit |
|-----------------|-------------|---------|
| Single-file distribution | Both API and implementation in one file | No complex build system or dependency management [docs/stb_howto.txt:57-63] |
| Implementation macro | Conditional compilation with `STB_*_IMPLEMENTATION` | Include in multiple files but compile once [docs/stb_howto.txt:9-27] |
| Minimal dependencies | Rely only on C standard library | Maximum portability across platforms [docs/stb_howto.txt:29-32] |
| Portability (C89/C90) | Written in C89-compliant C | Compatible with ancient and modern compilers [CONTRIBUTING.md:44-46] |
| Public domain licensing | Dual-licensed as public domain and MIT fallback | Minimal legal friction for users [docs/why_public_domain.md:6-21] |
| Function namespacing | Consistent prefix naming conventions | Avoids symbol conflicts with user code [docs/stb_howto.txt:93-112] |

Sources: [docs/stb_howto.txt:5-49](), [docs/stb_howto.txt:93-112](), [CONTRIBUTING.md:44-46]()

## Implementation Macro Pattern

Each STB library uses a consistent pattern for selective implementation that allows the header to be included in multiple files while ensuring the implementation is compiled only once [docs/stb_howto.txt:9-27]().

```mermaid
sequenceDiagram
    participant AppH as "Application Header Files"
    participant AppC as "Application Implementation File"
    participant StbH as "STB Library Header"
    
    Note over AppH,StbH: Header-only mode (declarations only)
    AppH->>StbH: #include "stb_*.h"
    StbH-->>AppH: Return function declarations
    
    Note over AppC,StbH: Implementation mode
    AppC->>AppC: #define STB_*_IMPLEMENTATION
    AppC->>StbH: #include "stb_*.h"
    StbH-->>AppC: Compile full implementation
    
    Note over AppH,AppC: The implementation is compiled only once<br>but can be used from anywhere
```
Sources: [docs/stb_howto.txt:9-27]()

## Function Namespacing Pattern

STB libraries use a consistent function naming approach to avoid symbol collisions with user code and clearly distinguish between public API and internal implementation details [docs/stb_howto.txt:93-98]().

*   **Public API**: Uses a library-specific prefix (e.g., `stbi_` for `stb_image.h` or `stbtt_` for `stb_truetype.h`) [docs/stb_howto.txt:100-102]().
*   **Private Helpers**: Uses a double underscore after the prefix (e.g., `stbi__` or `stbtt__`) to minimize collision risk with user wrappers [docs/stb_howto.txt:102-107]().

Sources: [docs/stb_howto.txt:93-122]()

## Licensing Rationale

STB libraries use a public-domain-first approach designed to minimize legal friction [docs/why_public_domain.md:6-21](). The primary rationale for public domain is to maximize usage by removing attribution requirements and "viral" license concerns [docs/why_public_domain.md:6-21]().

| License Type | Description | When to Use |
|--------------|-------------|------------|
| **Public Domain** | No copyright, freely usable for any purpose | Default option for most users [docs/why_public_domain.md:6-12] |
| **Dual-License Fallback** | Perpetual, irrevocable license to copy/modify/publish | When public domain is legally unrecognized [docs/why_public_domain.md:98-102] |

Public domain declarations are placed at the top of files, often accompanied by a dual-license fallback clause for jurisdictions where pure public domain is unrecognized [docs/why_public_domain.md:98-106]().

Sources: [docs/why_public_domain.md:1-117](), [docs/stb_howto.txt:125-185]()

## Portability and SIMD Handling

STB prioritizes compilation simplicity and broad compiler compatibility.

*   **C89/C90 Compatibility**: Code must compile as both C and C++. Variable declarations must be placed at the start of code blocks to support pre-C99 compilers [CONTRIBUTING.md:44-46]().
*   **Static Implementation Support**: Libraries provide macros that make function declarations and definitions `static`, allowing multiple versions or multiple inclusions without symbol collisions [docs/stb_howto.txt:60-71]().
*   **SIMD (SSE2)**: Handled via compile-time flags rather than runtime detection to maintain the single-file packaging philosophy without complex multi-file build setups.

Sources: [CONTRIBUTING.md:44-46](), [docs/stb_howto.txt:60-71]()

## Security Philosophy and No-New-Formats Policy

The project acknowledges that security-relevant bugs are investigated publicly, and fixes may take time given the scope of maintaining numerous libraries [CONTRIBUTING.md:34-38](). 

### Natural Language to Code Entity: Security Controls
The following diagram maps security and maintenance goals to the specific project policies and files that enforce them.

```mermaid
flowchart TD
    subgraph Natural_Language_Space
        S1["Goal: Minimize Attack Surface"]
        S2["Goal: Vulnerability Triage"]
        S3["Goal: Human-Driven Contributions"]
    end

    subgraph Code_Entity_Space
        P1["Policy: CONTRIBUTING.md (No New Formats)"]
        P2["Policy: CONTRIBUTING.md (No LLMs / AI)"]
        P3["Process: Issue Templates & Security Triage"]
        U1["stb_image.h (Secured Pipeline)"]
    end

    S1 --> P1
    S1 --> U1
    S2 --> P3
    S3 --> P2
```
Sources: [CONTRIBUTING.md:1-15](), [CONTRIBUTING.md:23-53](), [.github/ISSUE_TEMPLATE/2-bug_report.md:10-12]()

*   **No-New-Formats Policy**: New file formats are generally rejected for `stb_image.h` to avoid increasing the attack surface as the focus shifts toward securing the existing codebase [CONTRIBUTING.md:49-53]().
*   **Bug Prioritization**: Responsiveness prioritizes crashes, security issues in `stb_image`, general bugs, security concerns in other libraries, warnings, and finally enhancements [CONTRIBUTING.md:23-32]().

Sources: [CONTRIBUTING.md:23-53]()

## Contribution Governance and AI Policy

The repository enforces strict guidelines regarding contributions to preserve code quality and clarity.

*   **AI and LLM Prohibition**: Code, documentation, pull requests, and bug reports generated by LLMs or generative AI are strictly forbidden [CONTRIBUTING.md:1-15](), [.github/ISSUE_TEMPLATE/2-bug_report.md:10-12](). Contributors must write issues and PRs themselves in English [CONTRIBUTING.md:11-12]().
*   **Pull Request Standards**: Contributors must use dedicated feature branches, avoid updating version numbers within files to prevent merge conflicts, and ensure C/C++ compatibility [CONTRIBUTING.md:41-46]().

Sources: [CONTRIBUTING.md:1-15](), [CONTRIBUTING.md:41-47](), [.github/ISSUE_TEMPLATE/2-bug_report.md:10-12]()

## Memory Allocation Philosophy

STB libraries balance ease of use with the needs of embedded developers who may avoid `malloc` [docs/stb_howto.txt:51-58]().

*   **Avoid Malloc Where Feasible**: While complex features like font rendering or image decoding often require dynamic allocation, libraries attempt to minimize unnecessary heap usage [docs/stb_howto.txt:51-58]().
*   **Custom Allocator Macros**: Standard library allocation calls are wrapped in configurable macros (e.g., `STBI_MALLOC`, `STBI_FREE`), enabling users to substitute custom allocators or context-passing memory hooks [docs/stb_howto.txt:40-49]().

Sources: [docs/stb_howto.txt:40-58]()

## Tradeoffs and Limitations

The philosophy acknowledges that integration ease supersedes absolute performance or exhaustive feature sets [docs/stb_howto.txt:127-136]().

| Feature | Tradeoff | STB Approach |
|---------|----------|--------------|
| **Performance vs. Integration** | Simplicity over micro-optimizations | Favors single-file inclusion over complex multi-file build architectures [docs/stb_howto.txt:127-136] |
| **Feature Coverage** | Common-case completeness vs. edge cases | Implements core specifications; omits obscure or proprietary format extensions [CONTRIBUTING.md:49-53] |

Sources: [docs/stb_howto.txt:127-136](), [CONTRIBUTING.md:49-53]()

---

# Page: Image Processing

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

# Page: Image Loading (stb_image)

# Image Loading (stb_image)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_image.h
- stb_image_write.h
- tests/image_test.c
- tests/stb.c
- tests/stb_cpp.cpp

</details>



This document provides a detailed reference for the `stb_image.h` library, which enables loading and decoding images in various formats into raw pixel data. For information about writing images to files, see Image Writing (stb_image_write).

## Overview

`stb_image` is a single-header, public domain image loader designed with simplicity, portability, and ease of integration as primary goals. It provides functions to load many common image formats, converting them to raw pixel data in memory.

```mermaid
graph TD
    subgraph "stb_image Loading Workflow"
        InputSource["Image Source<br>(File/Memory/Callbacks)"] --> Loader["stbi_load() / stbi_load_from_memory()"]
        Loader --> FormatDetection["stbi__decode_main()"]
        FormatDetection --> Decoder["Format-Specific Decoder<br>(stbi__jpeg_load, stbi__png_load, etc)"]
        Decoder --> PixelData["Raw Pixel Data<br>(8-bit, 16-bit, or float)"]
    end
```

Sources: [stb_image.h:1-38](), [stb_image.h:133-146]()

## Setting Up

### Installation

```c
// In exactly one C or C++ file in your project:
#define STB_IMAGE_IMPLEMENTATION
#include "stb_image.h"

// In any other files that need to use the library:
#include "stb_image.h"
```

No external dependencies are required. The library uses standard C library functions. Memory allocation can be overridden by defining `STBI_MALLOC`, `STBI_REALLOC`, and `STBI_FREE`.

Sources: [stb_image.h:4-17]()

### Basic Usage Example

```c
// Load an image file with 4 desired channels (RGBA)
int width, height, channels_in_file;
unsigned char *image = stbi_load(
    "image.png",       // filename
    &width,            // output for width
    &height,           // output for height
    &channels_in_file, // output for original channels in file
    4                  // desired number of channels
);

// Use the image data...

// Free the memory when done
stbi_image_free(image);
```

Sources: [stb_image.h:139-146]()

## Supported Image Formats

`stb_image` supports a wide range of common image formats:

| Format | Components | Bit Depths | Notes |
|--------|------------|------------|-------|
| JPEG   | Grayscale, RGB | 8-bit | Baseline & progressive (no 12-bit/arithmetic coding) [stb_image.h:23]() |
| PNG    | Grayscale, GA, RGB, RGBA | 1/2/4/8/16-bit | Full support including alpha and iPhone variants [stb_image.h:24]() |
| TGA    | Grayscale, RGB, RGBA | 8/16-bit | RLE & non-RLE supported [stb_image.h:26]() |
| BMP    | RGB | 1/4/8/24/32-bit | Non-RLE formats; 1-bit support added in v2.17 [stb_image.h:27]() |
| PSD    | RGB | 8/16-bit | Composited view only, no extra channels [stb_image.h:28]() |
| GIF    | RGBA | 8-bit | Always reports as 4-channel; animated GIF via specific API [stb_image.h:30]() |
| HDR    | RGB | 32-bit float | Radiance rgbE format [stb_image.h:31]() |
| PIC    | RGB | 8-bit | Softimage PIC [stb_image.h:32]() |
| PNM    | Grayscale, RGB | 8/16-bit | PPM and PGM binary only [stb_image.h:33]() |

Sources: [stb_image.h:23-34](), [stb_image.h:64-75]()

## Core API and I/O Abstraction

### The `stbi__context` Structure

All loading functions internally initialize an `stbi__context` struct. This structure abstracts the input source, whether it be a file pointer, a memory buffer, or custom user callbacks (`stbi_io_callbacks`).

```mermaid
classDiagram
    class "stbi__context" {
        +stbi_io_callbacks callback
        +void* io_user_data
        +int read_from_callbacks
        +stbi_uc* img_buffer
        +stbi_uc* img_buffer_end
        +stbi_uc* img_buffer_original
        +stbi_uc* img_buffer_original_end
    }
    class "stbi_io_callbacks" {
        +int (*read)(void* user, char* data, int size)
        +void (*skip)(void* user, int n)
        +int (*eof)(void* user)
    }
    "stbi__context" *-- "stbi_io_callbacks"
```

Sources: [stb_image.h:38-39](), [stb_image.h:411-416](), [stb_image.h:1051-1065]()

### Loading Functions

#### 8-bit Functions
```c
unsigned char *stbi_load(char const *filename, int *x, int *y, int *channels_in_file, int desired_channels);
unsigned char *stbi_load_from_memory(stbi_uc const *buffer, int len, int *x, int *y, int *channels_in_file, int desired_channels);
unsigned char *stbi_load_from_callbacks(stbi_io_callbacks const *clbk, void *user, int *x, int *y, int *channels_in_file, int desired_channels);
```

#### 16-bit and Float Functions
For high-precision data (PNG, PSD, PNM) or high-dynamic range (HDR):
```c
stbi_us *stbi_load_16(char const *filename, int *x, int *y, int *channels_in_file, int desired_channels);
float   *stbi_loadf(char const *filename, int *x, int *y, int *channels_in_file, int desired_channels);
```

Sources: [stb_image.h:423-464](), [stb_image.h:1367-1490]()

## Internal Decoder Pipelines

### JPEG Decoder Pipeline
The JPEG decoder supports baseline and progressive files through a standard pipeline:
1. **Marker Parsing**: Identifying SOF, DHT, DQT, and SOS markers.
2. **Huffman Decoding**: Fast decoding using lookup tables.
3. **IDCT**: Inverse Discrete Cosine Transform.
4. **SIMD Acceleration**: On x86/x64 (SSE2) and ARM (NEON), color conversion and IDCT are accelerated via functions like `stbi__YCbCr_to_RGB_sse2` [tests/image_test.c:34]().

Sources: [stb_image.h:23](), [stb_image.h:40-41](), [tests/image_test.c:33-34]()

### PNG and ZLIB Subsystem
The PNG decoder handles 1/2/4/8/16-bit depths.
- **ZLIB**: Includes a built-in bit-stream and Huffman-based ZLIB decompressor.
- **Paeth Filter**: Uses an optimized Paeth predictor for scanline reconstruction.
- **iPhone PNG**: Supports the `CgBI` chunk variant used by Apple (premultiplied alpha and BGR pixel ordering).

Sources: [stb_image.h:24-28](), [tests/image_test.c:118-155]()

## Error Handling

`stb_image` uses a thread-local failure reason string. If any loading function returns `NULL`, the error description can be retrieved via `stbi_failure_reason()`.

```c
if (data == NULL) {
    fprintf(stderr, "Error loading image: %s\n", stbi_failure_reason());
}
```

Sources: [stb_image.h:57](), [stb_image.h:488](), [stb_image.h:972-975]()

## Configuration Options

| Macro | Description |
|-------|-------------|
| `STBI_NO_STDIO` | Removes dependency on `stdio.h` and disables file-based loading functions [stb_image.h:38](). |
| `STBI_ONLY_PNG` | Disables all decoders except PNG to minimize binary footprint [stb_image.h:330](). |
| `STBI_MAX_DIMENSIONS` | Limits maximum image width/height to prevent out-of-memory or denial-of-service issues. |
| `STBI_WINDOWS_UTF8` | Enables UTF-8 encoded filename support on Windows platforms [stb_image.h:61](). |

Sources: [stb_image.h:38](), [stb_image.h:61](), [stb_image.h:330-368]()

## Relationship with Other STB Libraries

```mermaid
flowchart LR
    subgraph "STB Image Processing Pipeline"
        stb_image["stb_image.h<br>stbi_load()"] --> PixelData["Raw Pixel Data"]
        
        PixelData --> stb_image_resize["stb_image_resize2.h<br>stbir_resize_uint8_linear()"]
        PixelData --> CustomLogic["Custom Processing Logic"]
        PixelData --> stb_dxt["stb_dxt.h<br>stb_compress_dxt_block()"]
        
        stb_image_resize --> ResizedData["Resized Pixel Data"]
        CustomLogic --> ProcessedData["Processed Pixel Data"]
        
        ResizedData --> stb_image_write["stb_image_write.h<br>stbi_write_png()"]
        ProcessedData --> stb_image_write
    end
```

Sources: [stb_image_write.h:44-52](), [tests/image_test.c:106-111]()

---

# Page: Image Writing (stb_image_write)

# Image Writing (stb_image_write)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- stb_image.h
- stb_image_write.h
- tests/Makefile
- tests/image_write_test.c

</details>



This document covers the `stb_image_write` library (`stb_image_write.h`), a single-header utility for writing image files in various formats (`PNG`, `BMP`, `TGA`, `JPEG`, and `HDR`) directly to C `stdio` streams or custom memory callbacks. This library is designed for compactness and simplicity rather than optimal file size compression [stb_image_write.h:1-21](). For information about loading images, see Image Loading (stb_image).

## Overview

`stb_image_write` provides straightforward entry points to encode raw pixel arrays into compressed or structured image formats [stb_image_write.h:43-52](). It manages memory allocation, scanline filtering, RLE packing, and baseline JPEG quantization internally.

### System Architecture
The following diagram illustrates the relationship between user data, the high-level API functions, format-specific encoders, and output mechanisms.

**Image Writing Data Flow**
```mermaid
graph TD
    subgraph "stb_image_write.h API"
        direction TB
        Data["Raw Pixel Data (void*)"] --> WriteAPI["stbi_write_format()"]
        
        subgraph "Format Encoders"
            PNG["stbi_write_png / to_func"]
            BMP["stbi_write_bmp / to_func"]
            TGA["stbi_write_tga / to_func"]
            JPG["stbi_write_jpg / to_func"]
            HDR["stbi_write_hdr / to_func"]
        end
        
        WriteAPI --> PNG
        WriteAPI --> BMP
        WriteAPI --> TGA
        WriteAPI --> JPG
        WriteAPI --> HDR
    end

    subgraph "Output Abstraction"
        PNG & BMP & TGA & JPG & HDR --> Context["stbi__write_context"]
        Context --> Func["stbi_write_func callback"]
        Func --> File["stdio (fwrite)"]
        Func --> Custom["User Memory / Stream"]
    end

    subgraph "Global Configuration State"
        Flip["stbi_flip_vertically_on_write"]
        PNG_Lvl["stbi_write_png_compression_level"]
        TGA_RLE["stbi_write_tga_with_rle"]
        PNG_Filter["stbi_write_force_png_filter"]
    end
    
    Flip --> WriteAPI
    PNG_Lvl --> PNG
    TGA_RLE --> TGA
    PNG_Filter --> PNG
```
Sources: [stb_image_write.h:45-71](), [stb_image_write.h:53]()

## Integration and Configuration

Like all STB libraries, `stb_image_write` uses a single-header design pattern. To create the implementation, define `STB_IMAGE_WRITE_IMPLEMENTATION` in exactly one C or C++ file before including the header [stb_image_write.h:5-9]().

```c
#define STB_IMAGE_WRITE_IMPLEMENTATION
#include "stb_image_write.h"
```

### Configuration Macros
- `STBIW_ASSERT(x)`: Replaces `assert.h` assertions [stb_image_write.h:25]()
- `STBIW_MALLOC`, `STBIW_REALLOC`, `STBIW_FREE`: Override default heap memory management [stb_image_write.h:26-27]()
- `STBIW_MEMMOVE`: Replaces `memmove()` [stb_image_write.h:28]()
- `STBIW_ZLIB_COMPRESS`: Provide a custom zlib-style function for PNG compression [stb_image_write.h:29-31]()
- `STBIW_WINDOWS_UTF8`: Enable UTF-8 filename support on Windows [stb_image_write.h:37-41]()
- `STBI_WRITE_NO_STDIO`: Disables `stdio.h` dependency, removing file-based functions and HDR writing [stb_image_write.h:73-75]()

Sources: [stb_image_write.h:25-41](), [stb_image_write.h:73-75]()

## Supported Formats and Functions

The library provides two parallel API sets: file-based functions taking a filename string, and callback-based functions (`_to_func`) accepting an arbitrary write function and user context [stb_image_write.h:45-63]().

| Format | File Function | Callback Function | Data Type |
|--------|---------------|-------------------|-----------|
| **PNG** | `stbi_write_png` | `stbi_write_png_to_func` | 8-bit unsigned char [stb_image_write.h:47](), [stb_image_write.h:58]() |
| **BMP** | `stbi_write_bmp` | `stbi_write_bmp_to_func` | 8-bit unsigned char [stb_image_write.h:48](), [stb_image_write.h:59]() |
| **TGA** | `stbi_write_tga` | `stbi_write_tga_to_func` | 8-bit unsigned char [stb_image_write.h:49](), [stb_image_write.h:60]() |
| **JPEG** | `stbi_write_jpg` | `stbi_write_jpg_to_func` | 8-bit unsigned char [stb_image_write.h:50](), [stb_image_write.h:62]() |
| **HDR** | `stbi_write_hdr` | `stbi_write_hdr_to_func` | 32-bit float [stb_image_write.h:51](), [stb_image_write.h:61]() |

Sources: [stb_image_write.h:45-63]()

### Image Data Layout and Stride
Images are stored as a 2D rectangle of pixels from left-to-right, top-to-bottom. Each pixel contains `comp` channels interleaved as:
- `1`: Y (Monochrome)
- `2`: YA (Monochrome, Alpha)
- `3`: RGB
- `4`: RGBA [stb_image_write.h:79-84]()

For PNG writing, `stride_in_bytes` specifies the byte distance from the start of one row to the start of the next, enabling sub-rectangle extraction from larger buffers [stb_image_write.h:85-94](). Other formats require tightly packed rows [stb_image_write.h:95-97]().

Sources: [stb_image_write.h:79-97]()

## Implementation Details

### Output Abstraction and Callbacks
Writers interact with output destinations through an internal context structure wrapping a callback function pointer [stb_image_write.h:64-65]().

**Code Entity Mapping: Output Abstraction**
```mermaid
classDiagram
    class stbi__write_context {
        +stbi_write_func* func
        +void* context
        +unsigned char buffer[64]
    }
    class stbi_write_func {
        <<callback>>
        +void write_function(void* context, void* data, int size)
    }
    class stbi__stdio_write {
        +fwrite(data, 1, size, (FILE*)context)
    }
    stbi__write_context --> stbi_write_func : "invokes"
    stbi_write_func <|-- stbi__stdio_write : "implemented by"
```
Sources: [stb_image_write.h:64-65]()

### Format-Specific Encoders

**Code Entity Mapping: Encoders and Global Controls**
```mermaid
graph TD
    subgraph "Global Controls"
        A["stbi_write_tga_with_rle"]
        B["stbi_write_png_compression_level"]
        C["stbi_write_force_png_filter"]
        D["stbi_flip_vertically_on_write"]
    end

    subgraph "Encoder Functions"
        E["stbi_write_png_to_func"]
        F["stbi_write_bmp_to_func"]
        G["stbi_write_tga_to_func"]
        H["stbi_write_jpg_to_func"]
        I["stbi_write_hdr_to_func"]
    end

    A --> G
    B --> E
    C --> E
    D --> E & F & G & H & I
```
Sources: [stb_image_write.h:53](), [stb_image_write.h:68-70]()

- **PNG Writer**: Compresses pixel data using a built-in zlib-compatible compression routine (or `STBIW_ZLIB_COMPRESS` if provided). It applies scanline filter heuristics (None, Sub, Up, Average, Paeth), which can be overridden via `stbi_write_force_png_filter` (0–5) or compression level via `stbi_write_png_compression_level` [stb_image_write.h:29-31](), [stb_image_write.h:69-70]().
- **JPEG Writer**: Baseline encoder based on `jo_jpeg.cpp` [stb_image_write.h:111-122](). It takes a `quality` parameter between 1 and 100 and ignores input alpha channels [stb_image_write.h:109]().
- **TGA Writer**: Supports uncompressed or Run-Length Encoded (RLE) output. RLE compression is enabled by default and can be toggled using `stbi_write_tga_with_rle` [stb_image_write.h:68](), [stb_image_write.h:106-107]().
- **HDR Writer**: Encodes linear 32-bit floating-point data into Radiance RGBE format (`.hdr`). Alpha channels are discarded, and monochrome data is replicated across RGB channels [stb_image_write.h:102-104]().

Sources: [stb_image_write.h:29-31](), [stb_image_write.h:68-70](), [stb_image_write.h:102-122]()

## Vertical Flip Option

Coordinate systems often differ between APIs (e.g., OpenGL origin at bottom-left vs. image buffers stored top-to-bottom). `stb_image_write` provides a thread-safe or global flag to flip images vertically during write operations [stb_image_write.h:53]():

```c
void stbi_flip_vertically_on_write(int flag);
```

Sources: [stb_image_write.h:53]()

## Testing and Quality Assurance

The library is verified using `tests/image_write_test.c`, which exercises all five output formats under both regular and vertically-flipped conditions [tests/image_write_test.c:20-52](). Compilation rules for tests are defined in `tests/Makefile` [tests/Makefile:1-12]().

Sources: [tests/Makefile:1-12](), [tests/image_write_test.c:1-53]()

---

# Page: Image Resizing (stb_image_resize)

# Image Resizing (stb_image_resize)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- deprecated/stb_image_resize.h
- stb_image_resize2.h
- stb_image_resize_test/dotimings.c
- stb_image_resize_test/old_image_resize.h
- stb_image_resize_test/oldir.c
- stb_image_resize_test/stbirtest.c
- stb_image_resize_test/vf_train.c
- tests/resample_test.cpp
- tests/resample_test_c.c
- tests/resize.dsp

</details>



This document covers the image resizing functionality provided by `stb_image_resize2.h`, a single-header library for high-quality image resampling. The library offers flexible, efficient image resizing with multiple API levels, support for various data types, edge modes, filter kernels, and SIMD optimizations.

## Overview

The STB image resizing library provides a complete solution for scaling images (upsampling and downsampling) with configurable filter types, edge handling modes, color spaces, and alpha channel weighting.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InputImage["InputImageBytes"] --> ResizeEngine
    end

    subgraph "CodeEntitySpace"
        ResizeEngine["stbir_resize"] --> SimpleAPI["stbir_resize_uint8_linear"]
        ResizeEngine --> MediumAPI["stbir_resize"]
        ResizeEngine --> ExtendedAPI["stbir_resize_extended"]
        ExtendedAPI --> StateStruct["STBIR_RESIZE"]
    end

    StateStruct --> OutputImage["OutputImageBytes"]

    subgraph "FeatureSupport"
        Filters["stbir_filter"]
        Edges["stbir_edge"]
        Layouts["stbir_pixel_layout"]
    end

    ExtendedAPI -.-> Filters
    ExtendedAPI -.-> Edges
    ExtendedAPI -.-> Layouts
```
Sources: [stb_image_resize2.h:1-370](), [tests/resample_test.cpp:182-209]()

## Key Features

1.  **Multiple Data Types**: Support for `STBIR_TYPE_UINT8`, `STBIR_TYPE_UINT8_SRGB`, `STBIR_TYPE_UINT16`, `STBIR_TYPE_FLOAT`, and `STBIR_TYPE_HALF_FLOAT` [stb_image_resize2.h:420-451]().
2.  **Filter Options**: Box, Triangle, Cubic B-spline, Catmull-Rom, Mitchell, and Point sampling [stb_image_resize2.h:383-400]().
3.  **Edge Handling**: Clamp, Reflect, Wrap, and Zero modes via `stbir_edge` [stb_image_resize2.h:373-380]().
4.  **Alpha Channel Processing**: Sophisticated options for premultiplied and non-premultiplied alpha weighting to avoid color energy leaks [stb_image_resize2.h:93-182]().
5.  **Pixel Layout Conversion**: Support for different color channel arrangements like `STBIR_RGBA`, `STBIR_BGRA`, `STBIR_ARGB`, etc. [stb_image_resize2.h:420-451]().
6.  **SIMD Optimizations**: Support for SSE2, AVX, AVX2, NEON, and WASM SIMD [stb_image_resize2.h:63-91]().
7.  **Multithreading**: Support for multi-threaded resizing via the extended API's split functionality [stb_image_resize2.h:553-559]().

Sources: [stb_image_resize2.h:6-182](), [stb_image_resize2.h:373-451](), [stb_image_resize2.h:553-559]()

## API Structure

The library provides three API levels of increasing complexity and control:

```mermaid
graph TD
    subgraph "APILevelsAndFlow"
        direction TB
        
        subgraph "SimpleAPI"
            SimpleResize["stbir_resize_uint8_srgb<br>stbir_resize_uint8_linear<br>stbir_resize_float_linear"]
        end
        
        subgraph "MediumAPI"
            MediumResize["stbir_resize"]
        end
        
        subgraph "ExtendedAPI"
            Init["stbir_resize_init"] --> Settings["stbir_set_edgemodes<br>stbir_set_filters"]
            Settings --> Build["stbir_build_samplers_with_splits"]
            Build --> Execute["stbir_resize_extended"]
            Execute --> Free["stbir_free_samplers"]
        end
    end
    
    SimpleResize --> MediumResize
    MediumResize --> ExtendedAPI
```
Sources: [stb_image_resize2.h:402-516](), [stb_image_resize2.h:519-559](), [stb_image_resize_test/dotimings.c:65-96]()

### Simple API

The simple API provides easy-to-use functions for common resizing tasks with sensible defaults:
*   `stbir_resize_uint8_srgb`: Handles sRGB gamma correction [stb_image_resize2.h:458-460]().
*   `stbir_resize_uint8_linear`: Standard 8-bit linear resize [stb_image_resize2.h:462-464]().
*   `stbir_resize_float_linear`: Floating point resize [stb_image_resize2.h:466-468]().

These functions handle memory allocation when output is NULL and use optimized defaults [stb_image_resize2.h:14-30]().

### Medium Complexity API

The medium API (`stbir_resize`) offers additional control over data types, edge modes, and filters in a single call [stb_image_resize2.h:480-516]().

### Extended Complexity API

The extended API uses a stateful `STBIR_RESIZE` structure initialized via `stbir_resize_init()` [stb_image_resize2.h:519](). It supports:
*   Subpixel-precise regions and offsets [stb_image_resize2.h:541-542]().
*   Custom memory management hooks (`STBIR_MALLOC`/`STBIR_FREE`) [stb_image_resize2.h:40-50]().
*   Profiling via `stbir_resize_extended_profile_info` [stb_image_resize2.h:58-61]().

Sources: [stb_image_resize2.h:458-559](), [tests/resample_test.cpp:35-51]()

## Image Resizing Process

The library determines the optimal processing order (horizontal vs vertical first) to maximize cache efficiency and SIMD utilization.

```mermaid
flowchart TD
    subgraph "ExecutionPipeline"
        direction TB
        Start([Start]) --> Init["stbir_resize_init"]
        Init --> Build["stbir_build_samplers_with_splits"]
        Build --> Decide{"stbir__should_do_vertical_first"}
        
        Decide -->|"Vertical First"| VF["1. Vertical Filtering<br>2. Horizontal Filtering"]
        Decide -->|"Horizontal First"| HF["1. Horizontal Filtering<br>2. Vertical Filtering"]
        
        VF --> Execute["stbir_resize_extended"]
        HF --> Execute
        Execute --> Free["stbir_free_samplers"]
        Free --> End([End])
    end
```
Sources: [stb_image_resize2.h:91-107](), [stb_image_resize_test/vf_train.c:91-100](), [stb_image_resize_test/dotimings.c:65-96]()

## Pixel Layout and Alpha Channel Handling

The library provides sophisticated handling of pixel formats and alpha channels to ensure physical correctness during blending.

### Alpha Channel Processing Options

1.  **Non-premultiplied Alpha** (e.g., `STBIR_RGBA`): The library performs alpha weighting during resizing to prevent color bleeding from transparent pixels [stb_image_resize2.h:93-117]().
2.  **Premultiplied Alpha** (e.g., `STBIR_RGBA_PM`): Alpha is treated like any other channel, which is faster but requires the input to be correctly prepared [stb_image_resize2.h:118-127]().
3.  **No Alpha Weighting** (e.g., `STBIR_4CHANNEL`): Treats all channels equally without special alpha logic [stb_image_resize2.h:130]().

Sources: [stb_image_resize2.h:93-182](), [stb_image_resize2.h:420-451]()

## Performance and Testing

### SIMD Support

The library supports multiple SIMD instruction sets:
*   **x86/x64**: SSE2, AVX, AVX2 [stb_image_resize2.h:65-71]().
*   **ARM**: NEON (32-bit and 64-bit) [stb_image_resize2.h:72-76]().
*   **WebAssembly**: WASM SIMD [stb_image_resize2.h:6]().

### Test Infrastructure

The codebase includes test utilities and benchmark runners:
*   `tests/resample_test.cpp`: Main test suite for validating output quality and correctness [tests/resample_test.cpp:182-189]().
*   `stb_image_resize_test/dotimings.c`: Performance benchmarking tool comparing SIMD vs Scalar [stb_image_resize_test/dotimings.c:32-52]().
*   `stb_image_resize_test/vf_train.c`: Training utility for the vertical-first heuristic [stb_image_resize_test/vf_train.c:1-15]().

Sources: [stb_image_resize2.h:63-91](), [stb_image_resize_test/dotimings.c:32-52](), [tests/resample_test.cpp:1-189]()

## Deprecated Version

The original `stb_image_resize.h` (v1) is preserved in the `deprecated/` directory. While v2 is significantly faster (4x-12x with SIMD), the old version is maintained for legacy compatibility [stb_image_resize2.h:270-297]().

Sources: [deprecated/stb_image_resize.h:1-29](), [stb_image_resize2.h:270-297]()

---

# Page: Texture Compression (stb_dxt)

# Texture Compression (stb_dxt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_ds.h
- stb_dxt.h
- stb_sprintf.h

</details>



`stb_dxt.h` provides efficient DXT texture compression functionality, primarily for game development and realtime graphics applications. This compression technique reduces memory and bandwidth requirements for textures, allowing for better performance in graphics-intensive applications. This library offers a simple, single-header implementation for DXT1, DXT5, BC4, and BC5 block compression formats [stb_dxt.h:1-38]().

For general image loading and saving, see Image Loading (stb_image) and Image Writing (stb_image_write).

## Overview of Texture Compression

DXT (also known as S3TC - S3 Texture Compression) is a lossy compression algorithm specifically designed for textures. It works by dividing the texture into 4×4 pixel blocks and encoding each block with a compact representation, achieving fixed compression ratios.

The `stb_dxt` library implements several DXT variants:
- **DXT1**: RGB compression (6:1 ratio) with optional 1-bit alpha [stb_dxt.h:7-9]().
- **DXT5**: RGBA compression (4:1 ratio) with full 8-bit interpolated alpha [stb_dxt.h:22-23]().
- **BC4**: Single-channel compression (R channel), often used for heightmaps [stb_dxt.h:18]().
- **BC5**: Two-channel compression (RG channels), ideal for tangent-space normal maps [stb_dxt.h:20]().

Sources: [stb_dxt.h:1-38](), [stb_dxt.h:58-60]()

## API Reference

The library offers a minimal API with three core functions. The user must provide a 4x4 block of source data (padded if the original image dimensions are not multiples of 4) [stb_dxt.h:6-7]().

```c
// Main function for DXT1/DXT5 compression
STBDDEF void stb_compress_dxt_block(unsigned char *dest, const unsigned char *src_rgba_four_bytes_per_pixel, int alpha, int mode);

// BC4 compression (single-channel)
STBDDEF void stb_compress_bc4_block(unsigned char *dest, const unsigned char *src_r_one_byte_per_pixel);

// BC5 compression (two-channel)
STBDDEF void stb_compress_bc5_block(unsigned char *dest, const unsigned char *src_rg_two_byte_per_pixel);
```
Sources: [stb_dxt.h:6-7](), [stb_dxt.h:58-60]()

### Compression Modes
The `mode` parameter in `stb_compress_dxt_block` accepts bitflags to control the compression quality:

| Macro | Value | Description |
|-------|-------|-------------|
| `STB_DXT_NORMAL` | 0 | Default fast compression [stb_dxt.h:54](). |
| `STB_DXT_DITHER` | 1 | **Deprecated**. Formerly used for dithering; currently does nothing [stb_dxt.h:55](). |
| `STB_DXT_HIGHQUAL` | 2 | Enables high-quality refinement (2 steps instead of 1). ~30-40% slower [stb_dxt.h:56](). |

Sources: [stb_dxt.h:53-56]()

## Implementation Details

The library uses a sophisticated endpoint selection algorithm based on Power Iteration/PCA to find the optimal color axis for a block.

### Color Block Compression (DXT1/DXT5)
1. **Principal Component Analysis**: The encoder calculates the covariance of the colors in the 4x4 block to find the principal axis [stb_dxt.h:262-315]().
2. **Power Iteration**: It uses power iteration to find the eigenvector corresponding to the largest eigenvalue (the primary color direction) [stb_dxt.h:317-336]().
3. **Endpoint Refinement**: In `STB_DXT_HIGHQUAL` mode, refinement functions are called iteratively to improve the chosen endpoints [stb_dxt.h:425-476]().
4. **Bit Packing**: Endpoints are converted to RGB565 and packed with 2-bit indices into the final 8-byte color block [stb_dxt.h:479-544]().

### Alpha Block Compression (DXT5/BC4/BC5)
Alpha (or single-channel) data is compressed using a linear interpolation of two 8-bit endpoints.
1. **Min/Max Selection**: The algorithm identifies the minimum and maximum values in the block [stb_dxt.h:547-560]().
2. **Index Optimization**: Each pixel is assigned a 3-bit index corresponding to the closest of 8 interpolated values [stb_dxt.h:562-597]().

**Internal Logic Flow**

```mermaid
graph TD
    subgraph "stb_compress_dxt_block"
        Input["RGBA 4x4 Block"] --> AlphaCheck{"alpha != 0?"}
        AlphaCheck -- "Yes (DXT5)" --> AlphaEnc["CompressAlphaBlock"]
        AlphaCheck -- "No (DXT1)" --> ColorEnc["CompressColorBlock"]
        AlphaEnc --> ColorEnc
        ColorEnc --> PCA["EvalColors (PCA/Power Iteration)"]
        PCA --> HighQual{"STB_DXT_HIGHQUAL?"}
        HighQual -- "Yes" --> Refine["RefineBlock (2 passes)"]
        HighQual -- "No" --> Refine1["RefineBlock (1 pass)"]
        Refine --> Pack["Bit-pack RGB565 & Indices"]
        Refine1 --> Pack
    end
```
Sources: [stb_dxt.h:425-476](), [stb_dxt.h:479-544](), [stb_dxt.h:547-597]()

## System Architecture

The following diagram maps the high-level compression concepts to the internal static functions and data structures used in `stb_dxt.h`.

**Code Entity Map**

```mermaid
flowchart TB
    subgraph "API Functions"
        API1["stb_compress_dxt_block"]
        API2["stb_compress_bc4_block"]
        API3["stb_compress_bc5_block"]
    end

    subgraph "Internal Processing"
        direction LR
        PCA["stb__EvalColors"]
        Refine["stb__RefineBlock"]
        Alpha["stb__CompressAlphaBlock"]
    end

    subgraph "Lookup Tables"
        OMatch5["stb__OMatch5"]
        OMatch6["stb__OMatch6"]
    end

    API1 --> Alpha
    API1 --> PCA
    PCA --> Refine
    Refine --> OMatch5
    Refine --> OMatch6
    API2 --> Alpha
    API3 --> Alpha
```
Sources: [stb_dxt.h:58-60](), [stb_dxt.h:95-130](), [stb_dxt.h:262](), [stb_dxt.h:425](), [stb_dxt.h:547]()

## Usage and Integration

### Configuration Macros
Before including the implementation, users can define several macros to tune behavior:
- `STB_DXT_IMPLEMENTATION`: Standard STB macro to generate the code [stb_dxt.h:3]().
- `STB_DXT_USE_ROUNDING_BIAS`: If defined, uses a rounding bias during color interpolation. This matches older NVidia/Intel decoders but deviates from the DX10/S3TC spec [stb_dxt.h:74-83]().
- `STBD_FABS`: Can be overridden for platforms with custom math libraries [stb_dxt.h:87-93]().

### Example: Compressing a Full Texture
```c
#define STB_DXT_IMPLEMENTATION
#include "stb_dxt.h"

void compress_image(int width, int height, unsigned char *rgba_data, unsigned char *out_dxt) {
    for (int j=0; j < height; j += 4) {
        for (int i=0; i < width; i += 4) {
            // Extract 4x4 block from rgba_data into a local buffer
            unsigned char block[64]; 
            // fetch_block logic should go here
            
            // Compress to DXT5
            stb_compress_dxt_block(out_dxt, block, 1, STB_DXT_HIGHQUAL);
            out_dxt += 16; // DXT5 blocks are 16 bytes
        }
    }
}
```
Sources: [stb_dxt.h:3](), [stb_dxt.h:5-11](), [stb_dxt.h:58](), [stb_dxt.h:74-93]()

## Performance and Quality

- **Rounding Bias**: The library defaults to no rounding bias (matching AMD/ATI and DX10 reference). Enabling `STB_DXT_USE_ROUNDING_BIAS` may improve results for legacy hardware [stb_dxt.h:21-23](), [stb_dxt.h:83]().
- **Single Color Optimization**: The library includes specific logic to handle blocks with a single constant color efficiently, using optimized lookup tables like `stb__OMatch5` and `stb__OMatch6` [stb_dxt.h:13-14](), [stb_dxt.h:95-130]().
- **Interpolation**: The DXT1/5 color interpolation follows standard color mixing logic for the intermediate palette entries [stb_dxt.h:21-23]().

Sources: [stb_dxt.h:13-14](), [stb_dxt.h:21-23](), [stb_dxt.h:83](), [stb_dxt.h:95-130]()

---

# Page: Text and Font Processing

# Text and Font Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_divide.h
- stb_rect_pack.h
- stb_textedit.h
- stb_truetype.h

</details>



The STB library offers a comprehensive set of tools for text and font processing, enabling developers to handle TrueType fonts, generate glyphs, create texture atlases, and implement text editing widgets. This page documents the core text and font processing functionality available in the STB libraries, including font parsing, glyph rendering, and text editing capabilities.

For image processing functionality, see [Image Processing](#2). For audio processing, see [Audio Processing](#4).

## Overview

The text and font processing system in STB consists of three primary components:

1.  **TrueType Font Processing** (`stb_truetype.h`) - Parsing, extracting metrics, and rendering glyphs from TrueType and OpenType font files.
2.  **Rectangle Packing** (`stb_rect_pack.h`) - Efficiently organizing glyphs into texture atlases using the Skyline Bottom-Left algorithm.
3.  **Text Editing** (`stb_textedit.h`) - A state management engine for building text input controls with cursor, selection, and undo/redo capabilities.

### System Architecture

The following diagram illustrates the relationship between the font parsing logic, the packing utilities, and the text state management.

```mermaid
graph TD
    subgraph "Text and Font Processing System"
        TTF["TrueType/OpenType File"] --> stb_truetype["stb_truetype.h<br/>stbtt_fontinfo"]
        
        stb_truetype --> Metrics["stbtt_GetFontVMetrics<br/>stbtt_GetCodepointHMetrics"]
        stb_truetype --> Glyphs["stbtt_GetCodepointBitmap<br/>Rasterization"]
        stb_truetype --> SDF["stbtt_GetCodepointSDF<br/>Signed Distance Fields"]
        
        stb_truetype --> stb_rect_pack["stb_rect_pack.h<br/>stbrp_pack_rects"]
        stb_rect_pack --> TextureAtlas["stbtt_pack_context<br/>Glyph Texture Atlas"]
        
        UserInput["User Input"] --> stb_textedit["stb_textedit.h<br/>STB_TexteditState"]
        stb_textedit --> TextState["stb_textedit_key<br/>stb_textedit_click"]
        
        Metrics --> TextRendering["Final Text<br/>Rendering"]
        Glyphs --> TextRendering
        TextureAtlas --> TextRendering
        SDF --> TextRendering
        TextState --> TextRendering
    end
```

Sources: [stb_truetype.h:13-24](), [stb_textedit.h:4-14](), [stb_rect_pack.h:4-15]().

## TrueType Font Processing (stb_truetype.h)

The `stb_truetype.h` library provides full-featured font processing capabilities. It handles TrueType (`.ttf`) and OpenType (`.otf`) formats, including CFF (Type 2) charstrings and TrueType collections (`.ttc`) [stb_truetype.h:73-74]().

For details, see [TrueType Font Processing (stb_truetype)](#3.1).

### Core Capabilities
- **Parsing**: Initialize font info via `stbtt_InitFont` [stb_truetype.h:116-116]().
- **Metrics**: Query vertical metrics (ascent, descent, lineGap) [stb_truetype.h:127-129]() and horizontal metrics (advance, leftSideBearing) [stb_truetype.h:126-126]().
- **Rasterization**: Render glyphs to 8-bit bitmaps [stb_truetype.h:121-122]() or generate Signed Distance Fields (SDF) for high-quality scaling [stb_truetype.h:18-18]().
- **Packing**: Use the "Improved 3D API" (`stbtt_PackBegin`, `stbtt_PackFontRanges`) to generate optimized texture atlases with oversampling support [stb_truetype.h:107-113]().

Sources: [stb_truetype.h:13-18](), [stb_truetype.h:104-137]().

## Rectangle Packing (stb_rect_pack.h)

The `stb_rect_pack.h` library provides a specialized 2D bin packing algorithm. While it is a general-purpose tool, it is the primary engine behind `stb_truetype`'s texture atlas generation [stb_rect_pack.h:13-15]().

For details, see [Rectangle Packing (stb_rect_pack)](#3.3).

### Key Features
- **Algorithm**: Implements the Skyline Bottom-Left algorithm [stb_rect_pack.h:24-24]().
- **Context**: Uses `stbrp_context` and `stbrp_node` for state management without internal memory allocations [stb_rect_pack.h:175-192]().
- **Heuristics**: Supports different strategies like `STBRP_HEURISTIC_Skyline_BL_sortHeight` and `STBRP_HEURISTIC_Skyline_BF_sortHeight` [stb_rect_pack.h:162-167]().

Sources: [stb_rect_pack.h:1-28](), [stb_rect_pack.h:90-113](), [stb_rect_pack.h:130-150]().

## Text Editing (stb_textedit.h)

The `stb_textedit.h` library implements the logic for a multi-line text-editing widget. It maps user inputs (keyboard/mouse) to string modifications and state updates [stb_textedit.h:4-8]().

For details, see [Text Editing (stb_textedit)](#3.2).

### Key Features
- **State Management**: Encapsulates cursor position, selection, and undo/redo history in `STB_TexteditState` [stb_textedit.h:74-76]().
- **Abstraction**: Requires the user to define macros for string manipulation, such as `STB_TEXTEDIT_INSERTCHARS` and `STB_TEXTEDIT_DELETECHARS` [stb_textedit.h:138-140]().
- **Layout Interaction**: Communicates with the application's layout engine via `STB_TEXTEDIT_LAYOUTROW` to handle word-wrapping and multi-line navigation [stb_textedit.h:126-127]().

Sources: [stb_textedit.h:4-15](), [stb_textedit.h:64-112]().

## Integration and Usage Patterns

### Font Rendering Pipeline

The typical workflow for text rendering involves coordinating font parsing, packing, and state management. The following sequence shows how `stb_truetype` interacts with the packing library.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TT as "stb_truetype.h"
    participant RP as "stb_rect_pack.h"
    participant TE as "stb_textedit.h"
    
    App->>TT: stbtt_InitFont()
    App->>TT: stbtt_PackBegin()
    TT->>RP: stbrp_init_target()
    App->>TT: stbtt_PackFontRanges()
    TT->>RP: stbrp_pack_rects()
    TT->>TT: Render glyphs to bitmap
    App->>TT: stbtt_PackEnd()
    
    Note over App,TE: Interactive Loop
    
    App->>TE: stb_textedit_key() / stb_textedit_click()
    TE-->>App: STB_TexteditState (cursor/selection)
    App->>TT: stbtt_GetPackedQuad()
    TT-->>App: Quad UVs & Positions
    App->>App: Render to Screen
```

Sources: [stb_truetype.h:104-113](), [stb_rect_pack.h:90-91](), [stb_rect_pack.h:130-131]().

## Performance and Security

- **No Security Guarantee**: `stb_truetype` does not perform range checking on file offsets and is not suitable for untrusted font files [stb_truetype.h:6-11]().
- **Memory Management**: Both `stb_rect_pack` and `stb_textedit` avoid runtime allocations, using caller-provided buffers or fixed-size internal arrays [stb_rect_pack.h:21-21](), [stb_textedit.h:27-27]().
- **Integer Division**: For mathematically consistent coordinate calculations in layout, `stb_divide.h` provides floor and Euclidean division modes to ensure fixed-size buckets [stb_divide.h:41-48]().

Sources: [stb_truetype.h:6-11](), [stb_rect_pack.h:21-21](), [stb_textedit.h:27-27](), [stb_divide.h:59-65]().

---

# Page: TrueType Font Processing (stb_truetype)

# TrueType Font Processing (stb_truetype)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_divide.h
- stb_rect_pack.h
- stb_textedit.h
- stb_truetype.h
- tests/oversample/README.md
- tests/sdf/sdf_test.c
- tests/sdf/sdf_test_arial_16.png
- tests/sdf/sdf_test_times_16.png
- tests/sdf/sdf_test_times_50.png
- tests/truetype_test_win32.c

</details>



`stb_truetype.h` is a single-header ANSI C library for parsing TrueType font files, extracting glyph metrics and shapes, and rendering them to bitmaps or Signed Distance Fields (SDF). It is designed for easy integration into games and graphics tools, supporting both standard TrueType (.ttf) and TrueType Collections (.ttc), as well as OpenType fonts containing CFF data.

## Core Architecture and Data Flow

The library operates by mapping Unicode codepoints to font-specific glyph indices, which are then used to look up outline data in the font's tables (e.g., `glyf` for TrueType or `CFF` for OpenType).

### Initialization Pipeline
To process a font, the user must first locate the font data within a buffer. For TTC files, `stbtt_GetFontOffsetForIndex` identifies the starting byte offset for a specific font index.

```mermaid
graph LR
    subgraph "Input Space"
        TTF[".ttf/.ttc Buffer"]
    end

    subgraph "stbtt_fontinfo Initialization"
        Offset["stbtt_GetFontOffsetForIndex()"]
        Init["stbtt_InitFont()"]
    end

    subgraph "Code Entities"
        Info["struct stbtt_fontinfo"]
    end

    TTF --> Offset
    Offset --> Init
    Init --> Info
```
Sources: [stb_truetype.h:115-119](), [stb_truetype.h:697-704]()

### Internal Table Mapping
The `stbtt_fontinfo` structure caches offsets to critical tables within the font file to avoid redundant parsing.

| Table | Field in `stbtt_fontinfo` | Purpose |
| :--- | :--- | :--- |
| `cmap` | `index_map` | Maps Unicode codepoints to glyph indices |
| `loca` | `loca` | Glyph data location offsets |
| `glyf` | `glyf` | TrueType outline data |
| `CFF ` | `cff` | OpenType/Type 2 outline data |
| `hmtx` | `hmtx` | Horizontal metrics (advance width) |
| `kern` | `kern` | Kerning pairs |
| `GPOS` | `gpos` | Advanced glyph positioning |

Sources: [stb_truetype.h:713-731](), [stb_truetype.h:126-130]()

## Glyph Processing and Rasterization

### Outline Extraction
`stb_truetype` supports two primary outline formats:
1.  **TrueType (`glyf`):** Quadratic Bézier curves defined by on-curve and off-curve points. [stb_truetype.h:13-16]()
2.  **OpenType CFF (`charstrings`):** Type 2 cubic Bézier curves. [stb_truetype.h:33-33](), [stb_truetype.h:74-74]()

The library flattens these curves into a series of line segments (edges) for the rasterizer. Compound shapes (glyphs composed of other glyphs) are recursively resolved during extraction. [stb_truetype.h:31-31]()

### Rasterization Pipeline
The default rasterizer (Version 2) uses a high-performance scanline approach to calculate sub-pixel coverage for anti-aliasing. It was introduced in version 1.06 to replace the older, slower version. [stb_truetype.h:131-138]()

```mermaid
flowchart TD
    CP["Codepoint (int)"] --> GID["stbtt_FindGlyphIndex()"]
    GID --> Shape["stbtt_GetGlyphShape()"]
    Shape --> Scale["stbtt_ScaleForPixelHeight()"]
    Scale --> Raster["stbtt_Rasterize()"]
    Raster --> Bitmap["Alpha Bitmap (unsigned char*)"]
```
Sources: [stb_truetype.h:131-138](), [stb_truetype.h:758-764](), [stb_truetype.h:807-815]()

### Signed Distance Fields (SDF)
`stbtt_GetCodepointSDF` generates a Signed Distance Field, where each pixel represents the distance to the nearest edge. This allows for high-quality scaling and effects (like outlines) in shaders. [stb_truetype.h:18-18](), [stb_truetype.h:71-71]()

Sources: [stb_truetype.h:861-865](), [tests/sdf/sdf_test.c:11-14]()

## Texture Baking and Packing APIs

`stb_truetype` provides two levels of atlas generation.

### 1. Simple Baking API (`stbtt_BakeFontBitmap`)
A legacy API for quick tools. It packs glyphs into rows and produces a `stbtt_bakedchar` array for quad generation. It does not support sophisticated packing or oversampling.

Sources: [stb_truetype.h:533-541](), [tests/truetype_test_win32.c:25-30]()

### 2. New Packing API (`stbtt_pack_context`)
The modern API integrates with `stb_rect_pack.h` to provide optimal 2D packing. It supports:
*   **Multiple Fonts/Sizes:** Pack various fonts into a single atlas via `stbtt_PackFontRanges`. [stb_truetype.h:111-111]()
*   **Oversampling:** Renders glyphs at higher resolutions (e.g., 2x2 or 3x1) to improve sub-pixel positioning and sharpness. [stb_truetype.h:110-110]()
*   **Plug-in Rect Packer:** Uses the Skyline Bottom-Left algorithm from `stb_rect_pack.h`. [stb_rect_pack.h:24-25]()

```mermaid
graph TD
    subgraph "Setup"
        Begin["stbtt_PackBegin()"]
        Over["stbtt_PackSetOversampling()"]
    end

    subgraph "Packing"
        Range["stbtt_PackFontRanges()"]
        RectPack["stbrp_pack_rects()"]
    end

    subgraph "Finalization"
        End["stbtt_PackEnd()"]
    end

    Begin --> Over
    Over --> Range
    Range --> RectPack
    RectPack --> End
```
Sources: [stb_truetype.h:588-618](), [stb_rect_pack.h:24-25](), [tests/truetype_test_win32.c:25-30]()

## Oversampling and Sub-pixel Rendering

Oversampling is a technique to improve text clarity on low-DPI displays by caching multiple sub-pixel versions of a glyph.

*   **Horizontal Oversampling:** Improves kerning and reduces aliasing during horizontal motion. [tests/oversample/README.md:14-15]()
*   **Vertical Oversampling:** Reduces aliasing during vertical motion or rotation. [tests/oversample/README.md:16-17]()
*   **Mechanism:** `stb_truetype` renders the glyph at `N` times the width/height and then downsamples using a box filter. [tests/oversample/README.md:53-56]()

Sources: [tests/oversample/README.md:10-18](), [tests/oversample/README.md:53-56]()

## Integration with stb_rect_pack

When using the advanced packing API, `stb_truetype` utilizes `stbrp_context` and `stbrp_rect` to manage atlas space.

| stb_truetype Entity | stb_rect_pack Entity | Relationship |
| :--- | :--- | :--- |
| `stbtt_pack_context` | `stbrp_context` | `stbtt_pack_context` contains internal packing state. [stb_truetype.h:685-689]() |
| Glyph to be packed | `stbrp_rect` | Each glyph is treated as a rectangle for the Skyline algorithm. [stb_rect_pack.h:83-83]() |
| `stbtt_PackFontRanges` | `stbrp_pack_rects` | The font range function calls the packer to find positions. [stb_rect_pack.h:90-90]() |

Sources: [stb_truetype.h:685-689](), [stb_rect_pack.h:81-90](), [stb_rect_pack.h:130-134]()

## Limitations and Security

*   **No Security Guarantee:** The library does not perform range checking on file offsets. It is unsafe for use with untrusted font files (e.g., user-uploaded fonts). [stb_truetype.h:6-11]()
*   **No Hinting:** `stb_truetype` ignores TrueType hinting instructions, relying on anti-aliasing and oversampling for legibility. [stb_truetype.h:23-23]()
*   **Overlapping Shapes:** The Version 2 rasterizer may overestimate coverage where multiple shapes within a single glyph overlap. [stb_truetype.h:131-138]()

Sources: [stb_truetype.h:6-11](), [stb_truetype.h:23-27](), [stb_truetype.h:131-138]()

---

# Page: Text Editing (stb_textedit)

# Text Editing (stb_textedit)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_divide.h
- stb_rect_pack.h
- stb_textedit.h
- stb_truetype.h
- tests/textedit_sample.c

</details>



## Purpose and Scope

The STB text editing (`stb_textedit.h`) library provides the core logic for a multi-line text-editing widget. It is designed as a "guts" library: the user implements the high-level display, word-wrapping, and low-level string storage, while `stb_textedit` maps user inputs (keyboard/mouse) into insertions, deletions, cursor movements, and undo/redo operations [stb_textedit.h:4-8]().

It is intended for games and embedded systems with modest text requirements. It is not recommended for editing extremely large files due to $O(N)$ performance characteristics in certain operations and a fixed-size undo buffer [stb_textedit.h:10-13]().

Sources: [stb_textedit.h:1-16]()

## Overview

`stb_textedit` operates on a user-provided string object. It uses indices to refer to character positions and interacts with the application via a set of mandatory macros and callbacks [stb_textedit.h:105-112]().

### System Architecture

The following diagram illustrates the relationship between the library's internal state (`STB_TexteditState`), the user's string storage (`STB_TEXTEDIT_STRING`), and the required implementation callbacks.

**Diagram: stb_textedit Data Flow and Entity Mapping**
```mermaid
graph LR
    subgraph "Application Space"
        STR["STB_TEXTEDIT_STRING"]
        BUF["Character Buffer"]
    end

    subgraph "stb_textedit Logic Space"
        State["STB_TexteditState"]
        Undo["StbUndoState"]
        Redo["Redo Stack"]
        Cursor["Cursor/Selection"]
    end

    subgraph "Interface (Macros/Callbacks)"
        Layout["STB_TEXTEDIT_LAYOUTROW"]
        Width["STB_TEXTEDIT_GETWIDTH"]
        Insert["STB_TEXTEDIT_INSERTCHARS"]
        Delete["STB_TEXTEDIT_DELETECHARS"]
    end

    STR <--> Layout
    STR <--> Width
    STR <--> Insert
    STR <--> Delete
    
    Layout -.-> State
    Insert -.-> Undo
    Delete -.-> Undo
    
    State --> Undo
    State --> Cursor
```
Sources: [stb_textedit.h:114-140](), [stb_textedit.h:313-349]()

## Core Data Structures

### STB_TexteditState
This structure encapsulates the persistent state of a single text widget. Applications should store one instance of this per active text field [stb_textedit.h:73-76]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `cursor` | `int` | Current character index of the cursor [stb_textedit.h:331](). |
| `select_start` | `int` | Start index of selection; equal to `cursor` if no selection [stb_textedit.h:332](). |
| `select_end` | `int` | End index of selection [stb_textedit.h:333](). |
| `insert_mode` | `unsigned char` | Toggle between insert (0) and overwrite (1) [stb_textedit.h:334](). |
| `preferred_x` | `float` | Target x-coordinate when moving UP/DOWN to maintain column [stb_textedit.h:341](). |
| `undostate` | `StbUndoState` | Internal buffer for undo/redo history [stb_textedit.h:348](). |

Sources: [stb_textedit.h:313-349]()

### Undo and Redo Buffer
The undo system is implemented as a circular buffer within `StbUndoState`. It requires no runtime allocations, instead using fixed-size arrays defined by macros [stb_textedit.h:27-28]().

*   **`StbUndoRecord`**: Stores the metadata for an action, including the character position and length of the insertion or deletion [stb_textedit.h:295-302]().
*   **`undo_char`**: A flat buffer of `STB_TEXTEDIT_CHARTYPE` that stores characters deleted or overwritten, allowing them to be restored during a redo or undo operation [stb_textedit.h:307]().

Sources: [stb_textedit.h:295-311]()

## Integration and Layout Interaction

To support multi-line editing and variable-width fonts, the library requires two specific layout macros:

1.  **`STB_TEXTEDIT_LAYOUTROW`**:
    *   **Signature**: `void LAYOUTROW(StbTexteditRow *r, STB_TEXTEDIT_STRING *obj, int start_i)`
    *   **Role**: Given a starting character index, the user must fill the `StbTexteditRow` structure with the number of characters that fit on that visual line, the line's x-range (`x0`, `x1`), vertical bounds (`ymin`, `ymax`), and the baseline offset [stb_textedit.h:126-127](), [stb_textedit.h:360-366]().
2.  **`STB_TEXTEDIT_GETWIDTH`**:
    *   **Role**: Returns the pixel width delta from character `i` to `i+1` in a line starting at `n`. This allows the library to calculate the `preferred_x` for vertical navigation and horizontal cursor placement [stb_textedit.h:128-131]().

Sources: [stb_textedit.h:120-137](), [stb_textedit.h:360-366]()

## Input Handlers

The library provides several entry points for processing user interaction.

### Keyboard Input
`stb_textedit_key(obj, state, key)` processes a single input event. The `key` can be a literal character (to be inserted) or a virtual key constant (e.g., `STB_TEXTEDIT_K_LEFT`, `STB_TEXTEDIT_K_PGUP`) [stb_textedit.h:724-726]().

**Diagram: Keyboard Event Logic**
```mermaid
flowchart TD
    K["stb_textedit_key"] --> IsSpecial{"Is Special Key?"}
    IsSpecial -- "Yes" --> Nav["Handle Navigation\n(Left/Right/Up/Down/Page)"]
    IsSpecial -- "No" --> ToText["STB_TEXTEDIT_KEYTOTEXT"]
    ToText --> Valid{"Valid Char?"}
    Valid -- "Yes" --> Insert["stb_textedit_makeundo_insert"]
    Insert --> CallUser["STB_TEXTEDIT_INSERTCHARS"]
    Nav --> UpdateCursor["Update state->cursor"]
```
Sources: [stb_textedit.h:724-1101](), [stb_textedit.h:132-133]()

### Mouse Input
*   **`stb_textedit_click`**: Maps a pixel coordinate (x, y) to a character index using `LAYOUTROW` and `GETWIDTH`, then updates the cursor and clears the selection [stb_textedit.h:454-490]().
*   **`stb_textedit_drag`**: Updates the `select_end` position as the user moves the mouse with the button held down, creating or extending a selection [stb_textedit.h:492-520]().

Sources: [stb_textedit.h:199-201](), [stb_textedit.h:454-520]()

## Implementation Example (textedit_sample.c)

The `tests/textedit_sample.c` file provides a reference implementation for a basic editor.

1.  **String Structure**: Defines a `text_control` containing a `char*` buffer, a `stringlen` counter, and the `STB_TexteditState` [tests/textedit_sample.c:14-19]().
2.  **Delete/Insert**: Implements `delete_chars` and `insert_chars` using standard `memmove`, `memcpy`, and `realloc` [tests/textedit_sample.c:33-47]().
3.  **Layout**: Provides a `layout_func` that simulates a fixed-width, 20-character-per-line wrap with hardcoded pixel bounds [tests/textedit_sample.c:22-31]().
4.  **Macro Mapping**: Maps library requirements to these local functions and defines virtual key codes (e.g., `STB_TEXTEDIT_K_LEFT`, `STB_TEXTEDIT_K_UNDO`) [tests/textedit_sample.c:53-81]().

Sources: [tests/textedit_sample.c:1-84]()

---

# Page: Rectangle Packing (stb_rect_pack)

# Rectangle Packing (stb_rect_pack)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_divide.h
- stb_rect_pack.h
- stb_textedit.h
- stb_truetype.h

</details>



`stb_rect_pack` is a lightweight, single-header ANSI C library for packing rectangular regions into a larger 2D bin. It is primarily used for texture atlas generation, particularly for font glyphs in `stb_truetype.h`, but it is suitable for any general 2D bin packing problem where rotation is not required. The library implements the Skyline Bottom-Left algorithm and operates with zero dynamic memory allocations, using user-provided buffers for its internal linked-list nodes.

Sources: [stb_rect_pack.h:1-6](), [stb_rect_pack.h:21-24]()

## Overview

The library solves the problem of placing a set of rectangles of varying widths and heights into a single fixed-size target rectangle such that no rectangles overlap and the used area is minimized.

### System Data Flow

The following diagram illustrates the flow from initialization to the final packed output.

```mermaid
graph TD
    subgraph "stbrp_context Initialization"
        stbrp_init_target["stbrp_init_target"] --> |"Width/Height"| stbrp_context["stbrp_context"]
        stbrp_node["stbrp_node array"] --> |"Temporary Storage"| stbrp_context
    end

    subgraph "Packing Execution"
        stbrp_context --> stbrp_pack_rects["stbrp_pack_rects"]
        stbrp_rect_in["stbrp_rect array (Input)"] --> stbrp_pack_rects
        stbrp_pack_rects --> stbrp_rect_out["stbrp_rect array (Output)"]
        stbrp_rect_out --> |"Success Status"| was_packed["was_packed flag"]
        stbrp_rect_out --> |"Placement"| coords["x, y coordinates"]
    end
```
Sources: [stb_rect_pack.h:90-113](), [stb_rect_pack.h:130-147]()

## Architecture and Data Structures

The library's state and data are managed through three core structures. It uses a "Skyline" approach, where the current top boundary of packed items is tracked as a series of horizontal segments (nodes).

### Code Entity Space Mapping

The following diagram maps the logical components of the packing system to the specific C structs defined in `stb_rect_pack.h`.

```mermaid
classDiagram
    class stbrp_context {
        +int width
        +int height
        +int align
        +int heuristic
        +stbrp_node* active_head
        +stbrp_node* free_head
        +stbrp_node extra[2]
    }
    class stbrp_node {
        +stbrp_coord x
        +stbrp_coord y
        +stbrp_node* next
    }
    class stbrp_rect {
        +int id
        +stbrp_coord w
        +stbrp_coord h
        +stbrp_coord x
        +stbrp_coord y
        +int was_packed
    }
    stbrp_context "1" *-- "many" stbrp_node : manages
    stbrp_context ..> stbrp_rect : processes
```
Sources: [stb_rect_pack.h:81-83](), [stb_rect_pack.h:115-127](), [stb_rect_pack.h:175-192]()

### Data Structure Details

*   **`stbrp_context`**: Stores the target dimensions and the heads of two linked lists: `active_head` (the current skyline) and `free_head` (available nodes from the user-provided buffer). [stb_rect_pack.h:181-192]()
*   **`stbrp_node`**: A simple linked-list element representing a "step" in the skyline. The library allocates two `extra` nodes internally to ensure that a user-provided node count equal to the target width is sufficient for the skyline representation. [stb_rect_pack.h:175-179](), [stb_rect_pack.h:191-191]()
*   **`stbrp_rect`**: The user-facing data structure. Users provide `w` and `h`. After calling the packing function, the library populates `x`, `y`, and `was_packed`. It also includes an `id` field for user-side identification. [stb_rect_pack.h:115-127]()

Sources: [stb_rect_pack.h:81-192]()

## The Skyline Algorithm

`stb_rect_pack` currently uses the **Skyline Bottom-Left** algorithm. This algorithm maintains a "skyline" representing the current highest point at every X-coordinate across the bin.

### Packing Logic Flow

The algorithm attempts to place rectangles by finding the "lowest" available gap in the skyline that can accommodate the rectangle's width.

```mermaid
flowchart TD
    stbrp_pack_rects["stbrp_pack_rects()"] --> Sort["Sort rects by height (descending)"]
    Sort --> Loop["For each rectangle..."]
    Loop --> Find["Scan Skyline (active_head) for best fit"]
    Find --> Heuristic{"Check Heuristic"}
    Heuristic -- "Skyline_BL" --> BL["Choose leftmost lowest position"]
    Heuristic -- "Skyline_BF" --> BF["Choose position with best fit (min waste)"]
    BL --> Update["Update Skyline: Merge/Split nodes"]
    BF --> Update
    Update --> Next["Next Rectangle"]
    Next --> Loop
    Loop -- "All processed" --> End["Return 1 if all packed, else 0"]
```
Sources: [stb_rect_pack.h:24-25](), [stb_rect_pack.h:162-167]()

### Heuristics
The library supports two heuristics via `stbrp_setup_heuristic`:
1.  **`STBRP_HEURISTIC_Skyline_BL_sortHeight`**: (Default) Places the rectangle at the leftmost available position that has the minimum Y-coordinate. [stb_rect_pack.h:164-165]()
2.  **`STBRP_HEURISTIC_Skyline_BF_sortHeight`**: "Best-Fit" – looks for the position that minimizes the wasted space underneath the rectangle. [stb_rect_pack.h:166-166]()

Sources: [stb_rect_pack.h:157-167]()

## API Reference and Integration

### Core Functions

| Function | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `stbrp_init_target` | Initializes the packing context and node pool. | `width`, `height`, `nodes`, `num_nodes` |
| `stbrp_pack_rects` | Performs the actual packing operation. | `context`, `rects`, `num_rects` |
| `stbrp_setup_heuristic` | Selects the placement strategy. | `context`, `heuristic` |
| `stbrp_setup_allow_out_of_mem` | Configures behavior when node pool is exhausted. | `context`, `allow_out_of_mem` |

Sources: [stb_rect_pack.h:90-113](), [stb_rect_pack.h:130-152](), [stb_rect_pack.h:157-160]()

### Integration with stb_truetype

`stb_rect_pack` is the engine behind `stb_truetype`'s modern "Pack" API. While the older `stbtt_BakeFontBitmap` used a naive row-based packer, the newer `stbtt_PackBegin` system utilizes `stb_rect_pack` for significantly higher density atlases.

```mermaid
sequenceDiagram
    participant App as Application Code
    participant TT as stb_truetype.h
    participant RP as stb_rect_pack.h

    App->>TT: stbtt_PackBegin()
    TT->>RP: stbrp_init_target()
    App->>TT: stbtt_PackFontRanges()
    TT->>RP: stbrp_pack_rects()
    RP-->>TT: x, y coordinates for glyphs
    TT->>App: Rendered Texture Atlas
```
Sources: [stb_truetype.h:107-114]()

## Implementation Details

### Memory Management and Quantization
The library requires an array of `stbrp_node` for temporary storage.
*   **Optimal Node Count**: To guarantee the best results without quantization, `num_nodes` should be `>= target_width`. [stb_rect_pack.h:141-142]()
*   **Quantization**: If `num_nodes < target_width`, the library internally quantizes the X-coordinates to multiples of small integers to ensure the skyline can be represented with the available nodes. [stb_rect_pack.h:145-147]()
*   **Out of Memory**: If `stbrp_setup_allow_out_of_mem` is set to 1, the library will use the full resolution of the bin but may fail to pack rectangles if it runs out of nodes during skyline splits. [stb_rect_pack.h:148-150]()

### Performance Considerations
*   **Sorting**: `stbrp_pack_rects` reorders the input `rects` array using `qsort` (or a user-defined `STBRP_SORT`) to sort by height descending. It restores the original order before returning. [stb_rect_pack.h:101-103]()
*   **Complexity**: Finding a placement involves scanning the linked list of skyline nodes. In the worst case, this is proportional to the number of nodes, which is capped by the bin width or the user-provided node count. [stb_rect_pack.h:21-22](), [stb_rect_pack.h:130-152]()

Sources: [stb_rect_pack.h:21-22](), [stb_rect_pack.h:101-103](), [stb_rect_pack.h:130-152]()

## Limitations

*   **No Rotation**: The library does not attempt to rotate rectangles (e.g., swapping width and height) to improve fit. [stb_rect_pack.h:5]()
*   **Single Bin**: It only packs into one target rectangle at a time. If items don't fit, the user must initialize a second target. [stb_rect_pack.h:105-107]()
*   **Coordinate Limits**: Coordinates are stored as `stbrp_coord` (int). The maximum supported value is `STBRP__MAXVAL` (0x7fffffff). [stb_rect_pack.h:85-88]()

Sources: [stb_rect_pack.h:1-7](), [stb_rect_pack.h:85-107]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- deprecated/stretch_test.c
- deprecated/stretchy_buffer.h
- stb_hexwave.h
- stb_vorbis.c
- tests/test_vorbis.c

</details>



This page documents the audio processing capabilities within the STB libraries. The audio processing components provide solutions for decoding compressed audio files and synthesizing waveforms for sound generation. These lightweight, single-file libraries are designed for easy integration into various applications, from games to audio tools.

For general information about integrating STB libraries into your project, see [Installation and Usage](#1.1).

## Overview

The STB audio processing system consists of two main components: `stb_vorbis.c`, which implements a full-featured Ogg Vorbis audio decoder [stb_vorbis.c:1-2](), and `stb_hexwave.h`, which provides a flexible anti-aliased waveform synthesizer [stb_hexwave.h:1-4]().

### System Architecture

The following diagram illustrates the relationship between the audio libraries and the data flow from sources to output, mapping natural language concepts to their underlying code entities.

```mermaid
graph TD
    subgraph "AudioProcessingArchitecture"
        direction LR
        
        subgraph "stb_vorbis_c" ["stb_vorbis.c"]
            OggDecoder["stb_vorbis decode pipeline"]
            PullAPI["stb_vorbis_decode_memory"]
            PushAPI["Push-data stream API"]
            OggDecoder --> PullAPI
            OggDecoder --> PushAPI
        end
        
        subgraph "stb_hexwave_h" ["stb_hexwave.h"]
            HexWaveStruct["HexWave oscillator struct"]
            InitFunc["hexwave_init"]
            CreateFunc["hexwave_create"]
            GenFunc["hexwave_generate_samples"]
            HexWaveStruct --> InitFunc
            InitFunc --> CreateFunc
            CreateFunc --> GenFunc
        end
        
        AudioSource["Raw .ogg data"] --> OggDecoder
        GenFunc --> AudioOutput["Audio Output"]
        PullAPI --> AudioOutput
    end
```

Sources: [stb_vorbis.c:1-420](), [stb_hexwave.h:1-30]()

## Ogg Vorbis Decoding (stb_vorbis)

`stb_vorbis` is a complete implementation of an Ogg Vorbis decoder in a single C file [stb_vorbis.c:1-2](). It provides a simple API for decoding Ogg Vorbis audio files without external dependencies. 

For deep technical details on the Ogg parsing pipeline, codebooks, floor types, residue decoding, IMDCT, seeking mechanisms, and memory management, see [Ogg Vorbis Decoding (stb_vorbis)](#4.1).

### Features and Limitations

- **Features**: Single-file implementation [stb_vorbis.c:1-2](); Push and Pull APIs [stb_vorbis.c:172-370](); support for decoding to `float` or `short` PCM formats [stb_vorbis.c:314-350](); and seeking capabilities [stb_vorbis.c:55-57]().
- **Limitations**: Floor 0 is unsupported [stb_vorbis.c:16-16](); multiple concatenated Vorbis streams in a single handle are not supported [stb_vorbis.c:18-18](); sample positions are limited to 32-bit [stb_vorbis.c:19-20]().

Sources: [stb_vorbis.c:1-65]()

### Data Structures and API

The primary data structures used to interface with `stb_vorbis` are shown below:

```mermaid
classDiagram
    class stb_vorbis {
        <<handle>>
        +unsigned int sample_rate
        +int channels
    }
    
    class stb_vorbis_info {
        +unsigned int sample_rate
        +int channels
        +unsigned int setup_memory_required
        +unsigned int temp_memory_required
    }
    
    class stb_vorbis_comment {
        +char* vendor
        +int comment_list_length
        +char** comment_list
    }
    
    class stb_vorbis_alloc {
        +char* alloc_buffer
        +int alloc_buffer_length_in_bytes
    }
    
    stb_vorbis ..> stb_vorbis_info : "stb_vorbis_get_info"
    stb_vorbis ..> stb_vorbis_comment : "stb_vorbis_get_comment"
    stb_vorbis_alloc --* stb_vorbis : "custom allocation buffer"
```

Sources: [stb_vorbis.c:118-148](), [stb_vorbis.c:150-153]()

## Waveform Synthesis (stb_hexwave)

`stb_hexwave` is a flexible anti-aliased (bandlimited) digital audio oscillator designed to generate artifact-free morphable digital waveforms [stb_hexwave.h:1-9](). 

For detailed information regarding the oscillator model, implementation macros, and `stretchy_buffer.h` dependencies, see [Waveform Synthesis (stb_hexwave)](#4.2).

### Summary of Usage

The library requires a one-time initialization (`hexwave_init`), creation of oscillator instances (`hexwave_create`), and sample generation (`hexwave_generate_samples`) [stb_hexwave.h:33-58](). Waveforms are constructed from line segments parameterized by `reflect_flag`, `peak_time`, `half_height`, and `zero_wait` [stb_hexwave.h:60-63]().

Sources: [stb_hexwave.h:1-58]()

## Memory and Performance

`stb_vorbis` supports custom allocation via `stb_vorbis_alloc` to avoid runtime calls to `malloc` during playback [stb_vorbis.c:96-122](). Meanwhile, audio utilities and helpers rely on dynamic array constructs such as `stretchy_buffer.h` [deprecated/stretchy_buffer.h:1-24]().

For further details on dynamic arrays and memory utilities, see [Dynamic Arrays and Hash Maps (stb_ds)](#5.1).

Sources: [stb_vorbis.c:96-116](), [deprecated/stretchy_buffer.h:1-34]()

---

# Page: Ogg Vorbis Decoding (stb_vorbis)

# Ogg Vorbis Decoding (stb_vorbis)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_vorbis.c
- tests/test_vorbis.c
- tests/vorbseek/vorbseek.c
- tests/vorbseek/vorbseek.dsp

</details>



`stb_vorbis` is a single-file, public domain Ogg Vorbis audio decoder implemented in C [stb_vorbis.c:1-4](). It enables applications to decode compressed Ogg Vorbis (`.ogg`) audio streams into raw PCM audio data with zero external dependencies [stb_vorbis.c:1-4](). It forms the core audio processing subsystem of the STB library collection.

## Overview

The library provides robust support for parsing Ogg container formats and decoding Vorbis audio packets [stb_vorbis.c:1-66](). 

### Key Features and Limitations

**Features:**
- Single-header integration model with no external library dependencies [stb_vorbis.c:1-4]().
- Dual API design supporting both **Pull** (file/memory) and **Push** (streaming chunks) workflows [stb_vorbis.c:172-244](), [stb_vorbis.c:246-370]().
- Static or custom memory allocation via the `stb_vorbis_alloc` configuration structure [stb_vorbis.c:118-122]().
- Sample-exact seeking via bisection search algorithms [stb_vorbis.c:55-57]().
- Channel mixing and format conversion (floating-point vs. interleaved 16-bit signed integer PCM) [stb_vorbis.c:325-368]().

**Limitations:**
- Floor type 0 is unsupported (restricted to legacy pre-2004 files) [stb_vorbis.c:16-16]().
- Concatenated multiple Vorbis streams within a single file are not supported [stb_vorbis.c:18-18]().
- Sample positions are limited to 32-bit integers, restricting 192 kHz streams to roughly 6 hours [stb_vorbis.c:19-20]().
- Lossless sample-truncation at the start of streams is ignored [stb_vorbis.c:17-17]().

Sources: [stb_vorbis.c:1-66](), [stb_vorbis.c:118-122](), [stb_vorbis.c:172-368]()

## Architecture and Decoding Pipeline

The decoding pipeline bridges container-level Ogg page demuxing with packet-level Vorbis mathematics, transforming compressed bitstreams into time-domain PCM samples.

```mermaid
graph TD
    Input["InputSources_stb_vorbis_open"] --> OggParser["OggPageParser_start_page"]
    OggParser --> VorbisPackets["PacketExtraction_start_packet"]
    VorbisPackets --> HeaderDecode["HeaderDecoder_vorbis_decode_initial"]
    VorbisPackets --> AudioDecode["AudioPacketDecoder_vorbis_decode_packet"]
    
    HeaderDecode --> Setup["SetupInfo_Codebooks_Floor_Residue"]
    AudioDecode --> Codebooks["CodebookDecode_codebook_decode_scalar"]
    AudioDecode --> Floor["FloorDecode_floor1_decode"]
    AudioDecode --> Residue["ResidueDecode_residue_decode"]
    
    Codebooks & Floor & Residue --> InverseMapping["InverseMappingAndCoupling"]
    InverseMapping --> IMDCT["InverseMDCT_imdct_step"]
    IMDCT --> WindowOverlap["WindowAndOverlap"]
    WindowOverlap --> PCMAudio["PCMAudioOutput"]
```
Sources: [stb_vorbis.c:1429-1516](), [stb_vorbis.c:1648-1833](), [stb_vorbis.c:2084-2284](), [stb_vorbis.c:2629-2682](), [stb_vorbis.c:3800-4000]()

## Code Entity Mapping

This diagram maps system architecture layers to actual data structures and internal subroutines defined within `stb_vorbis.c`.

```mermaid
classDiagram
    class stb_vorbis {
        +unsigned_int sample_rate
        +int channels
        +unsigned_int total_samples
        +stb_vorbis_get_frame_float()
        +stb_vorbis_seek()
    }
    
    class stb_vorbis_info {
        +unsigned_int sample_rate
        +int channels
        +unsigned_int setup_memory_required
        +int max_frame_size
    }
    
    class vorbis_decoder_logic {
        +vorbis_decode_packet()
        +vorbis_decode_initial()
        +floor1_decode()
        +residue_decode()
    }
    
    class ogg_container_logic {
        +start_page()
        +start_packet()
        +get8()
        +get32()
    }
    
    stb_vorbis ..> stb_vorbis_info : "stb_vorbis_get_info"
    stb_vorbis --* vorbis_decoder_logic : "executes"
    stb_vorbis --* ogg_container_logic : "parses"
```
Sources: [stb_vorbis.c:127-140](), [stb_vorbis.c:786-901](), [stb_vorbis.c:1429-1516](), [stb_vorbis.c:3800-4000]()

## Integration and Compilation Flags

To integrate `stb_vorbis` into a project, include the C file normally or define `STB_VORBIS_HEADER_ONLY` when compiling across multiple compilation units [tests/test_vorbis.c:1-2](), [tests/vorbseek/vorbseek.c:6-7]().

```c
#define STB_VORBIS_HEADER_ONLY
#include "stb_vorbis.c"
```

### Compilation Macros

| Macro | Description |
|---|---|
| `STB_VORBIS_NO_PUSHDATA_API` | Disables push-based decoding APIs [stb_vorbis.c:174-174]() |
| `STB_VORBIS_NO_PULLDATA_API` | Disables pull-based decoding APIs [stb_vorbis.c:246-246]() |
| `STB_VORBIS_NO_STDIO` | Removes all dependencies on `stdio.h` [stb_vorbis.c:78-78]() |
| `STB_VORBIS_NO_INTEGER_CONVERSION` | Excludes float-to-integer PCM conversion functions [stb_vorbis.c:325-325]() |
| `STB_VORBIS_MAX_CHANNELS` | Sets the maximum supported channel count (default: 16) [stb_vorbis.c:510-512]() |

Sources: [stb_vorbis.c:78-512](), [tests/test_vorbis.c:1-2]()

## API Design: Pulldata, Pushdata, and Common Functions

### Input Models

1. **Pull API**: The decoder actively manages I/O via `stdio` or memory pointers (`stb_vorbis_open_filename`, `stb_vorbis_open_memory`) [stb_vorbis.c:257-285]().
2. **Push API**: The application supplies external buffers manually to the decoder (`stb_vorbis_open_pushdata`, `stb_vorbis_decode_frame_pushdata`), fitting network streams or custom ring buffers [stb_vorbis.c:183-214]().

```mermaid
flowchart LR
    subgraph PullAPI["PullAPI_stb_vorbis_open_filename"]
        direction LR
        File["FileSource"] --> PullHandle["stb_vorbis_handle"]
    end
    
    subgraph PushAPI["PushAPI_stb_vorbis_open_pushdata"]
        direction LR
        AppBuffer["AppBuffer"] -->|"stb_vorbis_decode_frame_pushdata"| PushHandle["stb_vorbis_handle"]
    end
    
    PullHandle --> PCMOutput["PCMAudioOutput"]
    PushHandle --> PCMOutput
```
Sources: [stb_vorbis.c:172-244](), [stb_vorbis.c:246-370]()

## Core Subsystems

- **Codebooks**: Huffman and multi-dimensional vector quantization lookup tables used to decode spectral data efficiently.
- **Floor (Type 1)**: Fits smooth spectral curves over the logarithmic frequency domain using piecewise linear interpolation.
- **Residue**: Encodes the difference between the spectral floor envelope and the actual MDCT audio coefficients.
- **IMDCT**: Inverse Modified Discrete Cosine Transform translates frequency coefficients back into time-domain windowed samples.

Sources: [stb_vorbis.c:1648-1833](), [stb_vorbis.c:2084-2284](), [stb_vorbis.c:2629-2682](), [stb_vorbis.c:3800-4000]()

## Seeking and Bisection Logic

Sample-exact seeking is implemented using a bisection search over the Ogg container pages, tracked by functions such as `stb_vorbis_seek` [stb_vorbis.c:55-57](), [stb_vorbis.c:298-313]().

### Testing Utilities (`vorbseek`)
The `vorbseek` harness (`tests/vorbseek/vorbseek.c`) validates seek precision by performing randomized seek operations across various file offsets and comparing extracted blocks against full reference decodes using `memcmp` [tests/vorbseek/vorbseek.c:14-53]().

Sources: [stb_vorbis.c:55-57](), [stb_vorbis.c:298-313](), [tests/vorbseek/vorbseek.c:14-53]()

## Memory Management

Memory allocation can be handled dynamically via standard C libraries or statically via `stb_vorbis_alloc` [stb_vorbis.c:118-122]().

```c
typedef struct
{
   char *alloc_buffer;
   int   alloc_buffer_length_in_bytes;
} stb_vorbis_alloc;
```

| Allocation Type | Purpose |
|---|---|
| **Setup Memory** | Persistent structures including codebooks and decoding trees [stb_vorbis.c:134-134]() |
| **Temp Memory** | Transient frame buffers allocated per decoding iteration [stb_vorbis.c:136-136]() |

Sources: [stb_vorbis.c:118-122](), [stb_vorbis.c:130-140]()

## Error Handling

Errors can be inspected through `stb_vorbis_get_error` or passed as error codes during initialization pointers [stb_vorbis.c:156-156](), [stb_vorbis.c:372-407]().

| Error Code | Meaning |
|---|---|
| `VORBIS_outofmem` | The provided `stb_vorbis_alloc` buffer was insufficient [stb_vorbis.c:383-383]() |
| `VORBIS_feature_not_supported` | Bitstream requests an unsupported feature (e.g., Floor 0) [stb_vorbis.c:386-386]() |
| `VORBIS_invalid_stream` | Stream header or packet data is malformed or corrupt [stb_vorbis.c:392-392]() |

Sources: [stb_vorbis.c:156-156](), [stb_vorbis.c:372-407]()

---

# Page: Waveform Synthesis (stb_hexwave)

# Waveform Synthesis (stb_hexwave)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- deprecated/stretch_test.c
- deprecated/stretchy_buffer.h
- stb_hexwave.h

</details>



`stb_hexwave` is a flexible anti-aliased (bandlimited) digital audio oscillator library that generates various waveform shapes made of line segments. It focuses specifically on solving the problem of generating artifact-free, morphable digital waveforms with a variety of spectra. The library provides capabilities for creating classic waveforms (sawtooth, square, triangle) and morphing between them without audio artifacts.

For Ogg Vorbis audio decoding functionality, see [4.1 Ogg Vorbis Decoding (stb_vorbis)]().

## 1. Overview

`stb_hexwave` provides a straightforward API for creating and manipulating digital audio oscillators. It handles the complex task of bandlimiting waveforms to avoid aliasing artifacts that normally occur with naive waveform generation at higher frequencies.

### 1.1 Code Entity Map: System Lifecycle
The following diagram maps high-level lifecycle stages to the specific functions defined in the header.

```mermaid
graph TD
    subgraph "stb_hexwave Lifecycle"
        Init["hexwave_init"]
        Create["hexwave_create"]
        Generate["hexwave_generate_samples"]
        Change["hexwave_change"]
        
        Init -->|"Initialize BLEP/BLAMP tables"| Create
        Create -->|"Configure HexWave struct"| Generate
        Generate -->|"Output audio samples"| Generate
        Change -->|"Modify oscillator parameters"| Generate
    end
```

Sources: [stb_hexwave.h:33-59](), [stb_hexwave.h:228-256]()

## 2. Waveform Parameterization

All waveforms in `stb_hexwave` are constructed from six line segments characterized by three main parameters plus a reflect flag. This parameterization allows for a wide variety of waveforms that can be morphed between smoothly.

### 2.1 Waveform Parameters to Code Entities
This diagram bridges the conceptual waveform parameters to the `HexWave` structure and API arguments.

```mermaid
graph LR
    subgraph "Hexwave Parameter Mapping"
        direction TB
        P["peak_time"] -->|"HexWave.peak_time"| OS["OscillatorState"]
        H["half_height"] -->|"HexWave.half_height"| OS
        Z["zero_wait"] -->|"HexWave.zero_wait"| OS
        R["reflect"] -->|"HexWave.reflect"| OS
        
        OS -->|"hexwave_generate_samples"| Out["AudioBuffer"]
    end
```

Sources: [stb_hexwave.h:60-105](), [stb_hexwave.h:241-247]()

### 2.2 Parameter Explanation

The waveform shape is defined by four key parameters passed to `hexwave_create` or `hexwave_change`:

| Parameter | Range | Description |
|-----------|-------|-------------|
| `reflect` | 0 or 1 | When 1, the waveform is reflected across the midpoint; when 0, the second half is a negative copy of the first. |
| `peak_time` | 0.0 to 1.0 | Controls the position of the peak (P) in the waveform. |
| `half_height` | any value | Controls the height (H) at the midpoint of the waveform. |
| `zero_wait` | 0.0 to 1.0 | Controls the duration (Z) the waveform stays at zero level. |

Sources: [stb_hexwave.h:60-82](), [stb_hexwave.h:241-247]()

### 2.3 Common Waveform Configurations

Classic waveforms are achieved by specific parameter sets:

| Waveform | reflect | peak_time | half_height | zero_wait |
|----------|---------|-----------|------------|-----------|
| Sawtooth | 1 | 0 | 0 | 0 |
| Square | 1 | 0 | 1 | 0 |
| Triangle | 1 | 0.5 | 0 | 0 |
| AlternatingSaw | 0 | 0 | 0 | 0 |
| Stairs | 0 | 0 | 1 | 0.5 |

Sources: [stb_hexwave.h:83-105]()

## 3. Implementation Details

### 3.1 The STB_HEXWAVE_IMPLEMENTATION Macro
Like other STB libraries, `stb_hexwave.h` uses the single-header design. The implementation must be created in exactly one C/C++ file using:
```c
#define STB_HEXWAVE_IMPLEMENTATION
#include "stb_hexwave.h"
```
Sources: [stb_hexwave.h:13-17]()

### 3.2 Dependency: stretchy_buffer.h
The library utilizes dynamic array patterns similar to `stretchy_buffer.h` for internal table management during initialization [deprecated/stretchy_buffer.h:35-100](). Stretchy buffers use a hidden header before the returned pointer to store `count` and `capacity` [deprecated/stretchy_buffer.h:152-160]().
- `sb_push`: Adds an element, potentially reallocating [deprecated/stretchy_buffer.h:68]().
- `sb_count`: Returns the number of elements [deprecated/stretchy_buffer.h:67]().
- `sb_free`: Deallocates the buffer [deprecated/stretchy_buffer.h:66]().

Sources: [deprecated/stretchy_buffer.h:1-160]()

### 3.3 Anti-Aliasing Techniques
The library employs band-limiting to prevent high-frequency artifacts:
1. **BLEP (Band-Limited stEP)**: Corrects discontinuities in the waveform value.
2. **BLAMP (Band-Limited rAMP)**: Corrects discontinuities in the waveform slope (derivative).

These tables are generated during `hexwave_init`.

Sources: [stb_hexwave.h:228-236]()

## 4. API Reference

### 4.1 Initialization and Shutdown
- `hexwave_init(int width, int oversample, float *user_buffer)`: Initializes global BLEP/BLAMP tables. `width` (4-64) controls anti-aliasing quality [stb_hexwave.h:228-236]().
- `hexwave_shutdown(float *user_buffer)`: Cleans up global resources [stb_hexwave.h:238-239]().

Sources: [stb_hexwave.h:228-239]()

### 4.2 Oscillator Management
- `hexwave_create(HexWave *hex, int reflect, float peak_time, float half_height, float zero_wait)`: Initializes a `HexWave` structure [stb_hexwave.h:241-247]().
- `hexwave_change(HexWave *hex, int reflect, float peak_time, float half_height, float zero_wait)`: Updates parameters [stb_hexwave.h:249-250]().
- `hexwave_generate_samples(float *output, int num_samples, HexWave *hex, float freq)`: Fills `output` with audio. `freq` is the target frequency divided by the sample rate [stb_hexwave.h:252-256]().

Sources: [stb_hexwave.h:241-256]()

## 5. Memory Management
`stb_hexwave` performs memory allocation only during `hexwave_init`. If a `user_buffer` is provided to `hexwave_init`, the library will use that memory instead of calling `malloc` [stb_hexwave.h:24-25]().
- **Oscillator state**: The `HexWave` struct can be allocated by the user on the stack, heap, or as a global [stb_hexwave.h:39]().
- **Internal tables**: Calculated once and shared across all oscillators [stb_hexwave.h:228-239]().

Sources: [stb_hexwave.h:24-25](), [stb_hexwave.h:39](), [stb_hexwave.h:228-239]()

---

# Page: Data Structures and Utilities

# Data Structures and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_connected_components.h
- stb_ds.h
- stb_dxt.h
- stb_sprintf.h
- tests/grid_reachability.c

</details>



This document covers the general-purpose data structures and utility functions provided by the STB libraries. These include powerful dynamic arrays, hash maps, string formatting, parsing tools, and mathematical utilities that form a foundation for efficient programming in C/C++.

## Overview

The Data Structures and Utilities section provides several single-header libraries that implement commonly needed programming tools with performance and simplicity in mind. These utilities solve frequent programming challenges with minimal dependencies and easy integration.

### System Mapping: Code Entities to Utilities
The following diagram maps high-level utility requirements to the specific code entities and files that implement them.

Title: Data Structures and Utilities Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        dyn_array["Dynamic Arrays"]
        h_map["Hash Maps"]
        str_fmt["String Formatting"]
        mem_leak["Memory Leak Detection"]
        grid_reach["Grid Reachability"]
        int_div["Integer Division"]
    end

    subgraph "Code Entity Space"
        stb_ds_h["stb_ds.h"]
        stb_sprintf_h["stb_sprintf.h"]
        stb_leakcheck_h["stb_leakcheck.h"]
        stb_conn_h["stb_connected_components.h"]
        stb_divide_h["stb_divide.h"]

        stb_ds_h -.-> arrput["arrput() / arrlen()"]
        stb_ds_h -.-> hmput["hmput() / hmget()"]
        stb_sprintf_h -.-> stbsp_sprintf["stbsp_sprintf()"]
        stb_sprintf_h -.-> stbsp_vsprintfcb["stbsp_vsprintfcb()"]
        stb_conn_h -.-> stbcc_init_grid["stbcc_init_grid()"]
        stb_divide_h -.-> stb_div_eucl["stb_div_eucl()"]
    end

    dyn_array --> stb_ds_h
    h_map --> stb_ds_h
    str_fmt --> stb_sprintf_h
    mem_leak --> stb_leakcheck_h
    grid_reach --> stb_conn_h
    int_div --> stb_divide_h
```
Sources: [stb_ds.h:1-21](), [stb_sprintf.h:63-84](), [stb_connected_components.h:1-8]()

---

## Dynamic Arrays and Hash Maps (stb_ds.h)

`stb_ds.h` provides typesafe dynamic arrays and hash maps for C and C++. It uses a unique "pointer-header" design where metadata (length, capacity) is stored in a hidden header before the memory address returned to the user [stb_ds.h:3-4]().

- **Dynamic Arrays**: Uses macros like `arrput` to append items and `arrlen` to retrieve counts [stb_ds.h:81-100]().
- **Hash Maps**: Supports structure-based maps with any key type using `hmput`/`hmget` [stb_ds.h:150-153]().
- **String Hash Maps**: Optimized for `char*` keys with an optional string arena for memory efficiency [stb_ds.h:151-153]().

For details, see [Dynamic Arrays and Hash Maps (stb_ds)](#5.1).

Sources: [stb_ds.h:1-21](), [stb_ds.h:69-148](), [stb_ds.h:149-174]()

---

## String Formatting (stb_sprintf.h)

`stb_sprintf.h` is a high-performance, small-footprint replacement for the standard C runtime `sprintf` family. It is significantly faster than standard CRT implementations—often by 4x to 10x for integers and floats [stb_sprintf.h:38-48]().

- **Precision**: Uses "double-double" (105-bit) precision for float-to-ASCII conversion to ensure round-trip perfection [stb_sprintf.h:88-91]().
- **Streaming**: Provides `stbsp_vsprintfcb`, a callback-based formatter that allows processing output in chunks without a massive destination buffer [stb_sprintf.h:75-82]().
- **Extensions**: Includes non-standard features like `%$` for SI metric suffixes (e.g., "1.0 k") and binary output via `%b` [stb_sprintf.h:107-122]().

For details, see [String Formatting (stb_sprintf)](#5.2).

Sources: [stb_sprintf.h:32-62](), [stb_sprintf.h:63-84](), [stb_sprintf.h:107-122]()

---

## Memory and Grid Management

This section covers specialized utilities for memory debugging, grid analysis, and mathematical consistency.

### Memory Leak Checking
`stb_leakcheck.h` provides simple wrappers for `malloc` and `free` to track allocations and detect leaks. Use `stb_leakcheck_dumpmem` to output un-freed blocks.

### Grid Connectivity
`stb_connected_components.h` implements a union-find based algorithm for reachability on 2D grids [stb_connected_components.h:58-72](). It is optimized for dynamic updates, allowing squares to be toggled between "open" and "solid" via `stbcc_update_grid` while maintaining component IDs efficiently [stb_connected_components.h:111-116]().

Title: Grid Connectivity Data Flow
```mermaid
graph LR
    subgraph "stb_connected_components.h"
        map["Input Map<br>(unsigned char*)"] --> init["stbcc_init_grid()"]
        init --> clusters["Cluster Partitioning<br>(sqrt N x sqrt N)"]
        clusters --> clumps["Local Clumps<br>(Intra-cluster Union-Find)"]
        clumps --> global["Global Connectivity<br>(Inter-cluster Union-Find)"]
        
        update["stbcc_update_grid()"] --> clusters
        query["stbcc_query_grid_node_connection()"] -.-> global
    end
```
Sources: [stb_connected_components.h:58-82](), [stb_connected_components.h:103-116]()

### Integer Division
`stb_divide.h` provides mathematically consistent integer division modes (Truncate, Floor, and Euclidean) that behave predictably with negative numbers.

For details, see [Memory and Grid Management](#5.3).

Sources: [stb_connected_components.h:1-25](), [tests/grid_reachability.c:151-182]()

---

# Page: Dynamic Arrays and Hash Maps (stb_ds)

# Dynamic Arrays and Hash Maps (stb_ds)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_ds.h
- stb_dxt.h
- stb_sprintf.h
- tests/stb_static.c
- tests/test_ds.c
- tests/test_ds_cpp.cpp
- tests/test_siphash.c
- tools/build_matrix.c

</details>



The `stb_ds.h` header provides simple, easy-to-use dynamic arrays and hash maps for C (also compatible with C++). It offers a minimalist yet powerful API that brings convenient, high-level data structures to C projects while maintaining a small footprint. As part of the STB library collection, it follows the single-header design philosophy for easy integration.

Sources: [stb_ds.h:1-12]()

## Overview

The library implements two core data structures through macro interfaces:

1.  **Dynamic Arrays** (`arr*` prefix) - Automatically resizing arrays with O(1) amortized insertion.
2.  **Hash Maps** (`hm*` prefix) and **String Hash Maps** (`sh*` prefix) - Hash tables with arbitrary key types and specialized string management modes.

```mermaid
graph TD
    subgraph "stb_ds.h Core Modules"
        DA["Dynamic Arrays<br>arr* macros"]
        HM["Hash Maps<br>hm* macros"]
        SHM["String Hash Maps<br>sh* macros"]
    end
    
    DA --> DAUsage["T* array = NULL;<br>arrput(array, value);"]
    HM --> HMUsage["struct { TK key; TV val; } *map = NULL;<br>hmput(map, key, val);"]
    SHM --> SHMUsage["struct { char* key; TV val; } *map = NULL;<br>shput(map, key_str, val);"]
```
Sources: [stb_ds.h:6-12](), [stb_ds.h:67-203]()

## Pointer-Header Design

The library uses a hidden metadata architecture. When a user declares a pointer `T* foo = NULL`, `stb_ds` allocates a contiguous block of memory where an internal header struct (`stbds_array_header`) resides immediately *before* the address returned to the user. This design permits type-safe operations on standard pointers without requiring wrapper structs.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        Header["stbds_array_header"]
        Data["UserPointer T* foo"]
    end
    Header ---|"stbds_header(a)"| Data
    Header --- MetaFields["length<br>capacity<br>hash_table<br>string_arena"]
```
Sources: [stb_ds.h:534-535](), [stb_ds.h:657-663](), [stb_ds.h:822-825]()

## Dynamic Arrays (`arr*` Macros)

Dynamic arrays automatically resize when capacity is reached. They provide functionality comparable to C++'s `std::vector` within plain C environments.

### Key Array Operations

| Macro | Description | Complexity |
| :--- | :--- | :--- |
| `arrlen(a)` | Returns the number of elements as a `ptrdiff_t` | O(1) |
| `arrput(a, v)` | Appends value `v` to array `a`, triggering reallocation if full | O(1) amortized |
| `arrpop(a)` | Removes and returns the final element of array `a` | O(1) |
| `arrdel(a, p)` | Deletes the element at index `p`, shifting subsequent elements | O(n) |
| `arrdelswap(a, p)` | Deletes element at index `p` by swapping with the final element | O(1) |
| `arrfree(a)` | Frees the backing store and resets the pointer to `NULL` | O(1) |

Sources: [stb_ds.h:81-147](), [stb_ds.h:538-556](), [tests/test_ds.c:69-70]()

## Hash Maps and String Maps (`hm*`/`sh*` Macros)

Hash maps store key-value pairs where elements reside in a dynamic array and a separate hash index structure maps keys to array indices.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        UserPtr["UserPointer T* map"] -->|"stbds_header()"| HDR["stbds_array_header"]
        HDR -->|"hash_table"| TAB["stbds_hash_table"]
        TAB -->|"buckets"| BKT["stbds_hash_bucket"]
        BKT -->|"indices"| Entry["Elements in T* array"]
    end
    
    fn_hmput["hmput()"] -->|"calls"| fn_stbds_hmput_key["stbds_hmput_key()"]
    fn_hmget["hmget()"] -->|"calls"| fn_stbds_hmget_key["stbds_hmget_key()"]
```
Sources: [stb_ds.h:822-841](), [stb_ds.h:1115-1130](), [stb_ds.h:1220-1235]()

## Hashing and SipHash

By default, the library uses a fast custom hash for 4-byte and 8-byte keys, and a weakened variant of SipHash for other data sizes. 

- **Compliance Mode**: Defining `#define STBDS_SIPHASH_2_4` forces specification-compliant SipHash-2-4 across all keys for robustness against hash-flooding attacks.
- **Testing**: `tests/test_siphash.c` exercises `stbds_hash_bytes` to verify consistency against reference test vectors.

Sources: [stb_ds.h:34-42](), [stb_ds.h:157-172](), [tests/test_siphash.c:1-21]()

## Resizing Hysteresis and Tombstones

- **Tombstones**: Hash map deletions utilize tombstone markers rather than immediate compaction, preserving probe chains until a rehash or rebuild occurs.
- **Hysteresis**: Hash maps and dynamic arrays implement resizing thresholds and growth factors (typically doubling capacity) to prevent thrashing during alternating insertions and deletions.

Sources: [stb_ds.h:980-1010](), [tests/test_ds.c:86-113]()

## String Arena Allocator

String hash maps (`sh_new_arena`) support string storage via an internal memory arena (`stbds_string_arena`). 

- **Mechanism**: Keys are copied into large, consecutively allocated memory blocks. 
- **Teardown**: Individual arena strings are never freed separately; calling `shfree()` releases all allocated arena blocks instantly, eliminating fine-grained memory overhead.

Sources: [stb_ds.h:276-292](), [stb_ds.h:605-656](), [stb_ds.h:1455-1480]()

## Test Suite (`test_ds` and `test_siphash`)

The library includes test harnesses under `tests/`:
- `tests/test_ds.c`: Implements comprehensive churn tests (`churn()`) performing heavy insertion, deletion, and probe-statistic analysis (`DS_STATS`).
- `tests/test_siphash.c`: Validates cryptographic byte-hashing routines under `STBDS_SIPHASH_2_4`.

Sources: [tests/test_ds.c:38-82](), [tests/test_siphash.c:1-21]()

---

# Page: String Formatting (stb_sprintf)

# String Formatting (stb_sprintf)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- deprecated/rrsprintf.h
- stb_ds.h
- stb_dxt.h
- stb_sprintf.h
- tests/test_dxt.c
- tests/test_easyfont.c
- tests/test_image.c
- tests/test_image_write.c
- tests/test_perlin.c
- tests/test_sprintf.c
- tests/test_voxel.c

</details>



## Purpose and Scope

`stb_sprintf` is a high-performance, fully-featured `sprintf` replacement library designed by Jeff Roberts at RAD Game Tools. It provides a drop-in replacement for standard C runtime formatting functions (`sprintf`, `snprintf`, `vsprintf`, `vsnprintf`) while delivering significant speed improvements (typically 4x to 10x faster) and a smaller code footprint (approximately 8KB with floating-point support, 4KB without). It ensures complete cross-platform format string consistency across MSVC, GCC, and Clang, and includes a legacy variant preserved under `deprecated/rrsprintf.h`.

Sources: [stb_sprintf.h:1-63](), [deprecated/rrsprintf.h:1-34]()

## Key Features

- **High Performance**: Optimized integer and floating-point conversion routines that bypass heavier standard library CRT overhead.
- **Double-Double Precision**: Employs an internal conversion method utilizing double-precision floats with error correction (double-doubles yielding ~105 bits of precision), ensuring round-trip bit-exact conversions for `atof()`.
- **Extended Specifiers and Formatting**:
    - **Binary Output**: `%b` specifier for integer binary representation.
    - **Metric and Binary Suffixes**: `%$` for SI metric suffixes, `%$$` for binary/IEC suffixes, and `%$$$` for JEDEC suffixes.
    - **Thousands Separator**: The `'` specifier (e.g., `%'d`) inserts grouping commas.
- **Callback-Based Streaming**: Allows chunked streaming via `stbsp_vsprintfcb` to handle arbitrarily large or constrained output targets.
- **Cross-Platform Consistency**: Uniform behavior for 64-bit integers and modifiers across diverse compilers.

Sources: [stb_sprintf.h:38-49](), [stb_sprintf.h:86-123]()

## API Reference

The library exposes formatting routines prefixed with `stbsp_` by default.

### Core Functions

| Function | Description |
| :--- | :--- |
| `stbsp_sprintf` | Formats an argument list into a provided buffer. |
| `stbsp_snprintf` | Formats an argument list into a buffer with a maximum count; always guarantees zero-termination. |
| `stbsp_vsprintf` | `va_list` variant of `stbsp_sprintf`. |
| `stbsp_vsnprintf` | `va_list` variant of `stbsp_snprintf`. |
| `stbsp_vsprintfcb` | Callback-driven formatter that acts as the internal workhorse for all string formatting. |
| `stbsp_set_separators` | Configures custom comma and period characters. |

Sources: [stb_sprintf.h:65-85]()

### Callback-Based Streaming (`stbsp_vsprintfcb`)
The workhorse function `stbsp_vsprintfcb` invokes a user-supplied callback whenever the internal buffer threshold (`STB_SPRINTF_MIN`, defaulting to 512 characters) is reached.

```c
typedef char * STBSP_SPRINTFCB( char const * buf, void * user, int len );
```
The callback receives the filled buffer segment and returns the next buffer to write into, or `0` to terminate conversion.

Sources: [stb_sprintf.h:75-82](), [tests/test_sprintf.c:155-160]()

Sources: [stb_sprintf.h:65-85](), [deprecated/rrsprintf.h:35-57]()

## Format Specifiers and Extensions

### Supported Types and Modifiers
- **Types**: `scuidBboXx p AaGgEefn`
- **Length Modifiers**: `hh`, `h`, `ll`, `j`, `z`, `t`, `I64`, `I32`, `I`

Sources: [stb_sprintf.h:5-6]()

### Suffix Extensions (`%$`)
- `%$d`: SI metric suffixes (k, M, G, T using powers of 1000).
- `%$$d`: Binary/IEC suffixes (Ki, Mi, Gi, Ti using powers of 1024).
- `%$$$d`: JEDEC suffixes.
- `%_$d`: Removes the space between the numerical value and the suffix.

Sources: [stb_sprintf.h:113-119]()

Sources: [stb_sprintf.h:5-6](), [stb_sprintf.h:109-122]()

## Internal Architecture

The library maps high-level formatting requests through parsing loops into optimized low-level conversion routines for integers and floating-point types.

### Code Entity Space Mapping

**Figure 1: API to Implementation Mapping**
```mermaid
graph TD
    subgraph "Public API Space"
        stbsp_sprintf["stbsp_sprintf"]
        stbsp_snprintf["stbsp_snprintf"]
        stbsp_vsprintfcb["stbsp_vsprintfcb"]
    end

    subgraph "Internal Processing Engine"
        stbsp__vsprintfcb_wrapper["Format Parser & Formatter Engine"]
        stbsp__real_to_str["stbsp__real_to_str (Double-Double)"]
        stbsp__int_to_str["Integer Digit-Pair Formatter"]
    end

    stbsp_sprintf --> stbsp_vsprintfcb
    stbsp_snprintf --> stbsp_vsprintfcb
    stbsp_vsprintfcb --> stbsp__vsprintfcb_wrapper
    stbsp__vsprintfcb_wrapper --> stbsp__real_to_str
    stbsp__vsprintfcb_wrapper --> stbsp__int_to_str
    stbsp__int_to_str --> DigitTable["Digit-Pair Lookup Table"]
```

Sources: [stb_sprintf.h:65-82](), [stb_sprintf.h:550-615]()

### Implementation Details

#### Integer Digit-Pair Optimization
Integer formatting avoids slow division loops by using a precomputed lookup table of digit pairs (`00` through `99`), processing two decimal digits per iteration via division by 100.

Sources: [stb_sprintf.h:608-615](), [stb_sprintf.h:710-730]()

#### Floating-Point Double-Double Conversion
Floating-point values are converted using error-corrected double-double arithmetic providing ~105 bits of precision, ensuring round-trip conversion accuracy.

Sources: [stb_sprintf.h:86-91](), [stb_sprintf.h:1042-1060]()

#### Data Flow and Callback Streaming

**Figure 2: Data Flow Through Formatting Pipeline**
```mermaid
flowchart LR
    subgraph "Input Space"
        fmt["Format String & va_list"]
    end

    subgraph "Core Parser"
        parser["stbsp_vsprintfcb"]
    end

    subgraph "Output Buffer & Callback"
        buf["Internal / User Buffer"]
        cb["STBSP_SPRINTFCB Callback"]
    end

    fmt --> parser
    parser --> buf
    buf -- "Buffer Full (STB_SPRINTF_MIN)" --> cb
    cb -- "Next Buffer" --> buf
```

Sources: [stb_sprintf.h:75-82](), [stb_sprintf.h:550-580]()

Sources: [stb_sprintf.h:86-91](), [stb_sprintf.h:608-615](), [stb_sprintf.h:1042-1060]()

## Configuration Macros and Deprecated Header

- `STB_SPRINTF_IMPLEMENTATION`: Defines the function implementations in the compilation unit.
- `STB_SPRINTF_NOFLOAT`: Omits floating-point support to reduce code size by ~4KB.
- `STB_SPRINTF_STATIC`: Limits symbol visibility by marking functions `static`.
- `STB_SPRINTF_MIN`: Controls the minimum buffer chunk size for callbacks (default 512).
- `deprecated/rrsprintf.h`: Contains the original `rrsprintf` implementation under RAD Game Tools naming conventions, retained for legacy compatibility.

Sources: [stb_sprintf.h:98-99](), [stb_sprintf.h:167-170](), [deprecated/rrsprintf.h:1-57]()

---

# Page: Memory and Grid Management

# Memory and Grid Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_connected_components.h
- stb_divide.h
- stb_easy_font.h
- stb_leakcheck.h
- stb_perlin.h
- stb_rect_pack.h
- stb_textedit.h
- stb_tilemap_editor.h
- stb_truetype.h
- tests/grid_reachability.c

</details>



This page documents STB's utilities for memory tracking (`stb_leakcheck.h`), grid connectivity management (`stb_connected_components.h`), and specialized integer division operations (`stb_divide.h`). These utilities provide efficient solutions for commonly needed low-level operations in game development and systems programming.

## 1. Memory Leak Detection (`stb_leakcheck.h`)

The `stb_leakcheck.h` library provides a diagnostic solution for finding memory leaks by wrapping standard C runtime allocation functions.

### 1.1 Implementation Mechanism
The library uses preprocessor macros to redirect `malloc`, `free`, and `realloc` calls to its own internal tracking functions [stb_leakcheck.h:142-144](). It maintains a doubly-linked list of active allocations using a hidden header structure.

**Memory Entity Mapping:**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_ALLOC["Dynamic Allocation"]
        NL_DUMP["Leak Reporting"]
    end

    subgraph "Code Entity Space"
        SLM["stb_leakcheck_malloc"]
        SLF["stb_leakcheck_free"]
        SLR["stb_leakcheck_realloc"]
        DUMP["stb_leakcheck_dumpmem"]
        INFO["struct malloc_info"]
    end

    NL_ALLOC --> SLM
    NL_ALLOC --> SLF
    NL_ALLOC --> SLR
    NL_DUMP --> DUMP
    SLM --> INFO
    SLR --> INFO
```
Sources: [stb_leakcheck.h:25-35](), [stb_leakcheck.h:142-149]()

### 1.2 Allocation Tracking
When an allocation is requested via `stb_leakcheck_malloc`, the library allocates extra space for a `malloc_info` header [stb_leakcheck.h:39]().
- **Header Metadata**: Stores the source file name (`file`), line number (`line`), allocation size (`size`), and list pointers (`next`, `prev`) [stb_leakcheck.h:27-33]().
- **Validation**: On `stb_leakcheck_free`, the pointer is offset back to the header [stb_leakcheck.h:55](). If `STB_LEAKCHECK_SHOWALL` is not defined, the node is unlinked from the global list and the underlying memory is freed via `free()` [stb_leakcheck.h:57-65]().
- **Reporting**: `stb_leakcheck_dumpmem()` traverses the global `mi_head` list and prints any allocations with non-negative sizes (indicating they were never freed) to `stdout` or a custom `STB_LEAKCHECK_OUTPUT_PIPE` [stb_leakcheck.h:35](), [stb_leakcheck.h:118-134]().

Sources: [stb_leakcheck.h:37-50](), [stb_leakcheck.h:52-68](), [stb_leakcheck.h:118-134]()

## 2. Grid Connectivity (`stb_connected_components.h`)

The `stb_connected_components.h` library tracks connected regions on 2D grids to test reachability between points. It is optimized for maps where traversability changes dynamically.

### 2.1 Hierarchical Union-Find Algorithm
The grid is partitioned into square "clusters" [stb_connected_components.h:58-62]().
1. **Local Clumps**: Within each cluster, a union-find disjoint set forest identifies locally connected components called "clumps" [stb_connected_components.h:60-64]().
2. **Global Connectivity**: A second union-find forest links clumps across cluster boundaries using adjacency lists [stb_connected_components.h:68-69]().
3. **Reachability**: Queries check if the clump IDs of two points belong to the same global connected component [stb_connected_components.h:70-72]().

**System Architecture:**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NS_INIT["Grid Initialization"]
        NS_UPDATE["Dynamic Traversal Update"]
        NS_QUERY["Reachability Testing"]
    end

    subgraph "Code Entity Space"
        CS_INIT["stbcc_init_grid"]
        CS_UPDATE["stbcc_update_grid"]
        CS_QUERY["stbcc_query_grid_node_connection"]
        CS_STRUCT["stbcc_grid"]
    end

    NS_INIT --> CS_INIT
    CS_INIT --> CS_STRUCT
    NS_UPDATE --> CS_UPDATE
    CS_UPDATE --> CS_STRUCT
    NS_QUERY --> CS_QUERY
    CS_QUERY --> CS_STRUCT
```
Sources: [stb_connected_components.h:58-82](), [stb_connected_components.h:88-117](), [stb_connected_components.h:134-135]()

### 2.2 Performance and Batching
- **Update Complexity**: Typically $O(N^{0.5})$ for single square updates, but can reach $O(N^{0.75})$ on degenerate maps like checkerboards [stb_connected_components.h:35-36]().
- **Batching**: Users can wrap multiple updates in `stbcc_update_batch_begin()` and `stbcc_update_batch_end()` to compute multiple updates more efficiently by deferring global recomputation [stb_connected_components.h:124-127]().
- **Memory**: Uses approximately 6–7 bytes per grid square [stb_connected_components.h:23]().

Sources: [stb_connected_components.h:23-37](), [stb_connected_components.h:124-127]()

## 3. Consistent Integer Division (`stb_divide.h`)

`stb_divide.h` provides mathematically consistent division and modulus operations for signed integers, abstracting away platform-specific C division behavior.

### 3.1 Division Modes
The library implements three distinct mathematical pairs [stb_divide.h:41-48]():

| Function | Mode | Division Behavior | Modulus Sign |
| :--- | :--- | :--- | :--- |
| `stb_div_trunc` | **Trunc** | Rounds toward zero | Same as dividend (`a`) [stb_divide.h:45]() |
| `stb_div_floor` | **Floor** | Rounds toward $-\infty$ | Same as divisor (`b`) [stb_divide.h:46]() |
| `stb_div_eucl` | **Eucl** | Rounds toward $sign(b) \cdot \infty$ | Always non-negative [stb_divide.h:47]() |

Sources: [stb_divide.h:41-48](), [stb_divide.h:94-99]()

### 3.2 Implementation Logic
The library detects if the host compiler uses truncating division via `C_INTEGER_DIVISION_TRUNCATES` [stb_divide.h:108-111](). If the platform behavior is different, it uses manual sign-checking and adjustment logic to enforce the requested mode, specifically handling `INT_MIN` overflows [stb_divide.h:147-200]().

**Logic Flow for `stb_div_floor`:**
```mermaid
flowchart TD
    A["Input v1, v2"] --> B{"Signs match?"}
    B -- "Yes" --> C["Standard division v1/v2"]
    B -- "No" --> D{"v1 >= 0 and v2 < 0?"}
    D -- "Yes" --> E["Check overflow and adjust"]
    D -- "No" --> F["Handle negative v1 cases"]
    E --> G["Return adjusted quotient"]
    F --> G
```
Sources: [stb_divide.h:164-186]()

---

# Page: Game Development Tools

# Game Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_easy_font.h
- stb_leakcheck.h
- stb_perlin.h
- stb_tilemap_editor.h
- stb_voxel_render.h
- tests/caveview/cave_mesher.c

</details>



This page documents the game development tools within the STB library, a collection of single-file, header-only utilities for creating games. These specialized tools support voxel rendering, procedural content generation, tilemap editing, and C-language lexing.

For general information about the STB library structure, see [Overview](#1). For information about image processing tools, see [Image Processing](#2).

## Overview of Tools

The STB game development tools provide focused functionality for specific game development needs:

| Tool | Purpose | Key Features |
|------|---------|--------------|
| `stb_voxel_render.h` | Creates 3D meshes for voxel worlds | Block types, shader generation, optimized mesh building [stb_voxel_render.h:13-17]() |
| `stb_tilemap_editor.h` | Embeddable level editor | In-game editing, multi-layer support, properties [stb_tilemap_editor.h:4-5](), [stb_tilemap_editor.h:103-106]() |
| `stb_perlin.h` | Procedural noise functions | 3D Perlin noise, fractals, ridge noise, turbulence [stb_perlin.h:16-62]() |
| `stb_herringbone_wang_tile.h` | Seamless tilemap generation | Wang tile-based map creation for consistent tile borders |
| `stb_c_lexer.h` | Lexer for C-like languages | Tokenization for custom scripts or shader pre-processing |
| `stb_include.h` | Recursive include processor | Useful for GLSL shader concatenation |
| `stb_easy_font.h` | Simple font rendering | Quick text display in 3D apps without textures [stb_easy_font.h:4-15]() |
| `stb_leakcheck.h` | Memory debugging | Detects memory leaks during development [stb_leakcheck.h:1]() |

Sources: [stb_voxel_render.h:13-17](), [stb_tilemap_editor.h:4-5](), [stb_perlin.h:16-62](), [stb_easy_font.h:4-15](), [stb_leakcheck.h:1]()

## Tools Relationships and Architecture

The following diagram illustrates how the game development tools relate to one another and the core engine systems they support.

### System Mapping: Game Development Subsystems
```mermaid
graph TD
    GameDev["Game Development Tools"]
    
    GameDev --> Rendering["Rendering Tools"]
    GameDev --> Level["Level Design Tools"]
    GameDev --> Procedural["Procedural Generation"]
    GameDev --> Scripting["Scripting & Data"]
    GameDev --> Utilities["Utility Tools"]
    
    Rendering --> VoxelRender["stb_voxel_render.h"]
    
    Level --> TilemapEditor["stb_tilemap_editor.h"]
    
    Procedural --> Perlin["stb_perlin.h"]
    Procedural --> WangTiles["stb_herringbone_wang_tile.h"]

    Scripting --> CLexer["stb_c_lexer.h"]
    Scripting --> IncludeProc["stb_include.h"]
    
    Utilities --> EasyFont["stb_easy_font.h"]
    Utilities --> LeakCheck["stb_leakcheck.h"]
    
    Perlin -.-> VoxelRender
    CLexer -.-> IncludeProc
```
Sources: [stb_voxel_render.h:1-6](), [stb_tilemap_editor.h:1-5](), [stb_perlin.h:1-2](), [stb_easy_font.h:1-2](), [stb_leakcheck.h:1-2]()

## Voxel Rendering (stb_voxel_render.h)

`stb_voxel_render.h` provides functionality for creating optimized triangle meshes from voxel data. It supports various block shapes beyond simple cubes, including half-height blocks and slopes [stb_voxel_render.h:47-50](). It generates GLSL shaders and coordinates vertex formats for the user [stb_voxel_render.h:15-17]().

For details, see [Voxel Rendering (stb_voxel_render)](#6.1).

### Core Data Structures
```mermaid
graph LR
    subgraph "Code Entity Space"
        MM["stbvox_mesh_maker"]
        ID["stbvox_input_description"]
        GV["stbvox_get_vertex_shader"]
        GF["stbvox_get_fragment_shader"]
    end
    
    MM -->|Configures| ID
    ID -->|Input| Pipeline["Meshing Pipeline"]
    Pipeline -->|Output| VB["Vertex Buffer"]
    GV -->|GLSL| Shader["GPU Program"]
    GF -->|GLSL| Shader
```
Sources: [stb_voxel_render.h:13-17](), [tests/caveview/cave_mesher.c:19-32]()

## Procedural Generation (stb_perlin, stb_herringbone_wang_tile)

Procedural generation in STB is handled by two primary libraries: `stb_perlin.h` for continuous noise and `stb_herringbone_wang_tile.h` for discrete tile-based generation.

- **Perlin Noise**: Implements Ken Perlin's 2002 "Improved Noise" [stb_perlin.h:26-27](). Includes fractal variants like FBM, ridge, and turbulence [stb_perlin.h:55-62]().
- **Wang Tiles**: Uses the herringbone layout to eliminate repeating patterns and ensure seamless edges. It can generate templates for hand-editing or generate maps at runtime.

For details, see [Procedural Generation (stb_perlin, stb_herringbone_wang_tile)](#6.2).

Sources: [stb_perlin.h:26-27](), [stb_perlin.h:55-62]()

## Tilemap Editor (stb_tilemap_editor.h)

`stb_tilemap_editor.h` is an embeddable editor that allows developers to integrate level design directly into their game executable [stb_tilemap_editor.h:4-5](). It uses a tile stack model where each coordinate can contain up to 32 images [stb_tilemap_editor.h:23-29](). The editor is memory-safe as it allocates all needed memory at initialization and never allocates during runtime [stb_tilemap_editor.h:149-153]().

For details, see [Tilemap Editor (stb_tilemap_editor)](#6.3).

### Editor Integration
| Component | Function / Macro | Role |
|-----------|------------------|------|
| Lifecycle | `stbte_create_map` | Allocates maximally-sized map and undo buffer [stb_tilemap_editor.h:149-153]() |
| Rendering | `STBTE_DRAW_TILE` | Callback to render a tile in the palette or map [stb_tilemap_editor.h:92-98]() |
| Properties | `stbte_get_properties` | Retrieves float-based property array for a tile [stb_tilemap_editor.h:110-114]() |

Sources: [stb_tilemap_editor.h:4-5](), [stb_tilemap_editor.h:23-29](), [stb_tilemap_editor.h:92-98](), [stb_tilemap_editor.h:110-114](), [stb_tilemap_editor.h:149-153]()

## C Lexer and Include Processing (stb_c_lexer, stb_include)

These tools facilitate the creation of custom C-like languages and pre-processors.

- **Lexing**: `stb_c_lexer.h` tokenizes strings into identifiers, strings, and numeric literals. The `stb_lexer` struct maintains the parse state.
- **Include Handling**: `stb_include.h` provides recursive `#include` processing, which is used in tools like `make_readme.c` to generate documentation.

For details, see [C Lexer and Include Processing (stb_c_lexer, stb_include)](#6.4).

### Lexer State Mapping
```mermaid
graph LR
    Input["char *input_stream"] --> Lexer["stb_lexer struct"]
    Lexer --> Token["long token"]
    Lexer --> Real["double real_number"]
    Lexer --> Str["char *string"]
    
    subgraph "stb_lexer Members"
    Lexer_Ptr["parse_point"]
    Lexer_Store["string_storage"]
    end
```
Sources: [stb_voxel_render.h:1-6]()

## Utility Tools

### Easy Font (stb_easy_font.h)
A bitmap font for 3D APIs designed for rapid deployment [stb_easy_font.h:4-9](). It builds characters out of quads directly in a vertex buffer, requiring no textures [stb_easy_font.h:14-15](). It assumes increasing Y is downwards [stb_easy_font.h:30-31]().

### Leak Check (stb_leakcheck.h)
A quick & dirty memory leak checker [stb_leakcheck.h:1](). It redefines `malloc`, `free`, and `realloc` via macros to track the file and line of every allocation [stb_leakcheck.h:142-144](). Use `stb_leakcheck_dumpmem()` to output current leaks [stb_leakcheck.h:118-125]().

Sources: [stb_easy_font.h:4-31](), [stb_leakcheck.h:1](), [stb_leakcheck.h:118-125](), [stb_leakcheck.h:142-144]()

---

# Page: Voxel Rendering (stb_voxel_render)

# Voxel Rendering (stb_voxel_render)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/stb_voxel_render_interview.md
- stb_voxel_render.h
- tests/caveview/README.md
- tests/caveview/cave_main.c
- tests/caveview/cave_mesher.c
- tests/caveview/cave_parse.c
- tests/caveview/cave_parse.h
- tests/caveview/cave_render.c
- tests/caveview/caveview.dsw
- tests/caveview/caveview.h
- tests/caveview/glext.h
- tests/caveview/glext_list.h
- tests/caveview/main.c
- tests/caveview/stb_gl.h

</details>



This page documents the `stb_voxel_render.h` library, a high-performance system for rendering large-scale voxel worlds. It provides a pipeline to convert dense 3D arrays of block data into optimized triangle meshes, along with the necessary GLSL shaders to render them with advanced features like ambient occlusion, multi-texturing, and custom geometry shapes.

## System Overview

The library operates by taking voxel data (block types, lighting, and geometry) and generating vertex and face data. It is designed to minimize mesh size while maintaining high visual fidelity through specialized encoding.

### Voxel Pipeline Diagram

```mermaid
graph TD
    subgraph "Data Input Space"
        A["stbvox_input_description"]
        B["Voxel Arrays (BlockID, Light)"]
    end

    subgraph "Processing Space (stb_voxel_render.h)"
        C["stbvox_mesh_maker context"]
        D["stbvox_make_mesh()"]
        E["Visibility Culling & Face Packing"]
    end

    subgraph "GPU Resource Space"
        F["Vertex Buffer (Attributes)"]
        G["Texture Buffer (Face Data)"]
        H["GLSL Shaders"]
    end

    B --> A
    A --> C
    C --> D
    D --> E
    E --> F
    E --> G
    F & G & H --> I["Final Rendered Frame"]
```

Sources: [stb_voxel_render.h:13-29](), [stb_voxel_render.h:142-160]()

## Key Components and Data Structures

The meshing process is driven by the `stbvox_mesh_maker` context and the `stbvox_input_description` Structure-of-Arrays (SoA) format.

### Context and Input

| Entity | Role |
| :--- | :--- |
| `stbvox_mesh_maker` | Opaque state holding the meshing progress, allowing for incremental mesh building [stb_voxel_render.h:726-751](). |
| `stbvox_input_description` | Defines the layout of the input voxel data, including pointers to block types, geometry, and lighting arrays [stb_voxel_render.h:785-832](). |
| `stbvox_set_input_stride()` | Configures the memory offsets for traversing the 3D voxel grid [stb_voxel_render.h:472-472](). |

### Code Entity Association

```mermaid
classDiagram
    class stbvox_mesh_maker {
        +uint8* buffer_start
        +uint8* buffer_end
        +uint8* face_buffer_start
        +uint8* face_buffer_end
    }
    class stbvox_input_description {
        +uint8* blocktype
        +uint8* lighting
        +uint8* geometry
        +uint8* color
        +stbvox_input_description* next_blocktype
    }
    stbvox_mesh_maker ..> stbvox_input_description : "consumes"
```

Sources: [stb_voxel_render.h:233-244](), [stb_voxel_render.h:726-832]()

## Meshing Pipeline

The meshing pipeline performs visibility culling (only generating faces between solid and empty/transparent blocks) and packs the resulting data into a compact format.

1.  **Initialization**: Call `stbvox_init_mesh_maker()` to setup the context [stb_voxel_render.h:436-436]().
2.  **Buffer Assignment**: Provide memory for the mesh using `stbvox_set_buffer()` [stb_voxel_render.h:444-444]().
3.  **Input Setup**: Define the voxel region using `stbvox_set_input_range()` and `stbvox_set_input_stride()` [stb_voxel_render.h:465-472]().
4.  **Generation**: Execute `stbvox_make_mesh()` which iterates through the volume and emits quads [stb_voxel_render.h:482-482]().

### Configuration Modes
The library supports different "Modes" to balance vertex size vs. feature set:
*   **Mode 0**: Uses only vertex attributes (32 bytes per quad). Easier to setup but heavier [stb_voxel_render.h:94-98]().
*   **Mode 1**: Uses a Texture Buffer Object (TBO) for face data (20 bytes per quad). Recommended for production [stb_voxel_render.h:100-103]().
*   **STBVOX_CONFIG_PREFER_TEXBUFFER**: Moves uniforms to TBOs to increase table sizes and avoid uniform limit bottlenecks [stb_voxel_render.h:105-110]().

Sources: [stb_voxel_render.h:90-113](), [tests/caveview/cave_mesher.c:19-21]()

## Geometry and VHeight

Beyond standard cubes, `stb_voxel_render` supports complex shapes using `GEOM` types:
*   **Slopes**: Diagonal floor/ceiling slopes (e.g., `STBVOX_GEOM_floor_slope_north_is_top`) [stb_voxel_render.h:677-677]().
*   **Slabs**: Half-height blocks (`STBVOX_GEOM_slab_lower`, `STBVOX_GEOM_slab_upper`) [stb_voxel_render.h:674-675]().
*   **VHeight**: Allows for continuous ground by specifying heights at the four corners of a voxel via `stbvox_input_description.vheight` [stb_voxel_render.h:683-688](), [stb_voxel_render.h:807-807]().
*   **Crossed Pairs**: Used for plants/flowers (X-shaped geometry) [stb_voxel_render.h:673-673]().

Sources: [stb_voxel_render.h:665-690](), [tests/caveview/cave_mesher.c:57-67]()

## Shaders and Rendering

The library provides integrated GLSL vertex and fragment shaders that handle complex lighting and texturing at the hardware level.

### Visual Features
*   **Texlerp Blending**: Per-vertex texture crossfade (3 bits) for smooth transitions between terrain types [stb_voxel_render.h:64-64]().
*   **Ambient Occlusion (AO)**: 6-bit per-vertex lighting/AO value [stb_voxel_render.h:63-63]().
*   **Multi-Texturing**: Supports two array textures per face with configurable blend modes (alpha composite or modulate/multiply) [stb_voxel_render.h:66-79]().
*   **Texture Rotation**: Per-face 2-bit rotation for texture matrices [stb_voxel_render.h:70-70]().

### Uniform Management
The shader state is managed via `stbvox_uniform_info`. Key uniforms include:
*   `STBVOX_UNIFORM_transform`: 3x3 matrix for mesh positioning [stb_voxel_render.h:568-568]().
*   `STBVOX_UNIFORM_color_table`: A 64-entry palette for face coloring and emissive properties [stb_voxel_render.h:572-572]().
*   `STBVOX_UNIFORM_face_data`: The TBO containing packed face attributes in Mode 1 [stb_voxel_render.h:567-567]().
*   `STBVOX_UNIFORM_texscale`: Scaling factors for texture projections [stb_voxel_render.h:570-570]().

Sources: [stb_voxel_render.h:529-600](), [tests/caveview/cave_render.c:197-285]()

## Caveview Demo

The `tests/caveview` project serves as a comprehensive example of using `stb_voxel_render.h` to visualize Minecraft Anvil worlds.

### Data Flow in Caveview

```mermaid
graph LR
    subgraph "Parsing"
        A["Region Files (.mca)"] --> B["cave_parse.c"]
        B --> C["NBT/Zlib Decode"]
    end
    subgraph "Meshing"
        C --> D["cave_mesher.c"]
        D --> E["stbvox_make_mesh"]
    end
    subgraph "Rendering"
        E --> F["cave_render.c"]
        F --> G["OpenGL Draw Calls"]
    end
```

Sources: [tests/caveview/README.md:69-85](), [tests/caveview/caveview.h:8-23](), [tests/caveview/cave_render.c:151-154]()

*   **`cave_parse.c`**: Handles NBT parsing and Zlib decompression of Minecraft `.mca` files [tests/caveview/cave_parse.c:191-210]().
*   **`cave_mesher.c`**: Maps Minecraft block IDs to `stbvox` geometry types (e.g., `geom_map`) and builds the meshes [tests/caveview/cave_mesher.c:57-133]().
*   **`cave_render.c`**: Manages OpenGL state, TBO uploads via `glTexBufferARB`, and frustum culling for generated chunks [tests/caveview/cave_render.c:139-182]().

### Performance Breakdown (from demo)
*   **40%**: Building mesh data [tests/caveview/README.md:79-79]().
*   **18%**: Converting Minecraft IDs to internal IDs [tests/caveview/README.md:77-77]().
*   **10%**: Reordering data from Z-major (Minecraft) to Y-major (stb) [tests/caveview/README.md:78-78]().
*   **25%**: File I/O and decompression [tests/caveview/README.md:76-76]().

Sources: [tests/caveview/README.md:69-85](), [tests/caveview/caveview.h:8-23](), [tests/caveview/cave_render.c:151-154]()

---

# Page: Procedural Generation (stb_perlin, stb_herringbone_wang_tile)

# Procedural Generation (stb_perlin, stb_herringbone_wang_tile)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/herringbone/license.txt
- data/map_01.png
- data/map_02.png
- data/map_03.png
- stb_easy_font.h
- stb_herringbone_wang_tile.h
- stb_leakcheck.h
- stb_perlin.h
- stb_tilemap_editor.h
- tests/herringbone.dsp
- tests/herringbone_generator.c
- tests/herringbone_map.c
- tests/herringbone_map.dsp

</details>



This document describes the procedural generation utilities available in the STB library, specifically focusing on Ken Perlin's noise algorithm and the Herringbone Wang Tile system. These utilities provide efficient tools for generating procedural textures, terrain, and other game assets.

For general game development tools in STB, see [Game Development Tools](#6).

## 1. Overview

The STB library provides two main procedural generation tools:

- `stb_perlin.h`: A simple implementation of Perlin noise for generating procedural textures, terrains, and organic patterns. It implements the "Revised Noise" function from 2002 [stb_perlin.h:26-27]().
- `stb_herringbone_wang_tile.h`: A system for creating seamless, non-repeating tile-based maps and textures using the Herringbone Wang Tile algorithm [stb_herringbone_wang_tile.h:12-15]().

These utilities are designed to be easy to integrate into existing projects following the STB single-header library pattern.

Sources: [stb_perlin.h:1-27](), [stb_herringbone_wang_tile.h:1-19]()

## 2. Perlin Noise (`stb_perlin.h`)

`stb_perlin.h` provides a standard 3D noise implementation and several fractal variants. The core function is `stb_perlin_noise3`, which computes a continuous random value at coordinates `(x, y, z)` [stb_perlin.h:16-23]().

### 2.1 Core Functions and Parameters

The noise functions support "wrapping," which allows the generation of seamless tiling noise at powers of two [stb_perlin.h:29-33]().

| Function | Description |
| :--- | :--- |
| `stb_perlin_noise3` | Standard 3D Perlin noise with optional power-of-two wrapping [stb_perlin.h:16-21](). |
| `stb_perlin_noise3_seed` | Variation of noise3 using an 8-bit seed to select different permutations [stb_perlin.h:35-45](). |
| `stb_perlin_noise3_wrap_nonpow2` | Advanced variant supporting non-power-of-two wrapping [stb_perlin.h:85](). |

Sources: [stb_perlin.h:16-88]()

### 2.2 Fractal Noise Variants

The library includes three common fractal noise functions that sum multiple "octaves" of noise to create more complex, natural-looking results [stb_perlin.h:48-53]().

- **FBM (Fractional Brownian Motion)**: `stb_perlin_fbm_noise3` sums octaves with a `gain` factor (typically 0.5) and `lacunarity` (typically 2.0) [stb_perlin.h:58-59]().
- **Ridge Noise**: `stb_perlin_ridge_noise3` creates sharp "ridges" by inverting the noise values, useful for mountain ranges [stb_perlin.h:55-56]().
- **Turbulence**: `stb_perlin_turbulence_noise3` uses the absolute value of the noise to create billowy, cloud-like patterns [stb_perlin.h:61-62]().

Sources: [stb_perlin.h:48-69]()

### 2.3 Implementation Details

The implementation uses a fixed permutation table `stb__perlin_randtab` of 512 entries to determine gradients [stb_perlin.h:96-132](). To reduce directional bias, the gradient hash indices are weighted via `stb__perlin_randtab_grad_idx` to ensure a more uniform distribution of the 12 possible gradient cases [stb_perlin.h:135-141]().

Perlin Noise Pipeline
```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        Coord["Input Coordinates"] --> Perm["Gradient Permutation"]
        Perm --> Blend["Quintic Blend"]
        Blend --> Output["Perlin Value"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CoordNode["stb_perlin_noise3(float x, float y, float z)"] --> PermNode["stb__perlin_randtab[512]"]
        PermNode --> GradNode["stb__perlin_randtab_grad_idx[512]"]
        GradNode --> OutputNode["stb_perlin_fbm_noise3()"]
    end

    Coord --- CoordNode
    Perm --- PermNode
    Blend --- GradNode
    Output --- OutputNode
```
Sources: [stb_perlin.h:16-85](), [stb_perlin.h:96-141]()

## 3. Herringbone Wang Tile System (`stb_herringbone_wang_tile.h`)

The Herringbone Wang Tile system is a specialized approach to procedural texture and map generation that utilizes a specific tiling pattern to avoid obvious repetition while maintaining seamless transitions [stb_herringbone_wang_tile.h:12-25]().

Herringbone Pipeline
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        Template["Template Generation"] --> TilesetCreation["Tileset Building"]
        TilesetCreation --> MapGeneration["Map Generation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        Gen["stbhw_make_template()"] -.-> Build["stbhw_build_tileset_from_image()"]
        Build -.-> Map["stbhw_generate_image()"]
    end

    Template --- Gen
    TilesetCreation --- Build
    MapGeneration --- Map
```

Sources: [stb_herringbone_wang_tile.h:10-25](), [stb_herringbone_wang_tile.h:169-187]()

### 3.1 Core Concepts and Constraints

The system relies on a "template" workflow. Users generate a template image via `stbhw_make_template()`, hand-edit it to include textures, and then load it using `stbhw_build_tileset_from_image()` where the library uses metadata encoded in the template's pixels to reconstruct tiling rules [stb_herringbone_wang_tile.h:16-25]().

#### Corner vs Edge Constraints

The system supports two constraint models for matching adjacent tiles:

- **Corner Constraints**: Tiles match based on the constraint IDs of their four corners [stb_herringbone_wang_tile.h:250-265]().
- **Edge Constraints**: Tiles match based on the constraint IDs of their six edges (for the 2:1/1:2 herringbone rectangles) [stb_herringbone_wang_tile.h:267-279]().

Sources: [stb_herringbone_wang_tile.h:16-29]()

### 3.2 Data Structures

The library uses three main data structures to manage the generation process:

- `stbhw_config`: Configuration structure for template generation (`is_corner`, `short_side_len`, `num_color`, `num_vary_x/y`) [stb_herringbone_wang_tile.h:231-237]().
- `stbhw_tile`: Represents a single tile with its constraint IDs (`a`, `b`, `c`, `d`, `e`, `f`) and raw RGB pixel data [stb_herringbone_wang_tile.h:198-208]().
- `stbhw_tileset`: Primary container for a loaded set of tiles, including arrays for horizontal (`h_tiles`) and vertical (`v_tiles`) orientations [stb_herringbone_wang_tile.h:210-218]().

Tileset Class Diagram
```mermaid
classDiagram
    class stbhw_config {
        +int is_corner
        +int short_side_len
        +int num_color[6]
        +int num_vary_x
        +int num_vary_y
    }
    class stbhw_tileset {
        +int is_corner
        +int short_side_len
        +stbhw_tile** h_tiles
        +stbhw_tile** v_tiles
        +int num_h_tiles
        +int num_v_tiles
    }
    class stbhw_tile {
        +signed char a
        +signed char b
        +signed char c
        +signed char d
        +signed char e
        +signed char f
        +unsigned char pixels[]
    }
    stbhw_tileset "1" *-- "many" stbhw_tile : contains
```

Sources: [stb_herringbone_wang_tile.h:198-237]()

## 4. API Reference

### 4.1 Template Generation
Template generation creates a guide image with encoded constraint information.

- `stbhw_get_template_size`: Calculates the required image dimensions for a given configuration [stb_herringbone_wang_tile.h:239-242]().
- `stbhw_make_template`: Fills a pixel buffer with the template image [stb_herringbone_wang_tile.h:245]().

Sources: [stb_herringbone_wang_tile.h:239-245]()

### 4.2 Tileset and Map Generation
- `stbhw_build_tileset_from_image`: Parses an edited template and populates an `stbhw_tileset` [stb_herringbone_wang_tile.h:176-177]().
- `stbhw_generate_image`: The core generator. It populates a target image buffer by selecting tiles that satisfy constraints [stb_herringbone_wang_tile.h:186-187]().

Sources: [stb_herringbone_wang_tile.h:170-187]()

## 5. Test Programs and Data

The repository includes tools and sample data to demonstrate the system:

- **herringbone_generator.c**: A command-line utility to create PNG templates based on corner or edge configurations [tests/herringbone_generator.c:9-87]().
- **herringbone_map.c**: A utility that takes a tileset image and generates a larger map [tests/herringbone_map.c:15-82]().
- **data/herringbone/**: Contains pre-generated template images for experimentation [stb_herringbone_wang_tile.h:65-67]().

Sources: [tests/herringbone_generator.c:1-87](), [tests/herringbone_map.c:1-82](), [stb_herringbone_wang_tile.h:63-72]()

## 6. Compilation and Configuration Macros

The library follows the standard STB single-header pattern. Define `STB_HERRINGBONE_WANG_TILE_IMPLEMENTATION` in one C/C++ file [stb_herringbone_wang_tile.h:33-35]().

| Macro | Purpose |
| :--- | :--- |
| `STB_HBWANG_RAND()` | Custom random number generator [stb_herringbone_wang_tile.h:37-39](). |
| `STB_HBWANG_ASSERT(x)` | Custom assertion macro [stb_herringbone_wang_tile.h:41-42](). |
| `STB_HBWANG_NO_REPITITION_REDUCTION` | Disables logic preventing same-tile adjacency in corner mode [stb_herringbone_wang_tile.h:48-52](). |
| `STB_HBWANG_MAX_X/Y` | Sets maximum map dimensions in multiples of tile side length (default 100x100) [stb_herringbone_wang_tile.h:54-62](). |

Sources: [stb_herringbone_wang_tile.h:31-62]()

---

# Page: Tilemap Editor (stb_tilemap_editor)

# Tilemap Editor (stb_tilemap_editor)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/easy_font_raw.png
- stb_easy_font.h
- stb_leakcheck.h
- stb_perlin.h
- stb_tilemap_editor.h
- tests/tilemap_editor_integration_example.c
- tools/easy_font_maker.c

</details>



The `stb_tilemap_editor.h` library is an embeddable tilemap editor designed for C/C++ applications [stb_tilemap_editor.h:1-4](). It provides a complete toolset for authoring tile-based maps with multi-layer tile stacks, property editing, tile linking, and an integrated immediate-mode GUI (IMGUI).

## Overview

The editor defines a tilemap as a 2D array of grid rectangles, where each rectangle contains a small stack of image tiles representing layers [stb_tilemap_editor.h:21-24](). It allows developers to embed the editing environment directly inside a game engine, eliminating the need to switch windows or use external XML parsers [stb_tilemap_editor.h:38-43]().

**Key limitations and constraints:**
- Maps are limited to a maximum dimension of 4096 x 4096 [stb_tilemap_editor.h:28]().
- Each map coordinate can hold a stack of at most 32 image layers [stb_tilemap_editor.h:29]().
- A map can use up to 32,768 distinct image tile IDs [stb_tilemap_editor.h:30]().
- Memory is fully pre-allocated during map creation (`stbte_create_map`), meaning zero dynamic allocations occur during editing operations [stb_tilemap_editor.h:149-153]().

Sources: [stb_tilemap_editor.h:19-31](), [stb_tilemap_editor.h:149-153]()

---

## Architecture and Data Model

### Core Components and Code Entities
The core runtime data is encapsulated in the `stbte_tilemap` structure. Memory buffers for tile stacks, floating-point properties, links, and the undo history are initialized upfront.

Diagram: Natural Language Space to Code Entity Space (Core Data Structures)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace:CoreEditorContext"
        MAP["Tilemap Context"]
        STACK["Tile Stack Array"]
        PROPS["Properties Buffer"]
        UNDO["Undo History Buffer"]
    end

    subgraph "CodeEntitySpace:ImplementationStructs"
        STBTE_MAP["stbte_tilemap"]
        DATA_PTR["short* data"]
        PROP_PTR["float* properties"]
        UNDO_BUF["unsigned char* undo_buffer"]
    end

    MAP --> STBTE_MAP
    STACK --> DATA_PTR
    PROPS --> PROP_PTR
    UNDO --> UNDO_BUF
```
Sources: [stb_tilemap_editor.h:365-402](), [stb_tilemap_editor.h:781-791]()

### Lifecycle Management
The editor's lifecycle revolves around explicit creation and update functions managed by the host application:
- `stbte_create_map`: Allocates the maximally-sized map, tile definitions, and fixed-size undo/copy buffers [stb_tilemap_editor.h:149-153](), [stb_tilemap_editor.h:365-375]().
- `stbte_define_tile`: Registers tile metadata, layer counts, and palette groupings [stb_tilemap_editor.h:387-389]().
- `stbte_tick`: Handles cursor blinking and internal time-dependent UI logic [stb_tilemap_editor.h:396-398]().
- `stbte_draw`: Executes the IMGUI layout engine and invokes rendering callbacks [stb_tilemap_editor.h:400-402]().

Sources: [stb_tilemap_editor.h:149-153](), [stb_tilemap_editor.h:365-402]()

---

## Draw Callbacks and IMGUI Internals

### IMGUI Layout and Rendering Callbacks
The editor does not assume any specific graphics API or windowing library. Instead, it relies on user-supplied macros and callbacks to render geometry and tiles:
- `STBTE_DRAW_RECT`: Invoked by the IMGUI layout engine to draw solid UI rectangles and panels [tests/tilemap_editor_integration_example.c:33-34]().
- `STBTE_DRAW_TILE`: Invoked when rendering map tiles and palette entries, receiving coordinate, tile ID, highlight mode, and property pointers [tests/tilemap_editor_integration_example.c:36-37]().

### Debug Text Rendering via `stb_easy_font`
For panel labels, properties, and tooltips, the editor uses `stb_easy_font.h`. This lightweight bitmap font generator builds vector-like quads directly into vertex buffers without texture overhead [stb_easy_font.h:1-14]().
- `stb_easy_font_print` populates an interleaved vertex buffer `(x, y, z, color)` for each string [stb_easy_font.h:24-42]().
- The editor internally streams these character quads to display all UI text cleanly across different rendering backends.

Diagram: Natural Language Space to Code Entity Space (UI and Rendering Pipeline)
```mermaid
graph LR
    subgraph "NaturalLanguageSpace:RenderingPipeline"
        UI_LAYOUT["IMGUI Layout Engine"]
        TILE_DRAW["Tile Palette & Map Renderer"]
        TEXT_GEN["Debug Text Generator"]
    end

    subgraph "CodeEntitySpace:FunctionsAndMacros"
        DRAW_FUNC["stbte_draw()"]
        CALLBACK_RECT["STBTE_DRAW_RECT"]
        CALLBACK_TILE["STBTE_DRAW_TILE"]
        FONT_PRINT["stb_easy_font_print()"]
    end

    UI_LAYOUT --> DRAW_FUNC
    DRAW_FUNC --> CALLBACK_RECT
    TILE_DRAW --> CALLBACK_TILE
    TEXT_GEN --> FONT_PRINT
```
Sources: [stb_tilemap_editor.h:400-402](), [stb_easy_font.h:1-49](), [tests/tilemap_editor_integration_example.c:33-37]()

---

## Property and Linking Systems

### The Property Model
All tile properties are stored internally as an array of `float` values associated with map tiles [stb_tilemap_editor.h:110-114](). The host application defines property types, names, and ranges using configuration macros:
- `STBTE_PROP_TYPE(n, tiledata, p)`: Specifies whether a property is an integer, float, or boolean [tests/tilemap_editor_integration_example.c:21]().
- `STBTE_PROP_NAME(n, tiledata, p)`: Returns the display string for property `n` [tests/tilemap_editor_integration_example.c:22]().
- `STBTE_PROP_MIN` / `STBTE_PROP_MAX`: Defines numerical bounds for slider widgets [tests/tilemap_editor_integration_example.c:23-24]().

### The Linking System
Tiles can establish directed links to other map tiles (one link per tile, though multiple tiles can link to a single target) [stb_tilemap_editor.h:124-129]().
- `STBTE_ALLOW_LINK(srctile, srcprop, desttile, destprop)`: Validates whether a connection can be established between source and destination tiles [tests/tilemap_editor_integration_example.c:27-28]().
- `STBTE_LINK_COLOR(...)`: Determines the debug line color for rendered links [tests/tilemap_editor_integration_example.c:30-31]().

Sources: [stb_tilemap_editor.h:108-136](), [tests/tilemap_editor_integration_example.c:19-38]()

---

## Undo Buffer and Integration

### Undo/Redo Implementation
The editor implements a fixed-size circular undo buffer that stores delta-compressed actions. Because memory is allocated upfront, undo and redo operations cannot fail due to heap exhaustion [stb_tilemap_editor.h:149-153]().

### Host Integration Example
Bridging windowing events (such as SDL mouse and keyboard inputs) to editor actions is performed via helper routines like `stbte_mouse_sdl` and `stbte_action` [tests/tilemap_editor_integration_example.c:46-59]().

```c
// Example SDL mouse event processing integration
void editor_process_sdl_event(SDL_Event *e) {
   switch (e->type) {
      case SDL_MOUSEMOTION:
      case SDL_MOUSEBUTTONDOWN:
      case SDL_MOUSEBUTTONUP:
      case SDL_MOUSEWHEEL:
         stbte_mouse_sdl(edit_map, e, 1.0f/editor_scale, 1.0f/editor_scale, 0, 0);
         break;
      case SDL_KEYDOWN:
         if ((e->key.keysym.mod & KMOD_CTRL) && e->key.keysym.scancode == SDL_SCANCODE_Z)
            stbte_action(edit_map, STBTE_act_undo);
         break;
   }
}
```
Sources: [stb_tilemap_editor.h:405-437](), [tests/tilemap_editor_integration_example.c:46-90]()

---

# Page: C Lexer and Include Processing (stb_c_lexer, stb_include)

# C Lexer and Include Processing (stb_c_lexer, stb_include)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_c_lexer.h
- stb_include.h
- tests/c_lexer_test.c
- tests/c_lexer_test.dsp
- tests/test_c_lexer.c
- tests/test_cpp_compilation.cpp
- tools/README.list
- tools/make_readme.c
- tools/unicode.c
- tools/unicode/unicode.dsp

</details>



This section documents the STB libraries dedicated to text processing for C-like languages and utility generation. `stb_c_lexer.h` provides a flexible, single-file lexer designed for recursive-descent parsers [stb_c_lexer.h:1-11](), while `stb_include.h` implements a recursive file include processor supporting `#include` and `#inject` directives with `#line` management, commonly utilized for managing GLSL shader sources [stb_include.h:1-23](). Additionally, this page covers `tools/make_readme.c`, a repository utility that leverages STB string and file functions to automatically generate project documentation [tools/make_readme.c:1-65]().

## C Lexer (`stb_c_lexer.h`)

`stb_c_lexer.h` is designed for developers building small C-like languages. It tokenizes an input stream into standard syntactic categories such as identifiers, integer literals, floating-point literals, and string literals [stb_c_lexer.h:1-11]().

### The `stb_lexer` Struct

The lexer maintains its active state in the `stb_lexer` structure. It tracks the input source boundaries, string storage buffers, and current token metadata [stb_c_lexer.h:113-132]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `input_stream` | `char*` | Pointer to the start of the source text [stb_c_lexer.h:116](). |
| `eof` | `char*` | Pointer to the end of the input stream [stb_c_lexer.h:117](). |
| `parse_point` | `char*` | Current scanning position in the input stream [stb_c_lexer.h:118](). |
| `string_storage` | `char*` | User-provided buffer for parsed token strings [stb_c_lexer.h:119](). |
| `string_storage_len` | `int` | Length of the string storage buffer [stb_c_lexer.h:120](). |
| `token` | `long` | Current token type (e.g., `CLEX_id`, `CLEX_intlit`) [stb_c_lexer.h:127](). |
| `int_number` | `long` | Parsed integer value when `token` is an integer literal [stb_c_lexer.h:129](). |
| `real_number` | `double` | Parsed floating-point value when `token` is a float literal [stb_c_lexer.h:128](). |
| `where_firstchar` | `char*` | Pointer to the start of the token for diagnostics [stb_c_lexer.h:123](). |

### Tokenization Process and Data Flow

The lexer is initialized using `stb_c_lexer_init` and advanced by calling `stb_c_lexer_get_token` [stb_c_lexer.h:144-152](). 

**Lexer Data Flow and Code Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SourceStream"] --> B["ParserState"]
    end

    subgraph "CodeEntitySpace"
        B --> C["stb_lexer"]
        C --> D["stb_c_lexer_init()"]
        D --> E["stb_c_lexer_get_token()"]
        E --> F{"TokenEvaluation"}
        F -- "IdentifierOrString" --> G["stb_lexer.string"]
        F -- "IntegerLiteral" --> H["stb_lexer.int_number"]
        F -- "FloatLiteral" --> I["stb_lexer.real_number"]
        G --> J["stb_lexer.string_storage"]
    end

    Sources["Sources: [stb_c_lexer.h:113-132](), [stb_c_lexer.h:144-152]()"]
```

### Configuration Macros

The lexer's grammar rules are customized by defining `Y`/`N` preprocessor macros prior to including the implementation block [stb_c_lexer.h:47-106]().

*   **Integer Formats**: `STB_C_LEX_C_DECIMAL_INTS`, `STB_C_LEX_C_HEX_INTS`, `STB_C_LEX_C_OCTAL_INTS` control number base parsing [stb_c_lexer.h:60-62]().
*   **Strings and Characters**: `STB_C_LEX_C_DQ_STRINGS`, `STB_C_LEX_C_SQ_STRINGS`, `STB_C_LEX_C_CHARS` handle quoting styles [stb_c_lexer.h:66-68]().
*   **Operators and Punctuation**: `STB_C_LEX_C_COMPARISONS`, `STB_C_LEX_C_LOGICAL`, `STB_C_LEX_C_SHIFTS`, `STB_C_LEX_C_ARITHEQ` enable specific operator sets [stb_c_lexer.h:71-81]().
*   **Preprocessor Handling**: `STB_C_LEX_DISCARD_PREPROCESSOR` determines whether preprocessor directives are ignored [stb_c_lexer.h:100-101]().

Sources: [stb_c_lexer.h:47-132](), [stb_c_lexer.h:144-152](), [tests/c_lexer_test.c:1-44]()

## Recursive Include Processing (`stb_include.h`)

`stb_include.h` processes `#include "filename"` and `#inject` directives by recursively loading files and concatenating them into a unified memory buffer [stb_include.h:1-16](). This is especially valuable for GLSL shaders that lack native include syntax across all graphics driver implementations.

### Key Functions

*   `stb_include_file(filename, ...)`: Loads a file from disk and performs recursive include processing [stb_include.h:48]().
*   `stb_include_string(str, ...)`: Performs include expansion on an in-memory null-terminated string [stb_include.h:41]().
*   `stb_include_strings(strs, count, ...)`: Concatenates an array of strings before executing include processing [stb_include.h:43-44]().
*   `stb_include_find_includes(text, ...)`: Scans source text to locate `#include` and `#inject` tokens, populating an internal `include_info` tracking array [stb_include.h:77-158]().

### Special Directives

1.  **`#include "foo"`**: Replaced by the contents of the file located relative to `path_to_includes` [stb_include.h:6-11]().
2.  **`#inject`**: Replaced dynamically by the injection string passed into the API functions [stb_include.h:13-15]().
3.  **`#line` Directives**: Automatically injected to preserve original file and line references for downstream compilation and error reporting [stb_include.h:8-9](), [stb_include.h:194-210]().

### GLSL Support

Defining `STB_INCLUDE_LINE_GLSL` reconfigures the generator to output GLSL-compliant numeric `#line` syntax rather than traditional filename strings [stb_include.h:19-20](), [stb_include.h:196-205]().

**Include Processing Data Flow and Code Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ShaderSource"] --> B["IncludeDirectory"]
    end

    subgraph "CodeEntitySpace"
        B --> C["stb_include_file()"]
        C --> D["stb_include_load_file()"]
        D --> E["stb_include_find_includes()"]
        E --> F["include_info"]
        F --> G{"DirectiveType"}
        G -- "#include" --> H["LoadSubFile"]
        G -- "#inject" --> I["InsertInjectString"]
        H --> J["stb_include_string()"]
        I --> J
        J --> K["ConcatenatedBuffer"]
    end

    Sources["Sources: [stb_include.h:41-48](), [stb_include.h:59-75](), [stb_include.h:77-158]()"]
```

Sources: [stb_include.h:1-210]()

## README Generation Utility (`tools/make_readme.c`)

The `tools/make_readme.c` utility automates the generation of the repository's main `README.md` file by inspecting library headers and metadata lists [tools/make_readme.c:1-65]().

### Implementation Details

The script utilizes core helpers from `stb.h` to execute its tasks:
*   **File Reading**: Calls `stb_file()` to load `README.header.md` and `README.footer.md` into memory buffers [tools/make_readme.c:8-9]().
*   **Line Parsing**: Calls `stb_stringfile()` to read `README.list`, parsing catalog entries line by line [tools/make_readme.c:10](), [tools/README.list:1-21]().
*   **Tokenization**: Uses `stb_tokens_stripwhite()` to break pipe-delimited records [tools/make_readme.c:19]().
*   **Metric Calculation**: Opens individual library headers, extracts version numbers, and tallies total lines of C code [tools/make_readme.c:21-31](), [tools/make_readme.c:50-59]().

**Documentation Pipeline**

```mermaid
graph TD
    subgraph "InputSpace"
        A["README.header.md"]
        B["README.list"]
        C["README.footer.md"]
        D["stb_*.h"]
    end

    subgraph "Execution"
        B --> E["stb_stringfile()"]
        E --> F["stb_tokens_stripwhite()"]
        F --> G["LineCounter"]
        A --> H["fopen(README.md)"]
        G --> H
        C --> H
    end

    Sources["Sources: [tools/make_readme.c:8-21](), [tools/make_readme.c:50-59]()"]
```

Sources: [tools/make_readme.c:1-65](), [tools/README.list:1-21]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- tests/Makefile
- tests/image_write_test.c
- tests/stb.dsp
- tests/test_c_compilation.c
- tests/test_truetype.c

</details>



The STB libraries employ a multi-faceted approach to quality assurance, balancing legacy compatibility with modern automated testing [tests/Makefile:1-12](), [tests/stb.dsp:1-3](). The infrastructure includes a comprehensive suite of individual library tests, cross-compiler validation (C and C++), and deep integration with automated fuzzing platforms to ensure robustness against malformed input [tests/Makefile:8-12]().

## Test Suite Organization

The testing infrastructure is primarily located within the `tests/` directory [tests/Makefile:1-12](). It is designed to validate the libraries across different build environments, including Linux-based GCC/Clang systems and legacy Windows environments using Visual Studio [tests/stb.dsp:1-3]().

Build automation is handled via a central `Makefile` executing `make all` [tests/Makefile:8-9](), which is integrated with CI pipelines such as Travis CI across `AMD64` and `ppc64le` architectures [.travis.yml:1-8](). For Windows developers, legacy Visual Studio project files (`stb.dsp`) are maintained [tests/stb.dsp:1-3](). Compilation tests like `test_c_compilation.c` and `test_cpp_compilation.cpp` ensure single-header implementations link correctly without symbol collisions [tests/test_c_compilation.c:1-32](), [tests/Makefile:10]().

For details, see [Test Suite Organization](#7.1).

Title: Testing Infrastructure Mapping
```mermaid
graph TD
    subgraph "Build_Systems"
        MAKE["tests/Makefile"]
        DSP["tests/stb.dsp"]
        TRAVIS[".travis.yml"]
    end

    subgraph "Compilation_Tests"
        C_COMP["test_c_compilation.c"]
        CPP_COMP["test_cpp_compilation.cpp"]
    end

    subgraph "Feature_Tests"
        IMG_TEST["test_image.c"]
        WR_TEST["image_write_test.c"]
        DS_TEST["test_ds.c"]
        VORB_TEST["test_vorbis.c"]
        TT_TEST_C["test_truetype.c"]
    end

    TRAVIS -->|"executes"| MAKE
    MAKE --> C_COMP
    MAKE --> CPP_COMP
    DSP -->|"defines"| VORBIS_MACRO["VORBIS_TEST"]
    DSP -->|"defines"| TT_MACRO["TT_TEST"]
    VORBIS_MACRO --> VORB_TEST
    TT_MACRO --> TT_TEST_C
    TT_TEST_C -->|"calls"| TT_INIT["stbtt_InitFont"]
```
Sources: [tests/Makefile:1-12](), [tests/stb.dsp:45-69](), [tests/test_c_compilation.c:1-32](), [.travis.yml:1-8](), [tests/test_truetype.c:49-49]()

---

## Fuzzing and Security Testing

Given that many STB libraries process untrusted data from the internet, security testing is a high priority. The test suite integrates with OSS-Fuzz and provides dedicated harnesses like `stbi_read_fuzzer.c` paired with `fuzz_main.c` to test image decoding robustness [tests/Makefile:12]().

Additional regression suites such as `image_write_test.c` validate channel order preservation and serialization accuracy across output formats like PNG, BMP, TGA, and HDR [tests/image_write_test.c:20-52](). AddressSanitizer integration (`-fsanitize=address`) is supported via the build configuration for local debugging [tests/Makefile:5-6]().

For details, see [Fuzzing and Security Testing](#7.2).

Title: Fuzzing and Security Data Flow
```mermaid
graph LR
    subgraph "Fuzzing_Drivers"
        FUZZ_MAIN["fuzz_main.c"]
        STBI_FUZZ["stbi_read_fuzzer.c"]
    end

    subgraph "Library_Entry_Points"
        STBI_LOAD["stbi_load_from_memory"]
        STBI_INFO["stbi_info_from_memory"]
    end

    subgraph "Security_Monitoring"
        ASAN["-fsanitize=address"]
    end

    FUZZ_MAIN --> STBI_FUZZ
    STBI_FUZZ --> STBI_LOAD
    STBI_FUZZ --> STBI_INFO
    STBI_LOAD --> ASAN
```
Sources: [tests/Makefile:6-12](), [tests/test_image.c:7]()

---

## Summary of Testing Files

| Category | Files | Purpose |
| :--- | :--- | :--- |
| **Project Files** | `stb.dsp` | Visual Studio 6.0 compatibility [tests/stb.dsp:1-3]() |
| **Automation** | `Makefile`, `.travis.yml` | Linux/CI build and execution [tests/Makefile:1-12](), [.travis.yml:1-8]() |
| **Compilation** | `test_c_compilation.c`, `test_cpp_compilation.cpp` | Verify C/C++ compatibility [tests/test_c_compilation.c:1-32](), [tests/Makefile:10]() |
| **Fuzzing** | `stbi_read_fuzzer.c`, `fuzz_main.c` | Robustness against malformed inputs [tests/Makefile:12]() |
| **Unit Tests** | `test_ds.c`, `test_sprintf.c`, `test_vorbis.c` | Individual library validation [tests/stb.dsp:197-234]() |

Sources: [tests/stb.dsp:1-244](), [tests/Makefile:1-12](), [.travis.yml:1-8]()

---

# Page: Test Suite Organization

# Test Suite Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- tests/Makefile
- tests/image_test.dsp
- tests/image_write_test.c
- tests/pg_test/pg_test.c
- tests/prerelease/stb_lib.h
- tests/stb.dsp
- tests/stb.dsw
- tests/stb_cpp.dsp
- tests/stblib.dsp
- tests/stblib_test.c
- tests/stblib_test_companion.c
- tests/test_c_compilation.c
- tests/test_dxt.c
- tests/test_easyfont.c
- tests/test_image.c
- tests/test_image_write.c
- tests/test_perlin.c
- tests/test_sprintf.c
- tests/test_truetype.c
- tests/test_voxel.c

</details>



The `stb` repository maintains a comprehensive test infrastructure designed to ensure the portability, correctness, and robust integration of its single-header libraries across diverse compilers (C and C++), operating systems, and CPU architectures. The test suite is located in the `tests/` directory and integrates automated CI scripts, standard Makefiles, and legacy Microsoft Developer Studio project files [tests/Makefile:1-12](), [.travis.yml:1-8](), [tests/stb.dsw:1-158]().

## Infrastructure Overview

The test architecture verifies three fundamental aspects of library usage:
1.  **Compilation Validation**: Ensuring that headers compile cleanly under strict C (`-std=c89` / standard C) and C++ compilation modes without generating warnings or errors [tests/Makefile:9-10]().
2.  **Functional Testing**: Specialized per-library verification suites (e.g., `test_ds.c`, `test_sprintf.c`, `test_truetype.c`) that execute logic checks and performance verification [tests/stb.dsp:189-234]().
3.  **Linkage Testing**: Verifying multi-file inclusion patterns where headers are instantiated in one translation unit and consumed across others via `stblib.dsp` [tests/stb.dsw:111-120]().

### Build Systems and Test Orchestration

The following diagram details how build orchestration files invoke verification targets and compile test sources against the header library set.

**Test Build Flow**
```mermaid
graph TD
    TravisCI[".travis.yml"] --> MakeMakefile["tests/Makefile"]
    Workspace["tests/stb.dsw"] --> ProjectStb["tests/stb.dsp"]
    Workspace --> ProjectCpp["tests/stb_cpp.dsp"]
    Workspace --> ProjectImg["tests/image_test.dsp"]
    Workspace --> ProjectStblib["tests/stblib.dsp"]

    MakeMakefile --> TestCComp["tests/test_c_compilation.c"]
    MakeMakefile --> TestCppComp["tests/test_cpp_compilation.cpp"]
    MakeMakefile --> ImageWriteTest["tests/image_write_test.c"]
    MakeMakefile --> ImageFuzzer["tests/fuzz_main.c"]

    ProjectStb --> TestCComp
    ProjectStb --> TestTruetype["tests/test_truetype.c"]
    ProjectImg --> ImageTest["tests/image_test.c"]
    ProjectStblib --> StblibTest["tests/stblib_test.c"]
```
Sources: [tests/Makefile:1-12](), [tests/stb.dsw:1-158](), [.travis.yml:1-8](), [tests/stb.dsp:87-244]()

## Linux and CI Configuration

Linux building and automated continuous integration rely on a standard GNU `Makefile` and Travis CI definitions [.travis.yml:1-8](), [tests/Makefile:1-12]().

### Makefile-Based Compilation
The `tests/Makefile` establishes compiler flags, disables specific pointer-cast warnings, and activates testing instrumentation flags like `STB_DIVIDE_TEST` [tests/Makefile:1-3](). 
*   **C Compilation Target**: Invokes `$(CC)` with `-I..` to compile `test_c_compilation.c` and per-library test drivers (`test_c_lexer.c`, `test_dxt.c`, `test_easyfont.c`, `test_image.c`, `test_image_write.c`, `test_perlin.c`, `test_sprintf.c`, `test_truetype.c`, `test_voxel.c`) alongside `stb_vorbis.c` [tests/Makefile:9]().
*   **C++ Compilation Target**: Compiles `test_cpp_compilation.cpp` under `-std=c++0x` to catch language compatibility regressions [tests/Makefile:10]().
*   **Specialized Targets**: Compiles `image_write_test.c` utilizing the `IWT_TEST` preprocessor definition [tests/Makefile:11]() and links the fuzzing harness via `fuzz_main.c` and `stbi_read_fuzzer.c` [tests/Makefile:12]().

### Travis CI Integration
Continuous integration is driven by `.travis.yml`, which targets `AMD64` and `ppc64le` architectures under a C language environment [.travis.yml:1-4](). The execution phase switches to the `tests/` directory and invokes `make all` [.travis.yml:6-8]().

Sources: [tests/Makefile:1-12](), [.travis.yml:1-8]()

## Visual Studio Infrastructure

For Windows environments, the repository includes legacy Microsoft Developer Studio workspace (`.dsw`) and project (`.dsp`) files compatible with MSVC 6.0 and subsequent upgrades [tests/stb.dsw:1-158](), [tests/stb.dsp:1-236]().

### Workspace and Project Layout
The `stb.dsw` workspace aggregates projects for distinct modules and testing utilities [tests/stb.dsw:1-158]():
*   **stb.dsp**: The primary console application project containing general unit tests, `test_c_compilation.c`, and references to all headers [tests/stb.dsp:69-234](). It utilizes preprocessor configurations such as `VORBIS_TEST` in Release configurations [tests/stb.dsp:45]() and `TT_TEST` in Debug configurations [tests/stb.dsp:69]().
*   **stb_cpp.dsp**: Dedicated project compiling `test_cpp_compilation.cpp` and `stb_vorbis.c` in C++ mode [tests/stb_cpp.dsp:1-98]().
*   **image_test.dsp**: Compiles image verification targets including `image_test.c` and `image_write_test.c` [tests/image_test.dsp:1-103]().
*   **stblib.dsp**: Validates multi-file linkage using `stblib_test.c` and `stblib_test_companion.c` [tests/stblib.dsp:1-102]().

Sources: [tests/stb.dsw:1-158](), [tests/stb.dsp:1-236](), [tests/stb_cpp.dsp:1-98](), [tests/image_test.dsp:1-103](), [tests/stblib.dsp:1-102]()

## Per-Library Test Programs

Individual headers feature dedicated test scripts to validate their APIs and edge cases.

| Test Source File | Target Library | Primary Verification Role |
| :--- | :--- | :--- |
| `tests/test_ds.c` | `stb_ds.h` | Validates dynamic arrays, hash maps, and churn operations (`churn()`) [tests/stb.dsp:197-198]() |
| `tests/test_sprintf.c` | `stb_sprintf.h` | Formatted string validation using `stbsp_sprintf` across type ranges via `CHECK1` through `CHECK9` macros [tests/test_sprintf.c:28-42]() |
| `tests/test_truetype.c` | `stb_truetype.h` | Validates font parsing via `stbtt_InitFont`, glyph rasterization, and SDF packing via `stbtt_PackBegin` [tests/test_truetype.c:21-79]() |
| `tests/test_c_compilation.c`| Multi-library | Defines all `STB_*_IMPLEMENTATION` macros in a single translation unit to prove header coexistence [tests/test_c_compilation.c:1-32]() |
| `tests/image_write_test.c` | `stb_image_write.h` | Renders patterns across PNG, BMP, TGA, JPEG, and HDR formats with vertical flip checks [tests/image_write_test.c:20-52]() |

### Detailed Test Harness Mechanics
*   **Data Structures (`test_ds.c`)**: Executes stress tests via `churn()` routines, confirming internal load factors, hash collisions, and deletion tombstones.
*   **String Formatting (`test_sprintf.c`)**: Defines `CHECK` macros that compare `stbsp_sprintf` output against expected strings and return lengths, checking edge cases for floating-point rounding and pointer formatting [tests/test_sprintf.c:28-42]().
*   **TrueType Font Engine (`test_truetype.c`)**: Initialized via `stbtt_InitFont` using a font buffer (e.g., `DejaVuSans.ttf`), testing subpixel rendering paths, bitmap baking, and signed distance field extraction via `stbtt_GetCodepointSDF` [tests/test_truetype.c:47-90]().

Sources: [tests/stb.dsp:189-234](), [tests/test_sprintf.c:28-42](), [tests/test_truetype.c:21-97](), [tests/test_c_compilation.c:1-32](), [tests/image_write_test.c:20-52]()

## Multi-File Linkage and `stblib`

Because single-header libraries require implementation macros (`STB_*_IMPLEMENTATION`) in exactly one translation unit, the test suite includes specific multi-file integration targets via `stblib.dsp` [tests/stblib.dsp:1-102]().

### Implementation Mapping
The pattern ensures that when one source file defines the implementation macro, companion source files can safely include the header and call functions without duplicate symbol linker errors.

**Multi-File Linkage Flow**
```mermaid
graph LR
    SubA["tests/stblib_test.c"] -- "Defines STB_REGEX_IMPLEMENTATION" --> HeaderMacro["stb_regex.h"]
    SubB["tests/stblib_test_companion.c"] -- "Includes without macro" --> HeaderDecl["stb_regex.h"]
    HeaderMacro --> BinaryLink["stblib.dsp Build Output"]
    HeaderDecl --> BinaryLink
```
Sources: [tests/stblib.dsp:81-102](), [tests/stblib.dsp:91-99]()

---

# Page: Fuzzing and Security Testing

# Fuzzing and Security Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci-fuzz.yml
- SECURITY.md
- tests/fuzz_main.c
- tests/ossfuzz.sh
- tests/pbm/basi0g16.pgm
- tests/pbm/basi2c16.ppm
- tests/pbm/cdfn2c08.ppm
- tests/pbm/cdun2c08.ppm
- tests/pbm/comment.pgm
- tests/pbm/ctfn0g04.pgm
- tests/pngsuite/iphone/iphone_basi0g01.png
- tests/pngsuite/iphone/iphone_basi0g02.png
- tests/pngsuite/iphone/iphone_basi3p02.png
- tests/pngsuite/iphone/iphone_bgyn6a16.png
- tests/pngsuite/iphone/iphone_tbyn3p08.png
- tests/pngsuite/iphone/iphone_z06n2c08.png
- tests/pngsuite/ref_results.csv
- tests/stb_c_lexer_fuzzer.cpp
- tests/stb_png.dict
- tests/stbi_read_fuzzer.c
- tests/test_png_paeth.c
- tests/test_png_regress.c

</details>



This page documents the security infrastructure and fuzzing methodologies employed by the STB libraries to ensure robustness against malformed input. Given that many STB libraries (particularly `stb_image.h`) are used to parse untrusted data from the internet, rigorous automated testing is a core part of the project's quality assurance.

## Security Policy

The STB project maintains a transparent but "as-is" security policy. Security-relevant bugs are discussed publicly in GitHub Issues and Pull Requests. Users are cautioned that implementation of fixes may take significant time; if this latency poses an unacceptable risk, the libraries may not be suitable for the project [SECURITY.md:1-2]().

Sources: [SECURITY.md:1-2]()

## Fuzzing Infrastructure

The primary fuzzing strategy for STB relies on **OSS-Fuzz**, a Google-led initiative for continuous fuzzing of open-source software.

### OSS-Fuzz Integration
The integration is defined via a build script (`tests/ossfuzz.sh`) that prepares fuzzing targets using `libFuzzer` [tests/ossfuzz.sh:1-3]().

*   **Targets**: Two main fuzzing binaries are produced:
    1.  `stb_png_read_fuzzer`: A specialized fuzzer restricted to PNG decoding via the `STBI_ONLY_PNG` macro [tests/ossfuzz.sh:5-7]().
    2.  `stbi_read_fuzzer`: A general fuzzer covering all supported image formats [tests/ossfuzz.sh:9-11]().
*   **Dictionaries**: The fuzzers use a dictionary (`tests/stb_png.dict`) containing critical PNG/ZLIB tokens like `IHDR`, `IDAT`, `IEND`, and `CgBI` to help the fuzzer navigate the format structure [tests/stb_png.dict:1-8]().
*   **Seed Corpus**: The infrastructure aggregates a wide variety of valid and invalid images (PNG, JPG, GIF, BMP, TGA, PPM, PGM) into a zip file to provide a starting point for the fuzzer [tests/ossfuzz.sh:13-26]().

### CI-Fuzz Workflow
STB utilizes a GitHub Actions workflow (`.github/workflows/ci-fuzz.yml`) that runs on every pull request. This provides early detection of regressions or new vulnerabilities introduced by proposed changes [.github/workflows/ci-fuzz.yml:1-3]().

| Step | Action | Purpose |
| :--- | :--- | :--- |
| **Build** | `google/oss-fuzz/infra/cifuzz/actions/build_fuzzers` | Compiles the fuzzing targets within the CI environment [.github/workflows/ci-fuzz.yml:7-11](). |
| **Run** | `google/oss-fuzz/infra/cifuzz/actions/run_fuzzers` | Executes fuzzing for 900 seconds (15 minutes) [.github/workflows/ci-fuzz.yml:12-17](). |
| **Upload** | `actions/upload-artifact` | Uploads crash reports and reproducing inputs if a failure occurs [.github/workflows/ci-fuzz.yml:18-23](). |

Sources: [.github/workflows/ci-fuzz.yml:1-23](), [tests/ossfuzz.sh:1-29](), [tests/stb_png.dict:1-8]()

## Fuzz Target Implementation

The core fuzzing logic resides in `tests/stbi_read_fuzzer.c`. It follows the standard `LLVMFuzzerTestOneInput` entry point required by `libFuzzer`. Additionally, specialized fuzzers like `tests/stb_c_lexer_fuzzer.cpp` test auxiliary components such as `stb_c_lexer.h` [tests/stb_c_lexer_fuzzer.cpp:48-74]().

### Data Flow in `stbi_read_fuzzer.c`

The fuzzer is designed to protect the test environment from resource exhaustion (OOM) while exercising the decoder.

1.  **Info Header Check**: Calls `stbi_info_from_memory` to retrieve dimensions without decoding the full pixel data [tests/stbi_read_fuzzer.c:14]().
2.  **Size Guard**: To prevent the fuzzer from timing out on massive (but technically valid) images, it exits if the estimated memory usage exceeds ~80MB. This is calculated as `x > (80000000 / 4) / y` [tests/stbi_read_fuzzer.c:17]().
3.  **Full Decode**: Calls `stbi_load_from_memory` to perform the actual decompression and parsing, forcing 4 channels for consistency [tests/stbi_read_fuzzer.c:19]().
4.  **Cleanup**: Frees the resulting pixel buffer using `free()` [tests/stbi_read_fuzzer.c:21]().

### System Architecture: Fuzzing Pipeline
The following diagram illustrates how the fuzzer interacts with the `stb_image` API.

```mermaid
graph TD
    subgraph "FuzzingEngine_libFuzzer"
        "Input_Byte_Stream" --> "LLVMFuzzerTestOneInput"
    end

    subgraph "stbi_read_fuzzer_c"
        "LLVMFuzzerTestOneInput" --> "stbi_info_from_memory"
        "stbi_info_from_memory" -- "ValidatesMetadata" --> "Size_Check"
        "Size_Check" -- "Passes_LT_80MB" --> "stbi_load_from_memory"
        "stbi_load_from_memory" -- "AllocatesPixels" --> "free_ptr[free]"
    end

    subgraph "stb_image_h"
        "stbi_info_from_memory"
        "stbi_load_from_memory"
    end
```
Sources: [tests/stbi_read_fuzzer.c:10-24](), [tests/ossfuzz.sh:5-11]()

## Regression Testing, Corpora, and Algorithm Validation

Beyond random fuzzing, the repository includes robust regression suites and mathematical validation programs to ensure decoding consistency and correctness.

### PNGSuite, PBM Corpora, and iPhone Variants
The test suites incorporate multiple standardized asset collections:
*   **Primary PNGSuite (`tests/pngsuite/`)**: Standard valid PNG files used to verify basic decoding accuracy [tests/pngsuite/ref_results.csv:46-122]().
*   **Corrupt PNGSuite**: Files with specific errors, such as `bad ctype`, `unknown image type`, or `no IDAT`, to test the robustness of error reporting [tests/pngsuite/ref_results.csv:25-38]().
*   **iPhone Variants**: Special Apple-modified PNGs that use the `CgBI` chunk and premultiplied alpha with BGR order (e.g., `iphone_basi0g01.png`, `iphone_z06n2c08.png`) [tests/pngsuite/ref_results.csv:39-45]().
*   **PBM Corpora (`tests/pbm/`)**: Additional portable bitmap/pixmap test cases like `basi2c16.ppm` and `basi0g16.pgm` to exercise auxiliary pixel formats [tests/pbm/basi2c16.ppm:1-5](), [tests/pbm/basi0g16.pgm:1-5]().

### PNG Regression Tooling (`tests/test_png_regress.c`)
This utility automates the validation of the PNG loader by comparing output against a known-good baseline [tests/test_png_regress.c:29-32]().

*   **Functionality**: It recursively reads the `pngsuite` directory using `stb_readdir_recursive`, loads every image via `stbi_load`, and calculates a **FNV-1a 32-bit hash** of the resulting pixel data [tests/test_png_regress.c:17-27, 39, 59, 66]().
*   **CSV Baseline**: Results are compared against `pngsuite/ref_results.csv`, which stores filenames, dimensions, component counts (`ncomp`), error strings, and pixel hashes [tests/pngsuite/ref_results.csv:1-24]().

### Paeth Filter Verification (`tests/test_png_paeth.c`)
To guarantee that optimized PNG filter decoding matches the formal specification, `tests/test_png_paeth.c` performs an exhaustive mathematical validation [tests/test_png_paeth.c:4-41](). It iterates through all possible byte inputs for `(a, b, c)` across `1 << 24` combinations, comparing the reference Paeth filter implementation (`ref_paeth`) against the branch-minimized optimized implementation (`opt_paeth`) [tests/test_png_paeth.c:5-25, 30-41]().

### Code Mapping: Regression Logic
This diagram maps the regression testing process and algorithm validation to the specific code entities involved.

```mermaid
graph LR
    subgraph "Execution_Space"
        "main_func[main]" --> "stb_readdir_recursive"
        "stb_readdir_recursive" --> "stbi_load"
        "stbi_load" --> "fnv1a_hash32"
        "test_png_paeth_main[main]" --> "ref_paeth"
        "test_png_paeth_main[main]" --> "opt_paeth"
    end

    subgraph "Data_Entities"
        "fnv1a_hash32" --> "ref_results_csv[pngsuite/ref_results.csv]"
        "stbi_load" -- "OnFailure" --> "stbi_failure_reason"
    end

    subgraph "Source_Files"
        "main_func" -- "Defined_In" --> "test_png_regress_c[test_png_regress.c]"
        "test_png_paeth_main" -- "Defined_In" --> "test_png_paeth_c[tests/test_png_paeth.c]"
        "ref_results_csv" -- "Contains" --> "Hash_Values"
    end
```
Sources: [tests/test_png_regress.c:1-75](), [tests/test_png_paeth.c:1-46](), [tests/pngsuite/ref_results.csv:1-141]()

## Manual Fuzzing Entry Point
For local debugging without a full `libFuzzer` environment, `tests/fuzz_main.c` provides a standard `main` function that reads a file from disk via `fopen` and `fread` and passes it to the fuzzer entry point `LLVMFuzzerTestOneInput` [tests/fuzz_main.c:9-48](). This allows developers to use standard debuggers (GDB/LLDB) or memory sanitizers (ASan/MSan) on specific crashing inputs discovered by the automated infrastructure [tests/fuzz_main.c:1-54]().

Sources: [tests/fuzz_main.c:1-54]()

---

# Page: Glossary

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