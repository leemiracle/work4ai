<!-- source: DeepWiki mcp.deepwiki.com · repo mapeditor/tiled · page 8 File Formats · fetched 2026-11-12 -->

# File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/index.rst
- docs/manual/export-custom.rst
- docs/manual/export-generic.rst
- docs/manual/export-image.rst
- docs/manual/export-other.rst
- docs/manual/export.rst
- docs/manual/images/export/stardew-valley-map.png
- docs/manual/images/preferences-general.png
- docs/manual/images/python-windows.png
- docs/manual/introduction.rst
- docs/manual/maps.rst
- docs/manual/python.rst
- docs/reference/global-tile-ids.rst
- docs/reference/json-map-format.rst
- docs/reference/support-for-tmx-maps.rst
- docs/reference/tmx-changelog.rst
- docs/reference/tmx-map-format.rst
- src/libtiled/map.cpp
- src/libtiled/map.h
- src/libtiled/mapreader.cpp
- src/libtiled/maptovariantconverter.cpp
- src/libtiled/maptovariantconverter.h
- src/libtiled/mapwriter.cpp
- src/libtiled/varianttomapconverter.cpp
- src/libtiled/varianttomapconverter.h
- src/plugins/gmx/gmxplugin.cpp
- src/plugins/lua/luaplugin.cpp
- src/plugins/lua/luatablewriter.cpp
- src/plugins/lua/luatablewriter.h
- src/tiled/changemapproperty.h

</details>



## Purpose and Scope

This page describes the map and tileset file formats supported by Tiled, the C++ serialization classes that implement them, tile data encoding options, and the Global Tile ID scheme used to reference tiles across formats. It covers both the native read/write formats (TMX/JSON) and the plugin-based export-only formats (Lua, GMX, etc.).

- For a detailed field-by-field specification of the TMX and JSON formats, see [TMX and JSON Formats](#8.1).
- For an in-depth look at the individual serialization C++ classes, see [Map Serialization](#8.2).
- For adding custom formats via JavaScript scripting, see [Scripting API](#7.1).
- For native C++ plugins and the Python plugin, see [Plugin System](#7.2).

---

## Supported Formats

Tiled groups formats into three categories:

| Category | Description |
|----------|-------------|
| **Native read/write** | Tiled can open and save these directly (TMX, JSON) |
| **Plugin export-only** | Available via compiled C++ plugins; write-only (Lua, GMX, Godot, etc.) |
| **Custom** | Registered at runtime via JavaScript or Python scripts |

### Format Reference Table

| Format | Extension(s) | Asset Types | Direction | Key Classes |
|--------|-------------|-------------|-----------|-------------|
| TMX | `.tmx` | Map | Read/Write | `MapReader`, `MapWriter` |
| TSX | `.tsx` | Tileset | Read/Write | `MapReader`, `MapWriter` |
| TX | `.tx` | Object Template | Read/Write | `MapReader`, `MapWriter` |
| JSON Map | `.tmj`, `.json` | Map | Read/Write | `MapToVariantConverter`, `VariantToMapConverter` |
| JSON Tileset | `.tsj`, `.json` | Tileset | Read/Write | `MapToVariantConverter`, `VariantToMapConverter` |
| Lua | `.lua` | Map, Tileset | Write only | `LuaPlugin`, `LuaWriter`, `LuaTableWriter` |
| GameMaker | `.room.gmx` | Map | Write only | `GmxPlugin` |

Sources: [src/libtiled/mapreader.cpp:62-154](), [src/libtiled/mapwriter.cpp:59-110](), [src/libtiled/maptovariantconverter.h:44-95](), [src/libtiled/varianttomapconverter.h:45-90](), [src/plugins/lua/luaplugin.cpp:59-111](), [src/plugins/gmx/gmxplugin.cpp:99-110]()

---

## Format-to-Implementation Mapping

**File formats and their implementing classes**

```mermaid
graph TD
    subgraph "Native XML Formats"
        tmx_file["&quot;.tmx / .tsx / .tx&quot;"]
    end
    subgraph "Native JSON Formats"
        json_file["&quot;.tmj / .tsj / .json&quot;"]
    end
    subgraph "Plugin Export Formats"
        lua_file["&quot;.lua&quot;"]
        gmx_file["&quot;.room.gmx&quot;"]
    end

    subgraph "libtiled (src/libtiled/)"
        MapReaderPrivate["MapReaderPrivate\nmapreader.cpp"]
        MapWriterPrivate["MapWriterPrivate\nmapwriter.cpp"]
        VariantToMapConverter["VariantToMapConverter\nvarianttomapconverter.cpp"]
        MapToVariantConverter["MapToVariantConverter\nmaptovariantconverter.cpp"]
    end

    subgraph "plugins (src/plugins/)"
        LuaWriter["LuaWriter\nluaplugin.cpp"]
        GmxPlugin["GmxPlugin\ngmxplugin.cpp"]
    end

    tmx_file -->|"read"| MapReaderPrivate
    MapReaderPrivate -->|"produces Map/Tileset"| Model["Map / Tileset"]
    Model -->|"write"| MapWriterPrivate
    MapWriterPrivate -->|"write"| tmx_file

    json_file -->|"read"| VariantToMapConverter
    VariantToMapConverter -->|"produces Map/Tileset"| Model
    Model -->|"write"| MapToVariantConverter
    MapToVariantConverter -->|"write"| json_file

    Model -->|"write"| LuaWriter
    LuaWriter --> lua_file

    Model -->|"write"| GmxPlugin
    GmxPlugin --> gmx_file
```

Sources: [src/libtiled/mapreader.cpp:156-206](), [src/libtiled/mapwriter.cpp:123-194](), [src/libtiled/varianttomapconverter.cpp:49-162](), [src/libtiled/maptovariantconverter.cpp:41-133](), [src/plugins/lua/luaplugin.cpp:113-201]()

---

## Native Formats: TMX and JSON

### TMX (Tile Map XML)

TMX is the primary XML-based format. Maps are stored in `.tmx`, tilesets in `.tsx`, and object templates in `.tx`. Reading uses Qt's `QXmlStreamReader`; writing uses `QXmlStreamWriter`.

A map file has this top-level structure:

```xml
<map version="1.10" orientation="orthogonal" width="20" height="15"
     tilewidth="32" tileheight="32" infinite="0" nextlayerid="4" nextobjectid="5">
  <editorsettings>
    <chunksize width="16" height="16"/>
    <export target="output.json" format="json"/>
  </editorsettings>
  <properties> ... </properties>
  <tileset firstgid="1" source="tiles.tsx"/>
  <layer id="1" name="Ground" width="20" height="15">
    <data encoding="base64" compression="zlib"> ... </data>
  </layer>
  <objectgroup id="2" name="Objects"> <object .../> </objectgroup>
  <imagelayer id="3" name="Background"> <image source="bg.png"/> </imagelayer>
  <group id="4" name="GroupLayer"> ... </group>
</map>
```

A standalone tileset file (`.tsx`) has a `<tileset>` root element (without `firstgid`).

### JSON Format

The JSON format mirrors TMX structure using objects and arrays. The `type` field on the root object distinguishes `"map"` from `"tileset"`.

The `MapToVariantConverter` class has a `mVersion` field controlling output compatibility:
- **Version 1** (Tiled ≤ 1.1): tile properties in separate `tileproperties`/`tilepropertytypes` maps keyed by string tile ID.
- **Version 2** (Tiled ≥ 1.2): `tiles` as an array of objects each with an `id` field; properties stored inline.

Sources: [src/libtiled/maptovariantconverter.h:44-48](), [src/libtiled/maptovariantconverter.cpp:280-350]()

---

## Tile Layer Data Encoding

The `Map::LayerDataFormat` enum [src/libtiled/map.h:116-123]() controls how GID arrays are encoded inside `<data>` elements (TMX) or `data` fields (JSON):

| `LayerDataFormat` Enum | TMX Attribute | Description |
|------------------------|---------------|-------------|
| `XML` | *(no attribute)* | One `<tile gid="N"/>` element per cell |
| `CSV` | `encoding="csv"` | Comma-separated GID integers |
| `Base64` | `encoding="base64"` | Raw 4-byte-per-cell binary, base64-encoded |
| `Base64Gzip` | `encoding="base64" compression="gzip"` | gzip-compressed, base64-encoded |
| `Base64Zlib` | `encoding="base64" compression="zlib"` | zlib-compressed, base64-encoded |
| `Base64Zstandard` | `encoding="base64" compression="zstd"` | Zstandard-compressed, base64-encoded |

The default format for new maps is `Base64Zlib`. `MapWriterPrivate` stores the active format in `mLayerDataFormat` and applies it in `writeTileLayerData()`.

Sources: [src/libtiled/map.h:116-123](), [src/libtiled/mapwriter.cpp:76](), [src/libtiled/mapwriter.cpp:587-633](), [src/libtiled/mapreader.cpp:931-1000]()

### Infinite Maps and Chunks

When `Map::infinite()` is `true`, tile layer data is broken into `<chunk>` sub-elements (TMX) or a `chunks` array (JSON). Each chunk records `x`, `y`, `width`, `height` in tile coordinates and contains tile data in the configured encoding. Default chunk size is 16×16 tiles, configurable via `<editorsettings><chunksize>`.

`MapWriterPrivate::writeTileLayer()` [src/libtiled/mapwriter.cpp:534-585]() calls `tileLayer.sortedChunksToWrite(mChunkSize)` to get the list of populated chunk rectangles before writing them.

Sources: [src/libtiled/mapwriter.cpp:565-584](), [src/libtiled/mapreader.cpp:340-370]()

---

## Global Tile IDs (GIDs)

Every tile cell in layer data is stored as a 32-bit unsigned integer called a Global Tile ID. The upper four bits encode flip and rotation flags; the remaining bits hold the tile's position within the global tileset address space.

| Bits | Flag |
|------|------|
| Bit 31 | Flip horizontally |
| Bit 30 | Flip vertically |
| Bit 29 | Flip diagonally (transpose) |
| Bit 28 | Rotate 120° (hexagonal maps only) |
| Bits 0–27 | Tileset `firstgid` + local tile index |

A GID of `0` represents an empty cell.

The `GidMapper` class manages the `firstgid`-to-`Tileset` mapping and provides the encoding/decoding functions `cellToGid()` and `gidToCell()`. Every serialization class maintains its own `GidMapper mGidMapper` instance, populated from the ordered tileset list as tilesets are processed.

**GID resolution across serialization classes**

```mermaid
graph LR
    subgraph "GidMapper (libtiled/gidmapper.h)"
        insert["insert(firstGid, tileset)"]
        cellToGid["cellToGid(cell) -> uint"]
        gidToCell["gidToCell(gid) -> Cell"]
    end

    MapWriterPrivate["MapWriterPrivate\n(mapwriter.cpp)"] --> insert
    MapWriterPrivate --> cellToGid

    MapReaderPrivate["MapReaderPrivate\n(mapreader.cpp)"] --> insert
    MapReaderPrivate --> gidToCell

    MapToVariantConverter["MapToVariantConverter\n(maptovariantconverter.cpp)"] --> insert
    MapToVariantConverter --> cellToGid

    VariantToMapConverter["VariantToMapConverter\n(varianttomapconverter.cpp)"] --> insert
    VariantToMapConverter --> gidToCell

    LuaWriter["LuaWriter\n(luaplugin.cpp)"] --> insert
    LuaWriter --> cellToGid
```

Sources: [src/libtiled/mapwriter.cpp:105](), [src/libtiled/mapreader.cpp:147](), [src/libtiled/maptovariantconverter.h:84](), [src/libtiled/varianttomapconverter.h:73](), [src/plugins/lua/luaplugin.cpp:103]()

---

## Embedded vs. External Tilesets

Both TMX and JSON support two tileset storage modes:

- **Embedded**: The full tileset definition appears inline inside the map file.
- **External**: The map file contains only `firstgid` and a relative `source` path. The tileset data is in a separate `.tsx` / `.tsj` file.

When writing, `MapWriterPrivate::writeTileset()` [src/libtiled/mapwriter.cpp:307-325]() checks `tileset.fileName()`. If non-empty, it writes only the `firstgid` + `source` attributes and returns without writing tileset content.

When reading an external tileset reference, `MapReaderPrivate::readTileset()` [src/libtiled/mapreader.cpp:451-464]() calls `p->readExternalTileset()`. If loading fails, it inserts a placeholder `Tileset` with `status = LoadingError` so the rest of the map can still load.

Sources: [src/libtiled/mapreader.cpp:372-470](), [src/libtiled/mapwriter.cpp:307-330](), [src/libtiled/varianttomapconverter.cpp:230-251](), [src/libtiled/maptovariantconverter.cpp:162-178]()

---

## Properties Serialization

Custom properties on maps, layers, objects, tiles, tilesets, and Wang sets are serialized differently per format:

| Format | Property Representation |
|--------|------------------------|
| **TMX** | `<properties>` container with `<property name="..." type="..." value="..."/>` children; class-typed properties have a nested `<properties>` child |
| **JSON (v2)** | `"properties"` array: `[{"name":"...","type":"...","value":...,"propertytype":"..."}]` |
| **Lua** | Flat `properties` table keyed by property name; object references written as `{id = N}` sub-tables |

Sources: [src/libtiled/mapreader.cpp:1475-1600](), [src/libtiled/mapwriter.cpp:870-930](), [src/libtiled/maptovariantconverter.cpp:364-420](), [src/plugins/lua/luaplugin.cpp:276-299]()

---

## Lua Export Format

The Lua plugin at `src/plugins/lua/luaplugin.cpp` provides two write-only formats: `LuaMapFormat` and `LuaTilesetFormat`. Output is a Lua file returning a table (`return { ... }`).

The `LuaWriter` class delegates all output to `LuaTableWriter` [src/plugins/lua/luatablewriter.cpp](), which manages indentation, comma placement, and quoting. Tile layer data behavior depends on the configured encoding:

- `XML` and `CSV`: tile GIDs are written as a Lua array (`data = {1, 2, 3, ...}`), using the `"lua"` encoding label.
- `Base64*`: tile data is base64-encoded (and optionally compressed), written as a string value.

Sources: [src/plugins/lua/luaplugin.cpp:545-641](), [src/plugins/lua/luatablewriter.cpp]()

---

## Editor Settings Persistence

The `<editorsettings>` element (TMX) / `"editorsettings"` object (JSON) stores data consumed only by the Tiled editor itself, not by importers:

| Setting | Field in Map | Description |
|---------|-------------|-------------|
| `chunksize` | `Map::chunkSize()` | Chunk dimensions for infinite maps |
| `export.target` | `Map::exportFileName` | Last export path |
| `export.format` | `Map::exportFormat` | Short name of the last export format |

These are written only when they differ from defaults [src/libtiled/mapwriter.cpp:252-272]().

Sources: [src/libtiled/map.h:76-78](), [src/libtiled/mapreader.cpp:340-370](), [src/libtiled/mapwriter.cpp:252-272]()

---

## Backwards Compatibility

The codebase handles several format migrations transparently on read:

| Issue | Version | Handling |
|-------|---------|----------|
| `type` vs `class` on tiles/objects | 1.9 → 1.10 | `FileFormat::classPropertyNameForObject()` selects the correct attribute name per compatibility version |
| Terrain types → WangSet | pre-1.5 | `readTilesetTerrainTypes()` converts `<terraintypes>` into a `WangSet::Corner` set |
| Old WangId hex encoding | pre-1.5 | `WangId::fromUint()` handles the old 32-bit hex format |
| Separate corner/edge Wang colors | pre-1.5 | `wangcornercolor`/`wangedgecolor` elements remapped to unified `wangcolor` with index remapping |
| TMW-style animation frame properties | legacy | `animation-frame0`/`animation-delay0` properties converted to `Tile::setFrames()` |

Sources: [src/libtiled/mapreader.cpp:725-863](), [src/libtiled/mapreader.cpp:581-599](), [src/plugins/lua/luaplugin.cpp:54-57]()

---

