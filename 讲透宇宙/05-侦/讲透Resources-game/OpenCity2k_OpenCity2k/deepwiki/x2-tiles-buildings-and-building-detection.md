<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCity2k/OpenCity2k · extra page Tiles, Buildings and Building Detection · fetched 2026-11-16 -->

# Tiles, Buildings and Building Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Data/buildings.py](Data/buildings.py)
- [Examples & Utilities/city_preview.py](Examples & Utilities/city_preview.py)
- [sc2_parse.py](sc2_parse.py)

</details>



## Purpose and Scope
This page details the structural data layers (`ALTM`, `XTER`, `XZON`, `XUND`, `XBLD`, `XTXT`, and `XBIT`) that define the terrain, infrastructure, zones, and building layouts in OpenCity2k. It covers how tile attributes are parsed from raw binary chunks into the `Tile` and `City` data models in `sc2_parse.py`, how building dimensions and properties are defined in `Data/buildings.py`, and the left-corner detection heuristics used to reconstruct multi-tile structures.

---

## 1. Map Layers and Core Data Layout (`ALTM`, `XTER`, `XZON`, `XUND`, `XBLD`, `XTXT`, `XBIT`)

The city grid is composed of a 128x128 array of tiles (or scaled equivalents). Each layer represents a specific facet of simulation data extracted from the uncompressed IFF chunks via `sc2_parse.py`.

* **`ALTM` (Altitude Layer)**: Consists of 2-byte values per tile that encode both water depth and surface altitude using bit fields parsed via `sc2_parse.py` [sc2_parse.py:130-138](). Bits 6–11 represent water depth, while bits 11 onward represent the surface altitude. Bits 0–5 store tunnel altitude offsets.
* **`XTER` (Terrain Layer)**: A 1-byte value per tile indicating the fundamental terrain type (e.g., water, grass, slope, or shore types) [sc2_parse.py:131]().
* **`XZON` (Zone Layer)**: Encodes zoning designations and zone corner flags [sc2_parse.py:141-143](). The upper bits define zone corner markers which are crucial for multi-tile building boundary calculations.
* **`XUND` (Underground Layer)**: Tracks underground infrastructure such as water pipes, subways, and tunnels.
* **`XBLD` (Building Layer)**: Stores building IDs corresponding to entries in the building lookup tables.
* **`XTXT` (Text/Sign Layer)**: Associates user-placed text labels or map markers with specific tiles.
* **`XBIT` (Bit Flags Layer)**: Stores auxiliary tile states such as power status, water connection, fire, and police coverage flags.

```mermaid
graph TD
    subgraph RawIFFData["Raw IFF Byte Buffers"]
        ALTM["ALTM Chunk"]
        XTER["XTER Chunk"]
        XZON["XZON Chunk"]
        XBLD["XBLD Chunk"]
    end

    subgraph ParsingCore["sc2_parse.py"]
        ParseTile["City.create_tilelist()"]
    end

    subgraph DataModel["City & Tile Objects"]
        TileObj["Tile Object"]
        WaterDepth["tile.water_depth"]
        Altitude["tile.altitude"]
        Terrain["tile.terrain"]
        ZoneCorners["tile.zone_corners"]
    end

    ALTM --> ParseTile
    XTER --> ParseTile
    XZON --> ParseTile
    XBLD --> ParseTile

    ParseTile --> TileObj
    TileObj --> WaterDepth
    TileObj --> Altitude
    TileObj --> Terrain
    TileObj --> ZoneCorners
```
*Sources: `sc2_parse.py:115-143`*

---

## 2. Building Metadata and Dimensions (`Data/buildings.py`)

Building characteristics, costs, capacities, and footprints are defined within the `tile_data` dictionary inside `Data/buildings.py`. Every tile ID maps to a property schema that governs its behavior during simulation and rendering [Data/buildings.py:33]().

### Tile Property Schema
- `name`: Human-readable identifier for the tile or building type [Data/buildings.py:12]().
- `size`: The integer edge dimension of the structure (e.g., `1` for 1x1, `2` for 2x2, up to `4` for large structures) [Data/buildings.py:13]().
- `corners`: Boolean indicating whether the tile initializes zone corner bits in `XZON` [Data/buildings.py:14]().
- `water` / `power`: Resource consumption requirements [Data/buildings.py:15-16]().
- `zone`: Classification string (`residential`, `commercial`, `industrial`, `military`, `airport`, `seaport`, or `special`) [Data/buildings.py:18]().
- `cost` / `maintenance`: Financial parameters for plopping and upkeep [Data/buildings.py:25-26]().
- `microsim`: Specific simulation handler tag (e.g., `city_hall`, `hospital`, `police`, `fire`, `stadium`) [Data/buildings.py:30]().

```mermaid
graph TD
    subgraph BuildingDataFile["Data/buildings.py"]
        TileData["tile_data Dict"]
        IDLookup["Hex ID Lookup (0x00 - 0xXX)"]
    end

    subgraph RenderingAndParsing["Consumer Modules"]
        CityPreview["Examples & Utilities/city_preview.py"]
        GetSize["get_building_size()"]
    end

    TileData --> IDLookup
    IDLookup --> GetSize
    GetSize --> CityPreview
```
*Sources: `Data/buildings.py:1-33`, `Examples & Utilities/city_preview.py:9`*

---

## 3. Building Detection and the Left-Corner Heuristic

Because SimCity 2000 formats multi-tile structures (such as 2x2, 3x3, or 4x4 buildings) by referencing individual component tiles across the grid, OpenCity2k employs a spatial resolution heuristic to reconstruct unified building objects. 

1. **Left-Corner Identification**: When iterating through the grid, the parser checks building IDs and zone corner bits (`XZON`) to identify the anchor or "left-corner" tile of a multi-tile structure.
2. **Dimension Mapping**: Using the building ID, the parser queries `Data/buildings.py` via helper functions like `get_building_size()` to determine the footprint dimensions [Examples & Utilities/city_preview.py:9]().
3. **Layer Compositing**: During rendering (`Examples & Utilities/city_preview.py`), the terrain layer checks whether a building occupies a given coordinate (`building_here`), suppressing underlying terrain or blending overlapping network sprites (such as 2x2 highway tiles) accordingly [Examples & Utilities/city_preview.py:80-100]().

```mermaid
graph TD
    subgraph SpatialAnalysis["Left-Corner Heuristic"]
        GridIter["Iterate tilelist (row, col)"]
        CheckID["Inspect building.building_id >= 108"]
        CheckCorner["Verify XZON Zone Corners"]
        LookupSize["Query get_building_size()"]
    end

    subgraph Compositing["Examples & Utilities/city_preview.py"]
        DrawTerrain["draw_terrain_layer()"]
        SuppressTerrain["Suppress Terrain Under Building"]
        PasteBuilding["Paste Building Image at Pixel Coordinates"]
    end

    GridIter --> CheckID
    CheckID --> CheckCorner
    CheckCorner --> LookupSize
    LookupSize --> DrawTerrain
    DrawTerrain --> SuppressTerrain
    SuppressTerrain --> PasteBuilding
```
*Sources: `Examples & Utilities/city_preview.py:21-136`, `Data/buildings.py:33-33`*

---

