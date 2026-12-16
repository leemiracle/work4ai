<!-- source: DeepWiki mcp.deepwiki.com · repo mattcurrie/mgbdis · extra page Graphics Extraction (.image blocks) · fetched 2026-11-16 -->

# Graphics Extraction (.image blocks)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mgbdis.py](mgbdis.py)
- [png.py](png.py)
- [test/expected/gfx/OldSkoolOutlineThick.png](test/expected/gfx/OldSkoolOutlineThick.png)

</details>



This page details how `mgbdis` extracts raw Game Boy tile data from ROM binaries and converts them into PNG images using `png.py`, as well as how it emits `INCBIN` directives and `rgbgfx` rules for reassembly.

Sources: `mgbdis.py:248()`, `png.py:1-40()`

---

## 1. Overview of Graphics Blocks

In `mgbdis`, graphics blocks (`.image`) specify regions of the ROM that contain tile data (1bpp or 2bpp). During disassembly, the tool decodes these binary tiles into viewable PNG files and emits assembly directives to include the original binary data via `INCBIN`.

When `Bank.resolve_blocks()` [mgbdis.py:257()] or block processors run, `.image` ranges trigger `process_image_in_range` [mgbdis.py:248()].

Sources: `mgbdis.py:213-250()`

---

## 2. Data Decoding Flow and `png.py` Integration

The graphics extraction pipeline reads raw byte streams from the ROM buffer, maps pixel bit-planes to palette indices, and writes out a PNG file using the bundled `png.py` library.

```mermaid
title "Graphics Extraction Data Flow"
graph TD
    A["ROM Binary Data"] -->| "process_image_in_range" | B["Tile Bit-Plane Parsing"]
    B -->| "1bpp / 2bpp Decoding" | C["Pixel Index Matrix"]
    C -->| "Palette Mapping" | D["RGB / Indexed Color Array"]
    D -->| "png.Writer" | E["Output PNG File"]
    F[".image Block Args"] -->| "Width, Palette, etc." | B
    
    subgraph "Code Entities"
        B -.->|Calls| G["Bank.process_image_in_range"]
        D -.->|Uses| H["png.Writer"]
    end
```

Sources: `mgbdis.py:15-16()`, `png.py:50-65()`

---

## 3. Configuration Arguments: Width and Palettes

`.image` blocks accept several optional arguments in the symbol configuration file to control how the tile data is interpreted and rendered:

* **Width (`width=` or `w=`)**: Specifies the width of the image in tiles (or pixels, depending on configuration).
* **Palette (`palette=` or `pal=`)**: Defines the color mapping for the decoded pixel indices.
* **BPP (`1bpp` / `2bpp`)**: Determines whether the graphics data uses 1 bit per pixel or 2 bits per pixel (standard Game Boy tiles use 2bpp, occupying 16 bytes per 8x8 tile).

Sources: `mgbdis.py:213-250()`

---

## 4. INCBIN Emission and `rgbgfx` Rebuild Rules

For reassembly with `rgbgfx` and `rgbasm`, `mgbdis` outputs assembly source code that references the extracted binary files or uses `INCBIN` directives. 

```mermaid
title "Rebuild Rule Pipeline"
graph LR
    A["Original ROM"] -->|Disassembly| B["Generated .asm Files"]
    A -->|Extract Graphics| C["PNG Assets"]
    C -->|rgbgfx compiler| D["Binary Tile Data .bin"]
    D -->|INCBIN directive| E["rgbasm Reassembly"]
    E -->|Output ROM| F["Byte-Parity Match"]
```

Sources: `mgbdis.py:213-250()`

---

