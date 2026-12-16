<!-- source: DeepWiki mcp.deepwiki.com · repo pmandin/reevengi · extra page Per-Depth Span Routines and m68k Assembly · fetched 2026-11-16 -->

# Per-Depth Span Routines and m68k Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/r_soft/draw_sbuffer16.c](src/r_soft/draw_sbuffer16.c)
- [src/r_soft/draw_sbuffer24.c](src/r_soft/draw_sbuffer24.c)
- [src/r_soft/draw_sbuffer32.c](src/r_soft/draw_sbuffer32.c)
- [src/r_soft/draw_sbuffer8.c](src/r_soft/draw_sbuffer8.c)
- [src/r_soft/span_fill.inc.c](src/r_soft/span_fill.inc.c)
- [src/r_soft/span_gouraud.inc.c](src/r_soft/span_gouraud.inc.c)
- [src/r_soft/span_textured.inc.c](src/r_soft/span_textured.inc.c)
- [src/r_soft/span_textured16.m68k.inc.c](src/r_soft/span_textured16.m68k.inc.c)
- [src/r_soft/span_textured8.m68k.inc.c](src/r_soft/span_textured8.m68k.inc.c)
- [src/r_soft/span_textured8nopal.m68k.inc.c](src/r_soft/span_textured8nopal.m68k.inc.c)

</details>



## Purpose and Scope
This page details the implementation of the per-depth drawing variants (`draw_sbuffer8.c`, `draw_sbuffer16.c`, `draw_sbuffer24.c`, and `draw_sbuffer32.c`), the template-like include files (`span_fill.inc.c`, `span_gouraud.inc.c`, and `span_textured.inc.c`), and the Motorola 68k (`m68k`) assembly-optimized rendering routines used by the software renderer (`r_soft`) in `reevengi`.

---

## 1. Color Depth (BPP) Variant Architecture

The SBuffer software renderer generates spans and dispatches them to color depth-specific routines. Rather than duplicating span rasterization logic across 8-bit, 16-bit, 24-bit, and 32-bit targets, `reevengi` uses a macro-based inclusion pattern. Each depth-specific C file defines canvas-dependent macros (`BPP`, `PIXEL_TYPE`, `TEXTURE_PIXEL_TYPE`, `WRITE_PIXEL`, `WRITE_PIXEL_GONEXT`, `PIXEL_GONEXT`, and `PIXEL_FROM_RGB`) and then includes shared implementation files.

- `src/r_soft/draw_sbuffer8.c`: Configures 8-bit indexed color drawing using nearest-index dithering [src/r_soft/draw_sbuffer8.c:1-104]().
- `src/r_soft/draw_sbuffer16.c`: Configures 16-bit high-color drawing [src/r_soft/draw_sbuffer16.c:1-104]().
- `src/r_soft/draw_sbuffer24.c`: Configures 24-bit true-color drawing with endian-aware RGB byte swapping macros [src/r_soft/draw_sbuffer24.c:1-115]().
- `src/r_soft/draw_sbuffer32.c`: Configures 32-bit direct-color drawing [src/r_soft/draw_sbuffer32.c:1-100]().

```mermaid
graph TD
    subgraph "Color Depth Files"
        B8["draw_sbuffer8.c"]
        B16["draw_sbuffer16.c"]
        B24["draw_sbuffer24.c"]
        B32["draw_sbuffer32.c"]
    end

    subgraph "Shared Include Templates"
        SF["span_fill.inc.c"]
        SG["span_gouraud.inc.c"]
        ST["span_textured.inc.c"]
    end

    subgraph "Hardware Assembly Units"
        M8["span_textured8.m68k.inc.c"]
        M16["span_textured16.m68k.inc.c"]
    end

    B8 --> SF
    B8 --> SG
    B8 --> ST
    B8 --> M8

    B16 --> SF
    B16 --> SG
    B16 --> ST
    B16 --> M16

    B24 --> SF
    B24 --> SG
    B24 --> ST

    B32 --> SF
    B32 --> SG
    B32 --> ST

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: SBuffer BPP macro injection and include architecture linking depth files to shared span algorithms.*

Sources: `[src/r_soft/draw_sbuffer8.c:1-104](), [src/r_soft/draw_sbuffer16.c:1-104](), [src/r_soft/draw_sbuffer24.c:1-115](), [src/r_soft/draw_sbuffer32.c:1-100]()`

---

## 2. Core Span Rendering Include Files

The shared include files implement specific rasterization operations: flat filling, Gouraud shading, and texture mapping. Function names are dynamically generated using preprocessor concatenation macros (`FNDEF2`, `FNDEF3`, `FNDEF4`).

### 2.1 Span Fill (`span_fill.inc.c`)
Implements `draw_render_fill` [src/r_soft/span_fill.inc.c:16-37](). It takes segment start parameters, evaluates optional perspective correction on the base color components (`r`, `g`, `b`), maps them to surface pixel format using `PIXEL_FROM_RGB`, and rapidly loops across the span width writing pixels via `WRITE_PIXEL_GONEXT`.

### 2.2 Gouraud Shading (`span_gouraud.inc.c`)
Implements color-interpolated shading variants (`draw_render_gouraud_pc0`, `_pc1`, and `_pc3`) [src/r_soft/span_gouraud.inc.c:1-131](). 
- `_pc0`: Linear RGB interpolation across the span.
- `_pc1` / `_pc3`: Perspective-correct interpolation dividing by depth value `w` during step evaluation.

### 2.3 Texture Mapping (`span_textured.inc.c`)
Implements texture-mapped span variants (`draw_render_textured_BPP_pcX_SUFFIX`) [src/r_soft/span_textured.inc.c:1-272](). 
- Supports `opaque` and `trans` (alpha testing/transparency) pixel writing macros.
- Handles paletted textures (looking up indices through `tex->palettes` and `tex->alpha_palettes`) as well as direct-color textures [src/r_soft/span_textured.inc.c:67-102]().
- Implements perspective correction modes (`_pc0` for affine, `_pc1` for 1/w division at endpoints, and `_pc2` for 16-pixel block subdivision).

```mermaid
graph TD
    subgraph "Span Include Implementation Code Entities"
        SF_INC["span_fill.inc.c\ndraw_render_fill"]
        SG_INC["span_gouraud.inc.c\ndraw_render_gouraud_pc0/pc1/pc3"]
        ST_INC["span_textured.inc.c\ndraw_render_textured_BPP_pc0/pc1/pc2"]
    end

    subgraph "Execution Flow"
        SBUF["sbuffer_segment_t"] --> SF_INC
        SBUF --> SG_INC
        SBUF --> ST_INC
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Code Entity Space mapping for span rasterization include routines.*

Sources: `[src/r_soft/span_fill.inc.c:1-37](), [src/r_soft/span_gouraud.inc.c:1-131](), [src/r_soft/span_textured.inc.c:1-272]()`

---

## 3. Motorola 68k (`m68k`) Assembly Optimizations

When compiled for `__GNUC__` and `__m68k__`, specialized assembly routines are included to accelerate textured span rendering on Motorola 680x0 systems equipped with a Floating Point Unit (FPU).

### 3.1 8-bit Assembly Routines (`span_textured8.m68k.inc.c`)
- Defines `draw_render_textured8_pc0opaquem68k` and `draw_render_textured8_pc1opaquem68k` [src/r_soft/span_textured8.m68k.inc.c:5-193]().
- Uses inline FPU instructions (`fmove`, `fsglmul`, `fsgldiv`) to compute fixed-point initial values (`ui`, `vi`, `dui`, `dvi`) and subpixel offsets.
- Unrolls inner loops in assembly, utilizing dual-pixel writes, bit manipulation (`roll`, `lsrw`), and address register indirect with displacement.

### 3.2 16-bit Assembly Routines (`span_textured16.m68k.inc.c`)
- Defines `draw_render_textured16_pc0opaquem68k`, `draw_render_textured16_pc1opaquem68k`, and `draw_render_textured16_pc2opaquem68k` [src/r_soft/span_textured16.m68k.inc.c:3-293]().
- Manages 16-bit destination surface writes with loop decrementing via `dbra` (`bpls 0b`) instructions for maximum retro-hardware throughput.

Sources: `[src/r_soft/span_textured8.m68k.inc.c:1-191](), [src/r_soft/span_textured16.m68k.inc.c:1-293]()`

---

