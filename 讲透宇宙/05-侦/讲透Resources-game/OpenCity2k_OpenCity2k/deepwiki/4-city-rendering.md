<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCity2k/OpenCity2k · page 4 City Rendering · fetched 2026-11-16 -->

# City Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Data/buildings.py](Data/buildings.py)
- [Examples & Utilities/city_minimaps.py](Examples & Utilities/city_minimaps.py)
- [Examples & Utilities/city_preview.py](Examples & Utilities/city_preview.py)

</details>



## Purpose and Scope

City rendering in OpenCity2k covers the generation of visual representations of the city map. This includes full-fidelity isometric viewport previews complete with terrain, water, infrastructure networks, buildings, zone overlays, disasters, and animated items, as well as compact 128x128 diagnostic minimaps for simulation metrics, services, and networks. 

This is a parent page providing a high-level overview. For deep technical details, refer to the child pages:
- [Isometric Preview Renderer](#4.1) — Details on layer compositing order, altitude offsets, highway/traffic masking, things, disasters, procedural monsters, and text rendering (`city_preview.py`).
- [Building and Tile Data Tables](#4.2) — Details on the `tile_data` schema, sizes, costs, utilities, and microsim assignments (`Data/buildings.py`).
- [Minimap Rendering](#4.3) — Details on 128x128 map generation across networks, services, and simulation metrics (`city_minimaps.py`).

---

## 4.1 Isometric Preview Renderer

The isometric preview renderer is implemented in `Examples & Utilities/city_preview.py` [Examples & Utilities/city_preview.py:1-136]() and is responsible for drawing a complete, high-resolution visual representation of an OpenCity2k map. It iterates through the map tiles in a diagonal rendering order [Examples & Utilities/city_preview.py:60-69]() and constructs a composite RGBA image layer by layer.

The rendering pipeline overlays terrain, zones, groundcover (such as trees and parks), infrastructure networks (roads, rails, power lines), buildings, disasters, dynamic "things", and textual signs. A special handling case is implemented for 2x2 highway tiles, which allow underlying terrain and lower tile graphics to show through via custom cropping and re-compositing [Examples & Utilities/city_preview.py:25-29]().

For detailed information on compositing orders, altitude handling, highway edge masks, and special effects, see [Isometric Preview Renderer](#4.1).

Sources: `Examples & Utilities/city_preview.py`

---

## 4.2 Building and Tile Data Tables

Tile and building metadata is stored as large dictionaries and data structures in `Data/buildings.py` [Data/buildings.py:33-1776](). This metadata informs both the simulation engine and the rendering pipeline about how individual tile IDs map to physical properties, graphical dimensions, utility requirements, and simulation routines.

Each entry in `tile_data` defines attributes such as:
- **Name and Dimensions**: Human-readable identifiers and square size configurations (`size`) [Data/buildings.py:12-13]().
- **Utility Consumption and Production**: Requirements for water pipes and electrical power, along with generation metrics (`water`, `power`, `power_reported`) [Data/buildings.py:15-24]().
- **Economy**: Construction costs and annual maintenance expenses (`cost`, `maintenance`) [Data/buildings.py:25-26]().
- **Microsimulation Tags**: Association with specific simulation modules like `hospital`, `police`, `fire`, `stadium`, or `power` (`microsim`) [Data/buildings.py:29-30]().

For detailed field definitions and accessor helpers, see [Building and Tile Data Tables](#4.2).

Sources: `Data/buildings.py`

---

## 4.3 Minimap Rendering

Minimap generation is handled by `Examples & Utilities/city_minimaps.py` [Examples & Utilities/city_minimaps.py:1-142](), which extracts data from a parsed `City` model and renders scaled-down 128x128 pixel overviews. These minimaps mirror the analytical and diagnostic views available in the original game interface, including:
- **Structures and Terrain Base Maps**: Visualizing water, terrain altitude gradients, rubble, trees, and buildings [Examples & Utilities/city_minimaps.py:25-54]().
- **Zone Maps**: Highlighting residential, commercial, and industrial zoning allocations [Examples & Utilities/city_minimaps.py:57-80]().
- **Overlay Maps**: Binned gradient maps for traffic, pollution, land value, crime, coverage, and density [Examples & Utilities/city_minimaps.py:83-109]().
- **Network and Utility Maps**: Highlighting roads, rail networks, subways, and water pipes [Examples & Utilities/city_minimaps.py:112-142]().

For detailed palette mappings and generation algorithms, see [Minimap Rendering](#4.3).

Sources: `Examples & Utilities/city_minimaps.py`

---

## Architecture and Pipeline Overview

The following architectural diagram illustrates how data flows from parsed city structures and asset tables into the rendering subsystems for preview images and minimaps.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CityObj["sc2_parse.City"] --> PreviewScript["city_preview.py"]
        CityObj --> MinimapScript["city_minimaps.py"]
        BuildingData["Data/buildings.py"] --> PreviewScript
        BuildingData --> MinimapScript
        SpriteDict["Sprite Assets & Palette"] --> PreviewScript
        SpriteDict --> MinimapScript
        
        PreviewScript --> IsometricImage["Isometric PNG Output"]
        MinimapScript --> MinimapImage["128x128 Minimap PNG"]
    end
```
Sources: `Examples & Utilities/city_preview.py`, `Examples & Utilities/city_minimaps.py`, `Data/buildings.py`

```mermaid
graph TD
    subgraph "Rendering Pipeline Flow"
        Start["Load City Model"] --> Terrain["draw_terrain_layer"]
        Terrain --> Zones["create_zone_layer"]
        Zones --> Groundcover["create_groundcover_layer"]
        Groundcover --> Networks["create_network_layer"]
        Networks --> Buildings["create_buildings"]
        Buildings --> Effects["Disasters & Things & Signs"]
        Effects --> FinalImage["Composite RGBA Image"]
    end
```
Sources: `Examples & Utilities/city_preview.py`

---

