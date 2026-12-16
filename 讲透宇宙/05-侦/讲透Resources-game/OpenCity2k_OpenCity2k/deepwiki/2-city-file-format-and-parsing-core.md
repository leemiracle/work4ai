<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCity2k/OpenCity2k · page 2 City File Format and Parsing Core · fetched 2026-11-16 -->

# City File Format and Parsing Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sc2_iff_parse.py](sc2_iff_parse.py)
- [sc2_parse.py](sc2_parse.py)
- [sc2_serialize.py](sc2_serialize.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the `.sc2` and `.scn` file parsing pipeline in OpenCity2k, transitioning raw binary data into structured `City` objects and serializing them back to compliant game files. 

For detailed technical mechanics, consult the following child pages:
- IFF Container and RLE Compression: See [IFF Container and RLE Compression](#2.1)
- City Data Model: See [City Data Model](#2.2)
- Serialization and Saving: See [Serialization and Saving](#2.3)
- Binary Utilities: See [Binary Utilities](#2.4)

---

## 2. City File Format and Parsing Core Pipeline

SimCity 2000 city files are structured using the Interchange File Format (IFF) standard. The pipeline reads raw byte streams, validates headers, handles Mac resource forks, extracts chunks defined in `sc2_iff_parse.py`, and instantiates the `City` model and its underlying sub-objects (`Tile`, `Minimap`, etc.) via `sc2_parse.py`. Modifications can then be serialized back into binary format using `sc2_serialize.py`.

Title: City Parsing Pipeline Code Mapping
```mermaid
graph TD
    RawFile["Raw City File Bytes"] -->|sc2_iff_parse.check_file| CheckVal["FORM/SCDH Validation"]
    CheckVal -->|sc2_iff_parse.mac_fix| UnpackedIFF["Unpacked IFF Chunks"]
    UnpackedIFF -->|sc2_parse.City.create_tilelist| TileModel["Tile & Building Data Model"]
    UnpackedIFF -->|sc2_parse.City.create_minimaps| MinimapModel["Minimap Grids"]
    TileModel -->|sc2_serialize.serialize_misc| SerializedMisc["MISC Segment (4800 Bytes)"]
    MinimapModel -->|sc2_serialize.serialize_chunks| OutputBytes["Compliant .sc2/.scn Bytes"]
```
Sources: [sc2_iff_parse.py:41-94](), [sc2_parse.py:15-143](), [sc2_serialize.py:33-48]()

---

## 2.1 IFF Container and RLE Compression

The `sc2_iff_parse.py` module handles container validation, chunk boundary extraction, and platform-specific format adjustments. City files begin with a `FORM` header followed by the file size and the `SC2K` or `SCDH` file type signature [sc2_iff_parse.py:61-65](). Mac-formatted city files, which contain an extra 128-byte resource fork, are automatically detected and normalized by `mac_check` and `mac_fix` [sc2_iff_parse.py:96-124]().

Chunk dimensions and expected byte lengths for standard city files are mapped in `SC2_SIZE_DICT` [sc2_iff_parse.py:7-10]().

For detailed error handling classes (`SC2Parse`, `MIFFParse`), chunk extraction routines, and Run-Length Encoding (RLE) compression algorithms, see [IFF Container and RLE Compression](#2.1).

Sources: [sc2_iff_parse.py:7-124]()

---

## 2.2 City Data Model

The `City` class defined in `sc2_parse.py` serves as the central data repository for all simulation parameters, networks, zoning layers, and tile arrays [sc2_parse.py:15-57](). Upon parsing an uncompressed `.sc2` byte array, the city constructs lower-resolution minimaps (`create_minimaps`) [sc2_parse.py:76-114]() and individual tile properties (`create_tilelist`) [sc2_parse.py:115-143]().

For detailed documentation on the `City` class and its sub-objects (`Tile`, `Building`, `Minimap`, `Graph`, `Thing`, `BitFlags`, `Budget`, `Scenario`), see [City Data Model](#2.2).

Sources: [sc2_parse.py:15-143]()

### 2.2.1 MISC Chunk and City Attributes

The `MISC` chunk is a fixed 4800-byte structure storing global game variables, city statistics, simulation settings, active ordinances, and neighbor connectivity data [sc2_serialize.py:51-167](). During serialization (`serialize_misc`), attributes are mapped from the `City` object back into their precise offsets within the byte array [sc2_serialize.py:171-188]().

Sources: [sc2_serialize.py:51-188]()

### 2.2.2 Tiles, Buildings and Building Detection

Individual map locations are represented by `Tile` objects containing terrain attributes (`ALTM`, `XTER`), zoning designations (`XZON`), underground layers (`XUND`), and building indices (`XBLD`) [sc2_parse.py:130-143](). Larger structures span multiple tiles and require left-corner detection heuristics alongside reference tables from `Data/buildings.py` to determine multi-tile building footprints.

For detailed layering specifications and building detection routines, see [City Data Model](#2.2).

Sources: [sc2_parse.py:130-143]()

---

## 2.3 Serialization and Saving

The `sc2_serialize.py` module handles writing out structured `City` data back into valid IFF byte streams. This includes generating container headers (`generate_header`) [sc2_serialize.py:19-30](), formatting city names into `CNAM` chunks (`name_to_cnam`) [sc2_serialize.py:5-16](), and batch-writing chunks while accounting for duplicate entries [sc2_serialize.py:33-48]().

For detailed serialization routines, bit-packing rules, scenario chunk quirks, and round-trip validation, see [Serialization and Saving](#2.3).

Sources: [sc2_serialize.py:5-48]()

---

## 2.4 Binary Utilities

Low-level parsing and serialization rely on primitive helper functions defined in `utils.py`. These utilities handle big-endian numeric unpacking/packing, C-string termination trimming, bitstring conversions, and reverse-engineering diagnostic hex dump helpers.

Title: Binary Utility Functions Mapping
```mermaid
graph LR
    BytesIn["Raw Binary Input"] -->|utils.parse_int32| Int32Val["Signed 32-bit Integer"]
    BytesIn -->|utils.parse_uint32| UInt32Val["Unsigned 32-bit Integer"]
    BytesIn -->|utils.parse_uint16| UInt16Val["Unsigned 16-bit Integer"]
    BytesIn -->|utils.parse_uint8| UInt8Val["Unsigned 8-bit Integer"]
    ObjVal["Python Data Attribute"] -->|utils.serialize_int32| SerializedInt32["Big-Endian 4-byte Buffer"]
    ObjVal -->|utils.serialize_uint32| SerializedUInt32["Big-Endian 4-byte Buffer"]
```
Sources: [sc2_parse.py:6](), [sc2_serialize.py:2]()

For comprehensive details on helper functions, bit manipulations, and buffer slicing primitives, see [Binary Utilities](#2.4).

Sources: [sc2_parse.py:6](), [sc2_serialize.py:2]()

---

