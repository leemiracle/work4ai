<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCity2k/OpenCity2k · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [image_parse.py](image_parse.py)
- [sc2_iff_parse.py](sc2_iff_parse.py)
- [sc2_parse.py](sc2_parse.py)

</details>



## Purpose and Scope
This page defines core codebase and domain-specific terms used throughout OpenCity2k. It covers low-level IFF container headers, file identification tags, game data chunks, sprite compression formats, image rendering modes, data structures, and spatial heuristics. Each term includes code pointers to relevant implementation files to bridge natural language concepts with concrete Python entities.

---

## 1. File Containers and IFF Headers

### IFF
**Interchange File Format**: A generic container standard used by SimCity 2000 for `.sc2` city files, `.scn` scenarios, and `.mif` tilesets. Files consist of a sequence of chunks preceded by an 8-byte header specifying a 4-character ID and a 32-bit big-endian length.
- **Sources:** `sc2_iff_parse.py:41-93` []()

### FORM
The standard IFF container magic bytes (`b"FORM"`) found at the beginning of uncompressed SimCity 2000 city (`.sc2`) files.
- **Sources:** `sc2_iff_parse.py:61-75` []()

### SCDH
The 4-byte sub-header identifier (`b"SCDH"`) located immediately after the initial FORM size field in valid `.sc2` city files.
- **Sources:** `sc2_iff_parse.py:64-82` []()

### SC2K
The file type identifier (`b"SC2K"`) found inside `.mif` tileset files, confirming the resource matches SimCity 2000 specs.
- **Sources:** `sc2_iff_parse.py:90-92` []()

---

## 2. Compression and Utilities

### RLE
**Run-Length Encoding**: A lossless compression scheme used to compress city data chunks within `.sc2` files. 
- **Sources:** `README.md:21-22` [], `sc2_iff_parse.py:1-363` []()

---

## 3. City Data Chunks

### CNAM
**City Name**: A 32-byte chunk storing the name of the city in plaintext.
- **Sources:** `sc2_iff_parse.py:7` []()

### MISC
**Miscellaneous City Data**: A massive 4,800-byte chunk containing global city attributes, financial structures, simulation settings, neighbor connections, and building counts.
- **Sources:** `sc2_iff_parse.py:7` []()

### ALTM
**Altitude**: A 32,768-byte chunk (128x128 tiles × 2 bytes per tile) storing water depth and terrain elevation bits.
- **Sources:** `sc2_iff_parse.py:7` [], `sc2_parse.py:130-134` []()

### XTER
**Terrain**: A 16,384-byte chunk (128x128 tiles × 1 byte) storing base terrain types (e.g., grass, water, trees, dirt).
- **Sources:** `sc2_iff_parse.py:7` [], `sc2_parse.py:131-135` []()

### XZON
**Zones**: A 16,384-byte chunk defining zoning types (residential, commercial, industrial) and zone corner flags.
- **Sources:** `sc2_iff_parse.py:8` [], `sc2_parse.py:141-143` []()

### XUND
**Underground**: A 16,384-byte chunk tracking underground networks like subways, pipes, and subterranean tunnels.
- **Sources:** `sc2_iff_parse.py:8` []()

### XBLD
**Buildings**: A 16,384-byte chunk containing building references and structural placement metadata across the grid.
- **Sources:** `sc2_iff_parse.py:7` []()

### XTXT
**Text**: A 16,384-byte chunk storing custom user-placed text or sign labels.
- **Sources:** `sc2_iff_parse.py:8` []()

### XBIT
**Bit Flags**: A 16,384-byte chunk storing tile-level boolean flags such as powered, watered, on-fire, or polluted states.
- **Sources:** `sc2_iff_parse.py:8` []()

### XLAB
**Labels**: A 6,400-byte chunk holding map label strings and coordinate anchors.
- **Sources:** `sc2_iff_parse.py:8` []()

### XMIC
**Microsim**: A 1,200-byte chunk storing internal micro-simulation state parameters.
- **Sources:** `sc2_iff_parse.py:8` []()

### XTHG
**Things**: A 480-byte chunk containing dynamic map entities (disasters, monsters, vehicles, and floating animations).
- **Sources:** `sc2_iff_parse.py:9` []()

### XGRP
**Group**: A 3,328-byte chunk storing grouping information for multi-tile structures or transit networks.
- **Sources:** `sc2_iff_parse.py:10` []()

### PICT
**Picture**: An optional scenario chunk storing embedded PICT graphics used in newspaper articles, briefing windows, or scenario screens.
- **Sources:** `sc2_iff_parse.py:10` []()

### SCEN
**Scenario**: An optional scenario chunk containing win/loss conditions, parameters, and scenario metadata.
- **Sources:** `sc2_iff_parse.py:10` []()

### MIFF
**Map Image File Format**: The custom IFF-based container format used by SimCity 2000 tilesets (`.mif`).
- **Sources:** `sc2_iff_parse.py:32-37` [], `tileset_parse.py:43-46` []()

---

## 4. Simulation and Domain Concepts

### microsim
**Micro-simulation**: Detailed subsystem calculations running for specific simulated entities (such as individual buildings, traffic agents, or power grids) managed via `microsim_state`.
- **Sources:** `sc2_parse.py:36` []()

### minimap
**Minimap**: A reduced-resolution grid representation tracking macro-level city metrics (such as traffic, pollution, land value, crime, police coverage, and fire safety). Stored as `Minimap` instances within `City`.
- **Sources:** `sc2_parse.py:59-67` []()

### groundcover
**Groundcover**: Surface tile extras such as trees, rubble, and radioactive zones mapped in `self.groundcover`.
- **Sources:** `sc2_parse.py:41` []()

### things
**Things**: Dynamic, non-static entities placed on the map (e.g., disasters, fires, police cars, monsters, and animated sprites) stored in `self.things`.
- **Sources:** `sc2_parse.py:42` []()

---

## 5. Graphics and Rendering

### row mode
**Row Mode**: Control codes embedded in SC2K sprite data segments that dictate how pixel drawing loops interpret incoming byte streams (e.g., skipping pixels, drawing solid spans, or applying transparent runs).
- **Sources:** `image_parse.py:102-125` []()

### colour cycling
**Colour Cycling**: Palette-based animation technique where specific color index ranges are rotated cyclically to create animated effects (such as flowing water or flashing lights) without modifying sprite pixel data.
- **Sources:** `README.md:60-64` []()

### palette dict
**Palette Dictionary**: A lookup structure generated from `PAL_MSTR.BMP` that maps raw indices to RGB tuples for sprite rendering.
- **Sources:** `image_parse.py:171-176` []()

### left corner
**Left Corner**: A spatial detection heuristic used to identify the root tile of multi-tile buildings based on coordinate offsets and `Data/buildings.py` structural footprints.
- **Sources:** `sc2_parse.py:141-143` [], `Data/buildings.py` []()

---

## 6. Architectural Mapping: Domain Terms to Code Entities

```mermaid
graph TD
    A["Domain Concept"] -->|Parsed by| B["Code Entity / File"]
    
    subgraph Natural Language Space
        N1["IFF Container"]
        N2["MISC Chunk"]
        N3["ALTM / XTER Layers"]
        N4["Sprite Row Modes"]
        N5["Minimaps"]
    end
    
    subgraph Code Entity Space
        C1["sc2_iff_parse.check_file()"]
        C2["sc2_iff_parse.SC2_SIZE_DICT"]
        C3["City.create_tilelist()"]
        C4["image_parse.create_image()"]
        C5["City.create_minimaps()"]
    end
    
    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3
    N4 -.-> C4
    N5 -.-> C5
```
*Sources: `sc2_iff_parse.py:7-93` [], `image_parse.py:12-125` [], `sc2_parse.py:76-143` []*

```mermaid
graph TD
    S["Serialization & Assets"] -->|Implemented in| F["Module Functions"]
    
    subgraph Domain Concepts
        D1["RLE Compression"]
        D2["Palette Cycling"]
        D3["Left Corner Detection"]
        D4["Things & Groundcover"]
    end
    
    subgraph Code Functions
        E1["sc2_iff_parse.py"]
        E2["image_parse.parse_palette()"]
        E3["sc2_parse.py (City class)"]
        E4["sc2_parse.py (Tile class)"]
    end
    
    D1 -.-> E1
    D2 -.-> E2
    D3 -.-> E3
    D4 -.-> E4
```
*Sources: `sc2_iff_parse.py:1-363` [], `image_parse.py:128-176` [], `sc2_parse.py:15-143` []*