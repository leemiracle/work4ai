<!-- source: DeepWiki mcp.deepwiki.com · repo hansbonini/sega2asm · page 6 Graphics Conversion · fetched 2026-11-16 -->

# Graphics Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfx/bpp4.go](gfx/bpp4.go)
- [types/gfx.go](types/gfx.go)

</details>



The `gfx/` package and `types.DumpTiles` provide support for converting planar tile data into PNG images and back. The Sega Mega Drive VDP native tile format stores pixels as 4-bit, 2-bit, or 1-bit planar data packed into 32-byte (for 4bpp) chunks per 8x8 pixel tile.

For details, see [Bit-Depth Codecs (1/2/4/8 bpp)](#[6.1]()) and [Tile/PNG Output Pipeline](#[6.2]()).

## Overview of Graphics Subsystem

The graphics subsystem bridges raw binary data extracted from ROM segments with standard image formats. It relies on the `TileDecoder` interface defined in `types/gfx.go`, which handles different bit depths (`1`, `2`, `4`, and `8` bpp).

```mermaid
graph TD
    A["ROM Data / Decompressed Asset"] -->|types.DumpTiles| B[types.GfxOptions]
    B -->|gfxDecoder| C[gfx.bpp4 / bpp1 / bpp2 / bpp8]
    C -->|Decode Tile| D[image.NewRGBA]
    D -->|png.Encode| E[PNG File Output]

    sub:CodeEntities["Code Entity Space"]
        C -->|"gfx/bpp4.go:11"| F["bpp4 struct"]
        A -->|"types/gfx.go:46"| G["DumpTiles()"]
    end
```
*Diagram 1: High-level flow from raw tile data to PNG output via `types.DumpTiles` and `gfx` decoders.*

Sources: `types/gfx.go:33-94`, `gfx/bpp4.go:1-47`

## Code Structure and Interfaces

The core interface and orchestration functions are part of the `types` package, while individual bit-depth codecs reside in the `gfx` package and register themselves via `init()` functions.

```mermaid
classDiagram
    class TileDecoder {
        <<interface>>
        +BPP() int
        +BytesPerTile() int
        +DefaultPalette() []color.RGBA
        +Decode(tile []byte, setPixel func(col, row, colorIdx int))
    }
    class bpp4 {
        +BPP() int
        +BytesPerTile() int
        +DefaultPalette() []color.RGBA
        +Decode(tile []byte, set func(col, row, idx int))
    }
    class GfxOptions {
        +TilesPerRow int
        +BPP int
        +Palette []color.RGBA
        +Scale int
    }
    TileDecoder <|.. bpp4 : implements
    GfxOptions --> TileDecoder : uses
```
*Diagram 2: Relationship between `TileDecoder`, `bpp4`, and `GfxOptions`.*

Sources: `types/gfx.go:11-38`, `gfx/bpp4.go:9-47`

## Sub-Topics and Child Pages

- **Bit-Depth Codecs (1/2/4/8 bpp)**: Per-bit-depth tile encoders and decoders located in `gfx/bpp1.go`, `gfx/bpp2.go`, `gfx/bpp4.go`, and `gfx/bpp8.go`, detailing the Genesis 4bpp tile format layout. See [Bit-Depth Codecs (1/2/4/8 bpp)](#[6.1]()).
- **Tile/PNG Output Pipeline**: How graphics segments combine decompression routines, bit-depth converters, and palettes to generate PNG sprite sheets or raw binary assets. See [Tile/PNG Output Pipeline](#[6.2]()).

Sources: `types/gfx.go:1-94`, `gfx/bpp4.go:1-47`

---

