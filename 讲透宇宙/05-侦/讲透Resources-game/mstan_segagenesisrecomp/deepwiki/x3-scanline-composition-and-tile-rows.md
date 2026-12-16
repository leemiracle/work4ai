<!-- source: DeepWiki mcp.deepwiki.com · repo mstan/segagenesisrecomp · extra page Scanline Composition and Tile Rows · fetched 2026-11-16 -->

# Scanline Composition and Tile Rows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SHADOW_ENHANCEMENTS.md](docs/SHADOW_ENHANCEMENTS.md)
- [runner/audio/audio_shadow.c](runner/audio/audio_shadow.c)
- [runner/audio/audio_shadow.h](runner/audio/audio_shadow.h)
- [runner/audio/fm_shadow.cpp](runner/audio/fm_shadow.cpp)
- [runner/audio/fm_shadow.h](runner/audio/fm_shadow.h)
- [runner/video/color_lut.c](runner/video/color_lut.c)
- [runner/video/color_lut.h](runner/video/color_lut.h)
- [runner/video/genesis_dac.h](runner/video/genesis_dac.h)
- [runner/video/genesis_tile_row.h](runner/video/genesis_tile_row.h)
- [runner/video/genesis_vdp_compose.h](runner/video/genesis_vdp_compose.h)
- [tests/runtime/tile_row_test.c](tests/runtime/tile_row_test.c)
- [tests/runtime/vdp_compose_test.c](tests/runtime/vdp_compose_test.c)

</details>



This page details the implementation of scanline composition, pattern tile-row fetching, non-linear DAC color ladders, and present-time color lookup tables within the clean-room Sega Genesis/Mega Drive VDP runtime (`runner/video/`). These components handle the per-pixel rendering pipeline, translating VRAM tile patterns, plane attributes, and CRAM color data into final composited scanlines.

---

## 1. Tile-Row Fetch and Pattern Decoding

The VDP rasterizer renders background and window planes by fetching individual tile rows from VRAM. The `GenesisTileRow` structure and associated inline helpers in `runner/video/genesis_tile_row.h` manage immutable eight-pixel VRAM pattern rows, supporting horizontal and vertical flipping, palette selection, and sub-tile coordinate alignments [runner/video/genesis_tile_row.h:32-61]().

### Data Structures and Functions
- `GenesisTileRow`: Holds packed 32-bit pattern bits, attribute metadata, coordinate shift state, stepping directions, and active palette indices [runner/video/genesis_tile_row.h:32-37]().
- `gtile_row_begin()`: Initializes a row from VRAM given a tile attribute word, coordinate `x`, and scanline `y`, accounting for vertical and horizontal flip flags (`0x1000` and `0x0800`) [runner/video/genesis_tile_row.h:39-53]().
- `gtile_row_pixel()`: Extracts and advances the next pixel nibble from the active pattern row [runner/video/genesis_tile_row.h:55-61]().
- `gtile_packed_row()`: Expands a complete 4-byte pattern row into 8 native packed pixels using portable unsigned arithmetic without imposing ISA or alignment constraints [runner/video/genesis_tile_row.h:10-28]().

```mermaid
graph TD
    A["gtile_row_begin"] --> B["VRAM Pattern Address Lookup"]
    B --> C["GenesisTileRow State Initialization"]
    C --> D["gtile_row_pixel / gtile_packed_row"]
    D --> E["Palette and Priority Insertion"]
    
    subgraph "Code Entities"
    A
    B
    C
    D
    E
    end
```
*Sources: `runner/video/genesis_tile_row.h` [runner/video/genesis_tile_row.h:1-62](), `tests/runtime/tile_row_test.c` [tests/runtime/tile_row_test.c:1-53]()*

---

## 2. Scalar vs Batched Plane Composition

The VDP composition engine merges Plane A, Plane B, backdrop colors, and sprite layers into a unified scanline buffer. The header `runner/video/genesis_vdp_compose.h` provides both scalar fallback loops and optimized batched 8-pixel lane composition routines via `gvdp_compose_span()` [runner/video/genesis_vdp_compose.h:16-61]().

### Composition Mechanics
- `gvdp_compose_load()`: Loads 8 independent byte lanes using `memcpy` to preserve lane ordering across host architectures [runner/video/genesis_vdp_compose.h:10-11]().
- `gvdp_compose_select()`: Performs portable bitwise multiplexing between background planes and foreground sprite pixels based on opacity and priority flags [runner/video/genesis_vdp_compose.h:13-14]().
- **Shadow/Highlight Mode**: When enabled (`shadow_mode`), the compositor evaluates high-priority flags, shadow operators, and highlight operators to modify pixel indices (adding `+64` for shadow or `+128` for highlight) [runner/video/genesis_vdp_compose.h:36-42]().

```mermaid
graph TD
    PA["plane_a Stream"] --> CS["gvdp_compose_span"]
    PB["plane_b Stream"] --> CS
    SP["sprite Stream"] --> CS
    OP["opaque / high Stream"] --> CS
    CS --> BLK["Backdrop Selection"]
    BLK --> SEL["gvdp_compose_select Multiplexing"]
    SEL --> SHD["Shadow / Highlight Adjustment"]
    SHD --> OUT["Composited Scanline Span Out"]

    subgraph "Code Entities"
    CS["gvdp_compose_span"]
    SEL["gvdp_compose_select"]
    end
```
*Sources: `runner/video/genesis_vdp_compose.h` [runner/video/genesis_vdp_compose.h:1-62](), `tests/runtime/vdp_compose_test.c` [tests/runtime/vdp_compose_test.c:1-50]()*

---

## 3. Color DAC Ladder and Present-Time LUT

The Genesis VDP outputs 3-bit-per-channel color through a non-linear DAC ladder rather than a linear approximation, matching real hardware and oracle emulators [runner/video/genesis_dac.h:1-15]().

### DAC Levels and CRAM Mapping
The ladder defines distinct output levels for normal, shadow, and highlight states:
- **Normal**: `{0, 49, 87, 119, 146, 174, 206, 255}` [runner/video/genesis_dac.h:27]()
- **Shadow**: `{0, 27, 49, 71, 87, 103, 119, 130}` [runner/video/genesis_dac.h:28]()
- **Highlight**: `{130, 146, 157, 174, 190, 206, 228, 255}` [runner/video/genesis_dac.h:29]()

The `genesis_dac_cram_to_argb()` function converts 9-bit CRAM words (`0x0EEE` format) into `0xFFRRGGBB` ARGB8888 values [runner/video/genesis_dac.h:36-41]().

### Present-Time Color Lookup Tables (`ColorLut`)
Present-time screen color simulation is handled by `runner/video/color_lut.h` and `runner/video/color_lut.c`. This layer maps 9-bit Genesis colors to simulated CRT, Trinitron, composite, or linear display models using CIE colorimetry and Bradford adaptation [runner/video/color_lut.h:1-63](), [runner/video/color_lut.c:1-187]():
- `SCREEN_RAW`: Preserves the exact `×36` expansion bit-identically (default passthrough) [runner/video/color_lut.h:47]()
- `SCREEN_CRT`, `SCREEN_TRINITRON`, `SCREEN_COMPOSITE`: Apply console-appropriate phosphors, gamma curves, and black floors without synthesizing spatial composite artifacts (such as dot-crawl or NTSC blur) [runner/video/color_lut.h:48-52](), [docs/SHADOW_ENHANCEMENTS.md:45-66]()

*Sources: `runner/video/genesis_dac.h` [runner/video/genesis_dac.h:1-56](), `runner/video/color_lut.h` [runner/video/color_lut.h:1-104](), `runner/video/color_lut.c` [runner/video/color_lut.c:1-187](), `docs/SHADOW_ENHANCEMENTS.md` [docs/SHADOW_ENHANCESSIONS.md:1-105]() (or `docs/SHADOW_ENHANCEMENTS.md:1-105`)*

---

## 4. Sprite Limits and Evaluation Flow

The VDP sprite evaluator processes attribute tables per scanline, enforcing hardware limitations:
- **Sprite Limits per Scanline**: Restricts total visible sprites and tile-pixel widths per scanline depending on display mode (H32/H40). Exceeding limits triggers internal VDP overflow flags.
- **Priority Sorting**: Sprites are rendered according to their link indices and priority bit (`attr & 0x8000`), intersecting with Plane A and Plane B priority bits to determine final pixel visibility in `gvdp_compose_span()` [runner/video/genesis_vdp_compose.h:16-61]().

*Sources: `runner/video/genesis_vdp_compose.h` [runner/video/genesis_vdp_compose.h:1-62](), `runner/video/genesis_tile_row.h` [runner/video/genesis_tile_row.h:1-62]() *

---

