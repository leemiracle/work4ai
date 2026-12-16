<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 14 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- 3rdparty_vendor/raqm/src/raqm-0.10.1/src/raqm.h
- CMakeLists.txt
- HACKING
- KoConfig.h.cmake
- README.md

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Krita project. It is intended to help onboarding engineers navigate the architectural abstractions and domain-specific terminology.

## Core Architectural Terms

### Kis (Prefix)
Standard prefix for Krita-specific classes and files. To maintain consistency, all files in libraries must start with `Kis` and follow the `KisClassName.h` naming convention [HACKING:133-138](). Plugins, however, do not use the `Kis` prefix for filenames [HACKING:139-140]().

### Ko (Prefix)
A legacy prefix referring to "KOffice" (the suite Krita originated from). While many fundamental classes like `KoColorSpace` or `KoShape` still use this prefix, developers are instructed not to create new classes starting with `Ko` [HACKING:140-141]().

### D-Pointer (d-ptr)
A design pattern used for binary compatibility and encapsulation, where private data is moved into a separate `Private` class. In Krita, `QScopedPointer` is used specifically for this pattern in simple classes that do not support move-semantics [HACKING:122-124]().

### Resource Locator
The central management system for Krita resources (brushes, gradients, etc.). It handles the synchronization between the filesystem and the SQLite database cache.
*   **See also:** `KisResourceLocator`.

### Stroke
An atomic unit of work in Krita's undo system. It represents a sequence of operations (like a brush stroke or a filter application) that can be cancelled or finished.
*   **See also:** `KisStrokeStrategy`, `KisStrokesQueue`.

---

## Domain Concepts

### Color Space (CS)
Abbreviated as `cs` in variable names [HACKING:155-156](). It defines how color data is represented (e.g., RGBA, CMYK) and its bit depth.
*   **Relevant Class:** `KoColorSpace`.

### Dab
A single mark made by a brush engine. A "brush stroke" is composed of many dabs spaced apart.
*   **Relevant Class:** `KisDabCache`.

### Node
The base entity in Krita's layer stack. Both layers and masks are types of nodes.
*   **Relevant Class:** `KisNode`.

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **KRA** | Krita's native file format (a ZIP container of XML and tile data). | `KisKraLoader`, `KisKraSaver` |
| **LOD** | Level of Detail. A system for rendering a lower-resolution version of the image for performance during fast brush strokes. | `KisPaintOpPreset` |
| **PBO** | Pixel Buffer Object. Used in the OpenGL pipeline for asynchronous texture uploads. | `KisOpenGLImageTextures` |
| **SIMD** | Single Instruction, Multiple Data. Used for optimized brush mask application. | `KisBrushMaskApplicator` |
| **SOVERSION** | Shared Object versioning. Krita 6 uses `21` and only increments on major releases. | [CMakeLists.txt:195-214]() |

---

## Coding Standards Mapping

Krita follows specific naming conventions to ensure the codebase remains "airy and open" [HACKING:180-182]().

### Visual Mapping: Natural Language to Code Entity

The following diagram bridges conceptual requirements to their specific implementation patterns in the Krita source.

**Code Entity Association Map**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Undoable Action"]
        B["Layer/Mask"]
        C["Brush Preset"]
        D["Private Data"]
    end

    subgraph "Code Entity Space"
        A1["KisStrokeStrategy"]
        A2["KUndo2Command"]
        B1["KisNode"]
        B2["KisLayer"]
        C1["KisPaintOpPreset"]
        D1["QScopedPointer d_ptr"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    D --> D1
```
Sources: [HACKING:122-124](), [HACKING:133-138]()

---

## Build and Environment Terms

### ENV64BIT / ENV32BIT
Macros defined at configuration time to distinguish between 64-bit and 32-bit architectures across Windows, Linux, and macOS [KoConfig.h.cmake:2-17]().

### RAQM
A library used for complex text layout (Arabic, Indic, etc.), wrapping FriBidi and HarfBuzz. Krita vendors this in `3rdparty_vendor/raqm/`.
*   **Key Type:** `raqm_t` [3rdparty_vendor/raqm/src/raqm-0.10.1/src/raqm.h:56]().

### Logic Flow: Startup Configuration
The build system determines platform capabilities and versioning before compilation.

**Build Configuration Logic**
```mermaid
graph TD
    node_start["CMake Start"] --> node_qt_sel["Select Qt Version"]
    node_qt_sel --> node_qt5["Qt 5.15.0"]
    node_qt_sel --> node_qt6["Qt 6.0.0"]
    
    node_qt5 --> node_ver["Set KRITA_VERSION_STRING"]
    node_qt6 --> node_ver
    
    node_ver --> node_so["Calculate SOVERSION"]
    node_so --> node_config["Generate KoConfig.h"]
    
    subgraph "KoConfig.h Logic"
        direction LR
        L1["Q_OS_WIN"] --> L2["ENV64BIT"]
        L3["__GNUC__"] --> L4["__x86_64__"]
    end
```
Sources: [CMakeLists.txt:12-22](), [CMakeLists.txt:133-145](), [KoConfig.h.cmake:1-17]()

---

## Development Tooling Glossary

*   **ASAN:** AddressSanitizer. Used in CI for detecting memory leaks and buffer overflows. Requires `ASAN_OPTIONS` environment variables to suppress specific mismatches [README.md:85-98]().
*   **Clang-Format:** Krita uses a customized WebKit style with 4-space indents and 120-character column limits [.clang-format:22-33]().
*   **libkis:** The internal library that exposes Krita's C++ functionality to the Python scripting engine.
*   **Pigment:** The color management library within Krita (located in `libs/pigment`).

Sources: [HACKING:1-194](), [README.md:1-126](), [.clang-format:1-104](), [CMakeLists.txt:1-224](), [KoConfig.h.cmake:1-63](), [3rdparty_vendor/raqm/src/raqm-0.10.1/src/raqm.h:1-223]()