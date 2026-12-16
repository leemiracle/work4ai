<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCity2k/OpenCity2k · page 3 Graphics and Asset Pipeline · fetched 2026-11-16 -->

# Graphics and Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image_parse.py](image_parse.py)
- [tileset_parse.py](tileset_parse.py)

</details>



## Purpose and Scope

The Graphics and Asset Pipeline subsystem handles the decoding, color-mapping, serialization, and extraction of graphical assets from original SimCity 2k game files (`LARGE.DAT`, `SMALLMED.DAT`, `SPECIAL.DAT`, `PAL_MSTR.BMP`, and `.mif` tileset files). This pipeline bridges raw binary asset blobs and structured Pillow image arrays used by the city preview renderer and utilities.

This is a parent page providing a high-level architectural overview. For deep technical specifications, see the child pages:
- [Image Parsing and Palettes](#3.1)
- [Image Serialization and Colour Remapping](#3.2)
- [Tileset and Sprite Extraction Scripts](#3.3)

```mermaid
graph TD
    A["RawGameAssets"] --> B["image_parse.py"]
    A --> C["tileset_parse.py"]
    B --> D["ParsedPalette"]
    B --> E["PixelArrays"]
    C --> F["ShapeObjects"]
    E --> G["Image_Serialization"]
    
    sub:CodeEntities["Code Entities"]
    style CodeEntities fill:none,stroke:none
```
*Sources: [image_parse.py:1-176](), [tileset_parse.py:1-115]()*

---

## 3.1 Image Parsing and Palettes

The image parsing layer decodes proprietary bitmap formats and color palettes from the Windows 95 version of SimCity 2k. Raw `.DAT` files contain entry headers followed by pixel blocks that use custom row modes (such as skip, repeat, and pixel-run lengths). The master palette is extracted directly from `PAL_MSTR.BMP` in `BGRX` format and converted into an RGB palette lookup structure.

For details on sprite row modes, color-cycling animations, PICT-to-RGB conversions, and palette array structures, see [Image Parsing and Palettes](#3.1).

Sources: [image_parse.py:12-149]()

---

## 3.2 Image Serialization and Colour Remapping

Conversely, the image serialization module converts Pillow image arrays back into raw serialized formats (such as Macintosh `PICT` structures or custom packed byte runs). It handles row-padding constraints, byte alignments, and executes nearest-color remapping within allowed palette ranges to maintain compatibility with original game data structures.

For details on serialization rules, padding, `img_to_pict`, and palette-constrained color remapping, see [Image Serialization and Colour Remapping](#3.2).

Sources: [image_parse.py:152-176]()

---

## 3.3 Tileset and Sprite Extraction Scripts

Tileset and sprite extraction utilities coordinate between container parsers and image decoders to slice monolithic data files into individual tile graphics. The module `tileset_parse.py` interacts with `sc2_iff_parse.py` to uncompress and parse `.mif` tilesets, instantiating `Shape` objects for each tile entry. Similarly, companion scripts parse `LARGE.DAT`, `SMALLMED.DAT`, and `SPECIAL.DAT` bitmaps.

```mermaid
graph TD
    MIFF["RawMIFFFile"] -->|open_and_uncompress_mif_file| Uncomp["UncompressedData"]
    Uncomp -->|parse_miff| SArray["ShapeArray"]
    SArray -->|Shape.__init__| ShapeObj["Shape_Class"]
    ShapeObj -->|rows_to_array| ImgArr["PillowImageArray"]
    ImgArr -->|create_sprite| SpriteFile["OutputSprite"]
    
    sub:ExtractionPipeline["Extraction Pipeline Entities"]
    style ExtractionPipeline fill:none,stroke:none
```
*Sources: [tileset_parse.py:11-115]()*, [image_parse.py:86-125]()*

For details on parsing `.mif` containers, handling `Shape` metadata, and extracting individual building and terrain tiles, see [Tileset and Sprite Extraction Scripts](#3.3).

Sources: [tileset_parse.py:11-115](), [image_parse.py:12-60]()

---

