<!-- source: DeepWiki mcp.deepwiki.com · repo LibreDWG/libredwg · page 3 File Format Support · fetched 2026-11-16 -->

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/in_json.c](src/in_json.c)
- [src/out_dxf.c](src/out_dxf.c)
- [src/out_dxfb.c](src/out_dxfb.c)
- [src/out_geojson.c](src/out_geojson.c)
- [src/out_json.c](src/out_json.c)
- [src/spec.h](src/spec.h)

</details>



LibreDWG is a free implementation of the DWG file format that supports reading and writing DWG files as well as converting between DWG and various other formats. This page provides an overview of the file formats supported by LibreDWG, the internal architecture for handling these formats, and the relationship between the different exchange representations.

## Supported File Formats

LibreDWG supports multiple file formats with varying levels of read and write capabilities. The system is designed around a central in-memory structure, `Dwg_Data`, which acts as the hub for all conversions.

### Format Interoperability
The following diagram illustrates how LibreDWG bridges the "Natural Language Space" (user-facing formats) to the "Code Entity Space" (specific implementation files and logic).

**Diagram: Format Conversion Engine**
```mermaid
flowchart TD
    subgraph "External Formats"
        DWG_F["DWG (Binary)"]
        DXF_F["DXF (ASCII)"]
        DXFB_F["DXF (Binary)"]
        JSON_F["JSON / GeoJSON"]
    end

    subgraph "Code Implementation Space"
        DwgData["struct Dwg_Data"]
        
        subgraph "Importers"
            in_dxf["in_dxf.c"]
            in_json["in_json.c"]
            decode["decode.c"]
        end
        
        subgraph "Exporters"
            out_dxf["out_dxf.c"]
            out_dxfb["out_dxfb.c"]
            out_json["out_json.c"]
            out_geojson["out_geojson.c"]
        end
    end

    DWG_F <--> decode & out_dxfb --> DwgData
    DXF_F <--> in_dxf & out_dxf --> DwgData
    JSON_F <--> in_json & out_json --> DwgData
    DwgData --> out_geojson --> JSON_F
```
Sources: [src/out_dxf.c:13-16](), [src/in_json.c:13-16](), [src/out_json.c:13-16](), [src/out_dxfb.c:13-16]()

### DWG Format
As the primary format, LibreDWG provides comprehensive support for DWG binary files. It handles the evolution of the format from early versions (R1.1) to modern versions (R2021). The implementation manages complex structures like the object map, handle streams, and version-specific bit-encodings.

For details, see [DWG Format](#3.1).

### DXF Format
DXF (Drawing Exchange Format) support includes both the standard ASCII representation and the compact Binary DXF (DXFB). The implementation uses a spec-driven pipeline to map DWG objects to DXF group codes.
- **ASCII DXF**: Handled primarily in `out_dxf.c` [src/out_dxf.c:14-15]() and `in_dxf.c`.
- **Binary DXF**: Specifically optimized in `out_dxfb.c` [src/out_dxfb.c:14-15]().

For details, see [DXF Format](#3.2).

### JSON and GeoJSON
LibreDWG supports modern web-friendly formats for both import and export.
- **JSON**: Provides a full structural dump of the `Dwg_Data` tree.
- **GeoJSON**: A specialized output format for geographic data, mapping DWG entities to features and geometries (Points, LineStrings, Polygons) [src/out_geojson.c:62-87]().
- **Import**: Uses the `jsmn` parser [src/in_json.c:54-55]() to reconstruct DWG structures from JSON.

For details, see [JSON Format](#3.3).

### Other Export Formats
Additional formats are supported for visualization and document exchange:
- **SVG**: Scalable Vector Graphics for web display.
- **PostScript (PS)**: For high-quality printing and vector document exchange.

For details, see [Other Formats](#3.4).

## Format Handling Architecture

The core of LibreDWG's format support is the transformation between the raw file bitstream and the `Dwg_Data` object model.

**Diagram: Bitstream to Object Mapping**
```mermaid
graph LR
    subgraph "Bitstream Layer"
        BC["struct Bit_Chain"]
        bits["bits.c"]
    end

    subgraph "Object Model"
        DO["struct Dwg_Object"]
        DD["struct Dwg_Data"]
    end

    subgraph "Format Logic"
        spec["spec.h / .spec files"]
        dynapi["dynapi.c"]
    end

    BC --> bits
    bits --> spec
    spec --> DO
    DO --> DD
    DD -- "Dynamic Access" --> dynapi
```
Sources: [src/spec.h:49-56](), [src/bits.h:69-80](), [src/in_json.c:35-37]()

### Data Type Mapping
The library uses a set of macros and functions to handle the diverse data types required by different formats, such as `BITCODE_BL` (Bitlong), `BITCODE_RD` (Raw Double), and `BITCODE_TV` (Text Value) [src/out_json.c:146-168]().

| Format | String Handling | Coordinate System | Primary Logic |
| :--- | :--- | :--- | :--- |
| **DWG** | Codepage/UTF-16 | WCS/OCS | `decode.c` / `encode.c` |
| **DXF** | Codepage/MIF | Group Codes | `out_dxf.c` |
| **JSON** | UTF-8 | Field Names | `out_json.c` |
| **GeoJSON** | UTF-8 | Long/Lat (or WCS) | `out_geojson.c` |

Sources: [src/out_dxf.c:90-137](), [src/out_json.c:168-180](), [src/out_geojson.c:53-61]()

### Spec-Driven Pipeline
LibreDWG heavily utilizes `.spec` files and the `ACTION` macro system [src/spec.h:49-51]() to ensure that the logic for different formats (decode, encode, dxf, json) remains synchronized with the underlying DWG object definitions. This allows the library to maintain consistency across all supported formats.

Sources: [src/spec.h:13-56](), [src/out_dxf.c:80-81](), [src/out_json.c:67-68]()

---

