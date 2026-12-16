<!-- source: DeepWiki mcp.deepwiki.com · repo LibreDWG/libredwg · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [AUTHORS](AUTHORS)
- [ChangeLog](ChangeLog)
- [HACKING](HACKING)
- [Makefile.am](Makefile.am)
- [NEWS](NEWS)
- [README](README)
- [TODO](TODO)
- [configure.ac](configure.ac)
- [doc/LibreDWG.texi](doc/LibreDWG.texi)
- [examples/Makefile.am](examples/Makefile.am)
- [programs/Makefile.am](programs/Makefile.am)
- [src/Makefile.am](src/Makefile.am)

</details>



LibreDWG is a free C library designed to read and write DWG and DXF files. The DWG format is a proprietary binary format created in the 1970s for CAD applications and is currently the native format for AutoCAD [doc/LibreDWG.texi:87-91](). As part of the GNU project, LibreDWG is released under the GPLv3+ license [doc/LibreDWG.texi:92-95]().

The library provides approximately 99% coverage of the DWG specification, supporting versions from R1.2 up to R2018 [doc/LibreDWG.texi:115-119](). It includes a robust decoding engine, an encoding engine (stable for versions up to R2004), and a suite of conversion tools for DXF, JSON, and SVG [README:15-20]().

## Library Core Functionality

LibreDWG provides several core capabilities:

1.  **Reading DWG files**: Decoding binary DWG data into memory structures [src/decode.c:38-42]().
2.  **Writing DWG files**: Encoding in-memory structures to binary DWG files (up to R2004) [NEWS:8-10]().
3.  **Format conversion**: Import/export between DWG and formats like DXF, JSON, SVG, and PostScript [programs/Makefile.am:28-43]().
4.  **Data access**: A C API and Dynamic API (DynAPI) for creating, reading, and modifying DWG data [src/dwg_api.c:48](), [src/dynapi.c:46]().

Sources: [doc/LibreDWG.texi:115-124](), [README:15-23](), [src/Makefile.am:32-80]()

## Architecture Overview

The architecture is built on a spec-driven pipeline where bit-level operations handle the binary stream, which is then mapped to high-level C structures.

### System Mapping: Logic to Code

The following diagram bridges high-level library systems to their specific implementation entities in the codebase.

```mermaid
graph TD
    subgraph "Logic Space"
        Core["Core Data Management"]
        IO["I/O Engine"]
        Meta["Metadata & Reflection"]
        Tools["User Utilities"]
    end

    subgraph "Code Entity Space"
        DwgData["struct _Dwg_Data"]
        BitChain["struct _Bit_Chain"]
        Decode["dwg_decode()"]
        Encode["dwg_encode()"]
        DynAPI["Dwg_DYNAPI_field"]
        CLI["dwgread / dwgwrite"]
    end

    Core --- DwgData
    Core --- BitChain
    IO --- Decode
    IO --- Encode
    Meta --- DynAPI
    Tools --- CLI
```

Sources: [include/dwg.h:233-710](), [src/bits.h](), [src/decode.c](), [src/encode.c](), [src/dynapi.h](), [programs/dwgread.c]()

## Data Flow

Data flow in LibreDWG typically involves moving from a bitstream (via `Bit_Chain`) to a structured object graph (`Dwg_Data`) and back.

```mermaid
flowchart LR
    subgraph "Input Source"
        BinaryDWG["DWG Binary"]
        ASCII_DXF["DXF / JSON"]
    end

    subgraph "Bitstream Layer"
        BC["Bit_Chain"]
    end

    subgraph "Object Graph"
        Data["Dwg_Data"]
        Objs["Dwg_Object[]"]
    end

    subgraph "Output Sink"
        Export["DXF / JSON / SVG"]
        NewDWG["DWG Binary"]
    end

    BinaryDWG -->|"bit_read_*"| BC
    BC -->|"dwg_decode()"| Data
    ASCII_DXF -->|"in_dxf.c / in_json.c"| Data
    Data --> Objs
    Objs -->|"dwg_encode()"| BC
    BC -->|"bit_write_*"| NewDWG
    Data -->|"out_dxf.c / out_json.c"| Export
```

Sources: [src/decode.c:119-247](), [src/encode.c](), [src/in_dxf.c](), [src/out_dxf.c](), [src/bits.c]()

## Key Data Structures

The internal representation of DWG content centers around the `Dwg_Data` structure, which acts as the root container for all headers, objects, and entities.

| Structure | Purpose | Location |
| :--- | :--- | :--- |
| `Dwg_Data` | Main container for a DWG document, including header variables and object arrays. | [include/dwg.h:2614-2661]() |
| `Dwg_Object` | Wrapper for all DWG objects/entities; contains common metadata like handles. | [include/dwg.h:2555-2598]() |
| `Bit_Chain` | Manages the bit-level stream for reading/writing, tracking byte/bit offsets. | [src/bits.h:35-49]() |
| `Dwg_Object_Ref` | Represents a pointer/handle reference between objects. | [include/dwg.h:218-228]() |

Sources: [include/dwg.h](), [src/bits.h]()

## Library Components

LibreDWG is organized into specialized subsystems to handle the complexity of the DWG format.

| Component | Description | Key Files |
| :--- | :--- | :--- |
| **Decoding Engine** | Multi-stage pipeline for different DWG versions (R13, R2004, R2007). | `src/decode.c`, `src/decode_r2007.c` |
| **Encoding Engine** | Serializes `Dwg_Data` back to binary; supports LZ77 compression for R2004+. | `src/encode.c`, `src/encode2.c` |
| **Dynamic API** | Reflection system generated by `gen-dynapi.pl` to access fields by name. | `src/dynapi.c`, `src/gen-dynapi.pl` |
| **Bit Operations** | Low-level primitives for bit-stream manipulation and CRC calculation. | `src/bits.c`, `src/reedsolomon.c` |
| **Format Converters** | Logic for mapping DWG objects to DXF, JSON, GeoJSON, and SVG. | `src/out_dxf.c`, `src/out_json.c`, `src/out_geojson.c` |

Sources: [src/Makefile.am:32-80](), [src/gen-dynapi.pl]()

## Version Support

LibreDWG identifies DWG revisions using internal codes (e.g., `R_2004`, `R_2018`). Version detection is the first step in the decoding process.

```mermaid
graph TD
    subgraph "dwg_read_file"
        detect["Detect Version Header"]
        branch{"Version?"}
    end

    subgraph "Specialized Decoders"
        dec_preR13["decode_preR13 (R2.0-R12)"]
        dec_R13["decode_R13_R2000"]
        dec_R2004["decode_R2004"]
        dec_R2007["decode_R2007 (R2007-R2018)"]
    end

    detect --> branch
    branch -->|"< R13"| dec_preR13
    branch -->|"R13-R2000"| dec_R13
    branch -->|"R2004"| dec_R2004
    branch -->|"R2007+"| dec_R2007
```

Sources: [include/dwg.h:280-340](), [src/decode.c:213-242](), [doc/LibreDWG.texi:119-124]()

## Key Insights

1.  **Bit-Level Precision**: DWG is a bit-oriented format. LibreDWG uses `Bit_Chain` to handle non-byte-aligned data, such as modular integers and bit-flags [src/bits.c]().
2.  **Spec-Driven Code Generation**: Much of the boilerplate for field access and serialization is generated from `.spec` files and `gen-dynapi.pl` [src/gen-dynapi.pl](), [src/Makefile.am:155]().
3.  **Handle Resolution**: Objects in DWG are linked via handles (64-bit identifiers). The library maintains a `Dwg_Object_Ref` system to resolve these pointers after the full file is loaded [include/dwg.h:218-228]().
4.  **Compression and Security**: Modern DWG versions (R2004+) use LZ77 compression and Reed-Solomon error correction, implemented in `encode2.c` and `reedsolomon.c` [NEWS:8-10](), [src/reedsolomon.c]().

Sources: [src/bits.c](), [src/dynapi.c](), [src/decode.c](), [NEWS:8-10]()

---

