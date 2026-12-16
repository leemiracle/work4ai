# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/dynapi.texi](doc/dynapi.texi)
- [include/dwg.h](include/dwg.h)
- [src/bits.c](src/bits.c)
- [src/bits.h](src/bits.h)
- [src/common.c](src/common.c)
- [src/common.h](src/common.h)
- [src/dec_macros.h](src/dec_macros.h)
- [src/decode.c](src/decode.c)
- [src/decode_r2007.c](src/decode_r2007.c)
- [src/dwg.c](src/dwg.c)
- [src/dwg.spec](src/dwg.spec)
- [src/dynapi.c](src/dynapi.c)
- [src/dynapi.h](src/dynapi.h)
- [src/encode.c](src/encode.c)
- [src/free.c](src/free.c)
- [src/gen-dynapi.pl](src/gen-dynapi.pl)
- [src/in_dxf.c](src/in_dxf.c)
- [src/in_dxf.h](src/in_dxf.h)
- [src/print.c](src/print.c)
- [test/unit-testing/dynapi_test.c](test/unit-testing/dynapi_test.c)
- [test/unit-testing/dynapi_test.c.in](test/unit-testing/dynapi_test.c.in)

</details>



This document describes the high-level architecture of LibreDWG and how its major components interact. It provides an overview of the core design, data structures, and processing flows that enable the reading, writing, and manipulation of DWG files.

For details on specific subsystems, see the following child pages:
- [DWG Data Structures](#2.1) — Detail the core data structures like `Dwg_Data`, `Bit_Chain`, and the `BITCODE` type system.
- [Encoding and Decoding](#2.2) — Explain the multi-stage pipeline, compression, and macro-driven serialization.
- [Dynamic API](#2.3) — Describe the metadata-driven field access system.
- [Common Utilities](#2.4) — Document helper functions for logging, version mapping, and safety limits.

## Overview of Core Components

LibreDWG's architecture consists of several interconnected systems. At the center is a set of core data structures representing the DWG file contents, surrounded by encoding/decoding systems, format converters, and user-facing APIs.

### System Interaction Diagram
```mermaid
graph TD
    subgraph "Core_Data_Space"
        DwgData["Dwg_Data Structure"] --- BitOps["Bit_Chain Operations"]
        DwgData --- ObjSystem["Object System"]
    end
    
    subgraph "Processing_Logic"
        Decode["decode.c\ndwg_decode()"] --- DwgData
        Encode["encode.c\ndwg_encode()"] --- DwgData
        DynAPI["dynapi.c\nDynamic API"] --- DwgData
    end
    
    subgraph "IO_Boundary"
        DWG_Files["DWG Binary"] --- Decode
        Encode --- DWG_Files
        FormatConv["Format Importers\nin_dxf.c, in_json.c"] --- DwgData
    end
    
    subgraph "Consumer_Space"
        CLI_Tools["dwgread, dwgwrite"] --- DynAPI
        CLI_Tools --- FormatConv
        Bindings["Python/Perl Bindings"] --- DynAPI
    end
    
    BitOps --- Decode
    BitOps --- Encode
```

Sources: 
- [src/decode.c:110-221]()
- [src/encode.c:125-158]()
- [src/dwg.c:92-131]()

## Core Data Structures

The foundation of LibreDWG is a set of data structures that represent the contents of a DWG file in memory. The library uses a specialized `Bit_Chain` to handle the bit-stream nature of the DWG format.

### Code Entity Relationship Diagram
```mermaid
classDiagram
    class Dwg_Data {
        +Dwg_Header header
        +Dwg_Header_Variables header_vars
        +Dwg_Object* object
        +BITCODE_BL num_objects
        +Dwg_Class* dwg_class
        +Dwg_Object_Ref** object_ref
        +Dwg_Version_Type version
    }
    
    class Dwg_Object {
        +BITCODE_BL index
        +Dwg_Object_Supertype supertype
        +Dwg_Handle handle
        +Dwg_Object_Entity* entity
        +Dwg_Object_Object* object
    }
    
    class Dwg_Object_Ref {
        +Dwg_Handle handleref
        +BITCODE_RLL absolute_ref
        +Dwg_Object* obj
    }
    
    class Bit_Chain {
        +unsigned char* chain
        +size_t size
        +size_t byte
        +unsigned int bit
        +Dwg_Version_Type version
    }
    
    Dwg_Data "1" *-- "*" Dwg_Object : object[]
    Dwg_Object "1" -- "1" Dwg_Object_Ref : refers via
    Dwg_Data "1" -- "*" Dwg_Object_Ref : object_ref[]
    Dwg_Data .. Bit_Chain : processed from
```

For details, see [DWG Data Structures](#2.1).

Sources:
- [include/dwg.h:120-230]()
- [src/decode.c:112-146]()

## Spec-Driven Pipeline

LibreDWG uses a unique "spec-driven" architecture. Instead of writing repetitive code for every entity type (LINE, CIRCLE, TEXT, etc.), the fields are defined in `.spec` files (like `dwg.spec`).

- **Macro Expansion**: Files like `dec_macros.h` and `enc_macros.h` define what happens when a `FIELD_BD` (binary double) or `FIELD_HANDLE` is encountered.
- **Unified Logic**: The same spec file is used to generate the decoder, encoder, and printer, ensuring consistency across the library.

### Example Spec Usage
[src/dwg.spec:29-62]() defines the `TEXT` entity, using `FIELD_2RD` for insertion points and `FIELD_TV` for text values, with version-specific blocks like `PRE (R_13b1)`.

Sources:
- [src/dwg.spec:1-186]()
- [src/dec_macros.h:42-140]()
- [src/enc_macros.h:120-130]()

## Encoding and Decoding

The library provides high-level functions `dwg_decode` and `dwg_encode` which act as dispatchers to version-specific logic.

1. **Detection**: `dwg_decode` reads the first 6 bytes to determine the version (e.g., `AC1015` for R2000). [src/decode.c:174-196]()
2. **Dispatch**: Based on the version, it calls `decode_R13_R2000`, `decode_R2004`, or `decode_R2007`. [src/decode.c:210-221]()
3. **Bit-Level I/O**: Low-level functions in `bits.c` (e.g., `bit_read_B`, `bit_write_BS`) handle the actual bit manipulation. [src/bits.c:163-214]()

For details, see [Encoding and Decoding](#2.2).

Sources:
- [src/decode.c:79-82]()
- [src/bits.c:60-109]()

## Dynamic API (DynAPI)

The Dynamic API allows developers to access DWG fields by string name (e.g., "TEXT.text_value") rather than direct struct access. This is powered by `gen-dynapi.pl`, which parses `dwg.h` to create metadata tables.

- **Metadata**: `Dwg_DYNAPI_field` structs store the name, type, size, and offset of every field. [src/dynapi.c:39-140]()
- **Runtime Access**: Functions like `dwg_dynapi_header_value` allow reading values at runtime. [test/unit-testing/dynapi_test.c:57-70]()

For details, see [Dynamic API](#2.3).

Sources:
- [src/gen-dynapi.pl:1-11]()
- [src/dynapi.c:1-32]()

## Common Utilities

The library includes shared infrastructure for:
- **Logging**: Controlled via `LIBREDWG_TRACE` environment variable. [src/decode.c:154-163]()
- **Memory**: Safe allocation and freeing of complex DWG structures. [src/dwg.c:135-157]()
- **Safety**: Limits like `MAX_NUM` and `MAX_SIZE_T` to prevent DoS from malformed files.

For details, see [Common Utilities](#2.4).

Sources:
- [src/dwg.c:208-230]()
- [src/bits.c:124-158]()

---

# Page: DWG Data Structures

# DWG Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/dynapi.texi](doc/dynapi.texi)
- [include/dwg.h](include/dwg.h)
- [src/common.c](src/common.c)
- [src/common.h](src/common.h)
- [src/common_entity_data.spec](src/common_entity_data.spec)
- [src/common_entity_handle_data.spec](src/common_entity_handle_data.spec)
- [src/common_object_handle_data.spec](src/common_object_handle_data.spec)
- [src/dwg.spec](src/dwg.spec)
- [src/dynapi.c](src/dynapi.c)
- [src/dynapi.h](src/dynapi.h)
- [src/gen-dynapi.pl](src/gen-dynapi.pl)
- [test/unit-testing/dynapi_test.c](test/unit-testing/dynapi_test.c)
- [test/unit-testing/dynapi_test.c.in](test/unit-testing/dynapi_test.c.in)

</details>



This document details the core data structures used by LibreDWG to represent DWG files in memory. It describes the internal memory representation of DWG files, the relationships between different structure types, and the mechanisms for accessing DWG data.

## Core Data Structure Hierarchy

LibreDWG organizes DWG data in a hierarchical structure, with `Dwg_Data` as the root container that holds all objects and metadata from a DWG file.

```mermaid
classDiagram
    class Dwg_Data {
        +Dwg_Header header
        +Dwg_Object* object
        +BITCODE_BL num_objects
        +Dwg_Object_Ref* object_ref
        +BITCODE_BL num_object_refs
        +Dwg_Header_Variables header_vars
        +Dwg_Chain* chains
        +Dwg_Version_Type version
    }

    class Dwg_Object {
        +Dwg_Data* parent
        +void* tio
        +Dwg_Handle handle
        +unsigned int index
        +int type
        +int fixedtype
        +Dwg_Object_Supertype supertype
    }

    class Dwg_Supertype {
        <<enumeration>>
        DWG_SUPERTYPE_ENTITY
        DWG_SUPERTYPE_OBJECT
    }

    class tio {
        <<union>>
        +Dwg_Entity_ENTITY* entity
        +Dwg_Object_OBJECT* object
    }

    class Dwg_Object_Ref {
        +Dwg_Handle handleref
        +BITCODE_BL absolute_ref
        +Dwg_Object* obj
    }

    class Dwg_Handle {
        +BITCODE_RC code
        +BITCODE_RC size
        +BITCODE_BL value
    }

    Dwg_Data "1" o-- "*" Dwg_Object : contains
    Dwg_Data "1" o-- "*" Dwg_Object_Ref : contains
    Dwg_Object "1" -- "1" tio : has
    Dwg_Object -- Dwg_Supertype : has
    Dwg_Object "1" -- "1" Dwg_Handle : has
    Dwg_Object_Ref -- Dwg_Handle : has
    Dwg_Object_Ref -- Dwg_Object : refers to
```

Sources: [include/dwg.h:233-264](), [include/dwg.h:367-403]()

## Entity and Object Types

DWG files contain two main supertypes: entities (graphical elements) and objects (non-graphical data). Each supertype has numerous specific types.

```mermaid
graph TD
    DWG_OBJECT["Dwg_Object"] --> DWG_SUPERTYPE_ENTITY["DWG_SUPERTYPE_ENTITY"]
    DWG_OBJECT --> DWG_SUPERTYPE_OBJECT["DWG_SUPERTYPE_OBJECT"]
    
    DWG_SUPERTYPE_ENTITY --> ENTITY_TYPES["Entity Types (0-499)"]
    DWG_SUPERTYPE_OBJECT --> OBJECT_TYPES["Object Types (500+)"]
    
    ENTITY_TYPES --> TEXT["DWG_TYPE_TEXT (0x01)"]
    ENTITY_TYPES --> LINE["DWG_TYPE_LINE (0x13)"]
    ENTITY_TYPES --> CIRCLE["DWG_TYPE_CIRCLE (0x12)"]
    ENTITY_TYPES --> ARC["DWG_TYPE_ARC (0x11)"]
    ENTITY_TYPES --> POLYLINE_2D["DWG_TYPE_POLYLINE_2D (0x0f)"]
    
    OBJECT_TYPES --> BLOCK_HEADER["DWG_TYPE_BLOCK_HEADER (0x31)"]
    OBJECT_TYPES --> LAYER["DWG_TYPE_LAYER (0x33)"]
    OBJECT_TYPES --> STYLE["DWG_TYPE_STYLE (0x35)"]
    OBJECT_TYPES --> DICTIONARY["DWG_TYPE_DICTIONARY (0x2a)"]
```

Sources: [include/dwg.h:367-403](), [include/dwg.h:375-715]()

## BITCODE Type System

LibreDWG uses a set of standardized binary data types to represent DWG data. These are prefixed with `BITCODE_` and are used by the decoding/encoding macros.

| Type | Description | C Typedef | DWG Meaning |
|------|-------------|-----------|-------------|
| `BITCODE_RC` | 8-bit unsigned | `unsigned char` | Raw char |
| `BITCODE_B` | Bit/Boolean | `unsigned char` | Single bit |
| `BITCODE_BS` | Bitshort | `uint16_t` | 16-bit short |
| `BITCODE_BL` | Bitlong | `uint32_t` | 32-bit long |
| `BITCODE_BD` | Bitdouble | `double` | 64-bit double |
| `BITCODE_TV` | Text string | `char*` | Text value |
| `BITCODE_H` | Handle | `Dwg_Object_Ref*` | Handle reference |
| `BITCODE_2RD` | 2 doubles | `double[2]` | 2D point |
| `BITCODE_3BD` | 3 doubles | `double[3]` | 3D point |
| `BITCODE_CMC` | Color | `Dwg_Color` | Compressed Color |

Sources: [include/dwg.h:92-231]()

## Object Handles and References

DWG files use a handle system to create references between objects. A handle is a unique identifier. LibreDWG uses `Dwg_Object_Ref` to link these identifiers to memory pointers.

```mermaid
graph TD
    subgraph "Code Entity Space"
        REF["Dwg_Object_Ref"]
        HDL["Dwg_Handle"]
        OBJ["Dwg_Object"]
    end

    REF -->|"handleref"| HDL
    REF -->|"obj"| OBJ
    OBJ -->|"handle"| HDL
    
    HDL -->|"value"| BITCODE_RL["BITCODE_RL (Identifier)"]
    HDL -->|"size"| BITCODE_RC["BITCODE_RC (Byte count)"]
```

Sources: [include/dwg.h:233-264]()

## Dynamic API Field System

The Dynamic API (DynAPI) allows access to DWG data without compile-time knowledge of the specific structure. This is driven by metadata tables generated by `gen-dynapi.pl`.

```mermaid
classDiagram
    class Dwg_DYNAPI_field {
        +const char* name
        +const char* type
        +unsigned short size
        +unsigned short offset
        +unsigned short is_indirect
        +unsigned short is_malloc
        +unsigned short is_string
        +short dxf
    }

    Dwg_DYNAPI_field <.. dwg_dynapi_entity_value : uses
    Dwg_DYNAPI_field <.. dwg_dynapi_header_value : uses
```

The `Dwg_DYNAPI_field` structure describes fields with:
- `name`: The string name used for lookups.
- `type`: The BITCODE type (e.g., "BS", "BD").
- `offset`: Calculated via the `OFF` (offsetof) macro.
- `dxf`: The associated DXF group code.

Sources: [src/dynapi.h:43-56](), [src/dynapi.c:39-140](), [src/gen-dynapi.pl:1-15]()

## Common Entity Structure

Every entity shares a set of common fields defined in the `.spec` files. These include metadata like layer, color, and linetype.

```mermaid
graph TD
    CE["Common Entity Data"] -->|"layer"| BITCODE_H["BITCODE_H (Handle)"]
    CE -->|"color"| BITCODE_CMC["BITCODE_CMC"]
    CE -->|"ltype"| LTYPE_REF["Linetype Handle"]
    
    subgraph "Handle Data (src/common_entity_handle_data.spec)"
        OWNER["ownerhandle (330)"]
        REACTORS["reactors (H*)"]
        XDIC["xdicobjhandle (3)"]
    end
```

Sources: [src/common_entity_data.spec:22-101](), [src/common_entity_handle_data.spec:25-54]()

## DWG Header Variables

Header variables define global drawing settings (e.g., `INSBASE`, `EXTMIN`). They are stored in `struct _dwg_header_variables`.

| Variable | Type | DXF Code | Purpose |
|----------|------|----------|---------|
| `ACADMAINTVER` | `RC` | 90 | Maintenance version |
| `ANGBASE` | `BD` | 50 | Angle 0 direction |
| `CLAYER` | `H` | 8 | Current layer handle |
| `HANDSEED` | `H` | 5 | Next available handle |
| `DWGCODEPAGE` | `TV` | 3 | Drawing codepage |

Sources: [src/dynapi.c:39-140](), [doc/dynapi.texi:14-307]()

## Memory Management and Bit_Chain

The `Bit_Chain` structure provides bit-level access to the DWG file buffer. It tracks the current byte and bit position during decoding.

- `chain`: Pointer to the raw byte buffer.
- `size`: Total size of the buffer.
- `byte`: Current byte index.
- `bit`: Current bit index (0-7).

Key functions like `bit_read_BS` and `bit_write_RS` operate on this structure to extract or inject data according to the BITCODE rules.

Sources: [include/dwg.h:233-264](), [src/dynapi.c:31]()

## Version Support

LibreDWG uses the `dwg_versions` table to map DWG header strings (e.g., "AC1015") to internal version enums.

- `R_13`: AutoCAD Release 13 (AC1012)
- `R_2000`: AutoCAD Release 2000 (AC1015)
- `R_2018`: AutoCAD Release 2018 (AC1032)

Sources: [src/common.c:35-95]()

---

# Page: Encoding and Decoding

# Encoding and Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bits.c](src/bits.c)
- [src/bits.h](src/bits.h)
- [src/dec_macros.h](src/dec_macros.h)
- [src/decode.c](src/decode.c)
- [src/decode.h](src/decode.h)
- [src/decode_r11.c](src/decode_r11.c)
- [src/decode_r2007.c](src/decode_r2007.c)
- [src/dwg.c](src/dwg.c)
- [src/dwg2.spec](src/dwg2.spec)
- [src/dwg_spec_shared.h](src/dwg_spec_shared.h)
- [src/enc_macros.h](src/enc_macros.h)
- [src/encode.c](src/encode.c)
- [src/encode.h](src/encode.h)
- [src/free.c](src/free.c)
- [src/hash.c](src/hash.c)
- [src/hash.h](src/hash.h)
- [src/in_dxf.c](src/in_dxf.c)
- [src/in_dxf.h](src/in_dxf.h)
- [src/print.c](src/print.c)
- [src/reedsolomon.c](src/reedsolomon.c)
- [src/reedsolomon.h](src/reedsolomon.h)

</details>



This page describes the encoding and decoding system in LibreDWG, which is responsible for reading (decoding) DWG files into in-memory structures and writing (encoding) those structures back to DWG files. The system handles bit-level operations, version-specific file layouts, compression, and error correction.

## Overview of Encoding and Decoding

The encoding and decoding system converts between binary DWG file data and the in-memory `Dwg_Data` structure. This conversion must handle complex bit-level operations, different DWG versions, compression, and data validation.

```mermaid
graph TD
    subgraph "File Input/Output"
        DWG_FILE["DWG Binary File"]
        DXF_FILE["DXF ASCII/Binary"]
    end

    subgraph "Decoding Pipeline"
        dwg_decode["dwg_decode()"]
        decode_R11["decode_preR13()"]
        decode_R13["decode_R13_R2000()"]
        decode_R2004["decode_R2004()"]
        decode_R2007["decode_R2007()"]
    end

    subgraph "Encoding Pipeline"
        dwg_encode["dwg_encode()"]
        encode_R11["encode_preR13()"]
        encode_R13["encode_R13_R2000()"]
        encode_R2004["encode_R2004()"]
        encode_R2007["encode_R2007()"]
    end

    subgraph "Memory Space"
        Dwg_Data["Dwg_Data Struct"]
        Bit_Chain["Bit_Chain (Buffer)"]
    end

    DWG_FILE -->|"dat_read_file()"| Bit_Chain
    Bit_Chain --> dwg_decode
    dwg_decode --> decode_R11 & decode_R13 & decode_R2004 & decode_R2007
    decode_R11 & decode_R13 & decode_R2004 & decode_R2007 --> Dwg_Data

    Dwg_Data --> dwg_encode
    dwg_encode --> encode_R11 & encode_R13 & encode_R2004 & encode_R2007
    encode_R11 & encode_R13 & encode_R2004 & encode_R2007 --> Bit_Chain
    Bit_Chain -->|"dwg_write_file()"| DWG_FILE
```
Sources: [src/decode.c:110-247](), [src/dwg.c:92-131](), [src/encode.c:489-519]()

## Bit-Level Operations via Bit_Chain

The `Bit_Chain` structure is the foundation for all binary data operations, enabling precise bit-level reading and writing. It tracks the current position at the bit level and provides methods for manipulating the binary stream.

### Bit_Chain Structure
The `Bit_Chain` struct manages the raw buffer (`chain`), the current `byte` and `bit` offsets, and versioning information used to decide which logic to apply during serialization.

| Field | Type | Description |
| :--- | :--- | :--- |
| `chain` | `unsigned char*` | Pointer to the raw binary data buffer. |
| `size` | `size_t` | Total size of the buffer in bytes. |
| `byte` | `size_t` | Current byte offset. |
| `bit` | `unsigned char` | Current bit offset (0-7). |
| `version` | `Dwg_Version_Type` | Target DWG version for encoding. |
| `from_version` | `Dwg_Version_Type` | Source DWG version detected during decoding. |

Sources: [src/bits.h:69-81]()

### Core Bit Functions
LibreDWG uses specialized functions to read and write "Bitcodes"—variable-length or fixed-length fields defined by the DWG specification.

*   **`bit_read_B` / `bit_write_B`**: Reads/writes a single bit. [src/bits.c:162-190]()
*   **`bit_read_BS` / `bit_write_BS`**: "BitShort" - a compacted 16-bit integer. [src/bits.c:330-384]()
*   **`bit_read_BL` / `bit_write_BL`**: "BitLong" - a compacted 32-bit integer. [src/bits.c:407-478]()
*   **`bit_read_BD` / `bit_write_BD`**: "BitDouble" - a compacted 64-bit floating point. [src/bits.c:637-703]()
*   **`bit_advance_position`**: Moves the pointer by a relative number of bits, handling byte-boundary overflows. [src/bits.c:60-86]()

## The Decoding Pipeline

Decoding is a multi-stage process that varies significantly depending on the DWG version detected via the file magic string (e.g., "AC1015" for R2000).

### Stage 1: Version Detection
The `dwg_decode` function reads the first 11 bytes to determine the version using `dwg_version_hdr_type`. [src/decode.c:110-196]()

### Stage 2: Section Processing
Depending on the version, the decoder branches:
*   **Pre-R13**: Uses `decode_preR13` to read fixed-length header variables and entity streams. [src/decode_r11.c:75-82]()
*   **R13-R2000**: Uses `decode_R13_R2000` to process the modular section structure. [src/decode.c:297-327]()
*   **R2004/R2007+**: These versions introduce modular "Pages" and "Sections" that are often compressed. [src/decode_r2007.c:599-742]()

### Stage 3: Object and Handle Resolution
After the raw bits are read into structures, the decoder must resolve `Dwg_Object_Ref` pointers. Handles (unique IDs) are read as `BITCODE_H` and then mapped to memory addresses in the `dwg->object_map` hash table. [src/decode.c:125-138]()

Sources: [src/decode.c:110-247](), [src/decode_r11.c:88-106](), [src/decode_r2007.c:599-742]()

## R2007+ Compression and Error Correction

Starting with R2007 (AC1021), DWG files utilize a complex container format involving Reed-Solomon error correction and a custom Lempel-Ziv-like compression.

### Reed-Solomon Decoding
Data is stored in blocks (typically 255 bytes). The `decode_rs` function applies the Reed-Solomon algorithm to correct potential bit-flips in the stream.
Sources: [src/decode_r2007.c:1444-1446](), [src/reedsolomon.c:41-76]()

### R2007 Decompression
The `decompress_r2007` function implements the specific decompression logic for AC1021+ data sections. It uses opcodes to determine whether to copy literal bytes or repeat previous sequences (offset/length pairs).
Sources: [src/decode_r2007.c:1470-1634]()

```mermaid
flowchart TD
    subgraph "R2007+ Decoding Flow"
        ReadPage["read_pages_map()"]
        ReadSection["read_sections_map()"]
        RS["decode_rs()"]
        Decompress["decompress_r2007()"]
        BitChain["New Bit_Chain"]
    end

    ReadPage -->|"Locate data pages"| ReadSection
    ReadSection -->|"Extract encoded block"| RS
    RS -->|"Corrected block"| Decompress
    Decompress -->|"Raw DWG bits"| BitChain
```
Sources: [src/decode_r2007.c:99-150]()

## Macro-Driven Serialization System

LibreDWG uses a heavy macro-based system to keep the encoding, decoding, and printing logic synchronized. These macros are defined in `dec_macros.h` and `enc_macros.h` and are applied to `.spec` files.

### The `FIELD` Macro
The `FIELD` macro (and its variants like `FIELD_BS`, `FIELD_RD`) expands differently depending on the `ACTION` defined before including a spec file.

*   **In `decode.c`**: `ACTION` is `decode`. `FIELD(name, type)` calls `bit_read_type(dat)`. [src/dec_macros.h:110-114]()
*   **In `encode.c`**: `ACTION` is `encode`. `FIELD(name, type)` calls `bit_write_type(dat, value)`. [src/enc_macros.h:200-210]()
*   **In `print.c`**: `ACTION` is `print`. `FIELD(name, type)` calls `LOG_TRACE` to output the value to logs. [src/print.c:46-51]()
*   **In `free.c`**: `ACTION` is `free`. `FIELD(name, type)` handles memory deallocation for variable-length fields like strings (`TV`). [src/free.c:84-88]()

### Spec-Driven Logic
By wrapping entity definitions in these macros within `.spec` files (e.g., `header_variables.spec`), the developer ensures that adding a new field automatically updates the decoder, encoder, and utility functions.

```mermaid
classDiagram
    class SpecSystem {
        <<Interface>>
        +FIELD(name, type)
        +SUB_FIELD(obj, name, type)
        +FIELD_HANDLE(name, code)
    }
    class Decoder {
        +ACTION = decode
        +bit_read_BS()
    }
    class Encoder {
        +ACTION = encode
        +bit_write_BS()
    }
    class Printer {
        +ACTION = print
        +LOG_TRACE()
    }

    SpecSystem <|-- Decoder : implements via dec_macros.h
    SpecSystem <|-- Encoder : implements via enc_macros.h
    SpecSystem <|-- Printer : implements via print.c
```
Sources: [src/dec_macros.h:41-43](), [src/enc_macros.h:118-123](), [src/print.c:42-44](), [src/free.c:50-55]()

## DXF Importer

The DXF importer (`in_dxf.c`) uses a different approach. It parses "Pairs" (group code and value) and uses the `DynAPI` to set values on `Dwg_Data` structures.

*   **`dxf_read_pair`**: Reads a single group code and its associated value from the stream.
*   **`EXPECT_DXF`**: A macro used to validate that the incoming group code matches the expected structure of the entity being parsed. [src/in_dxf.c:91-97]()
*   **`dwg_dynapi_entity_set_value`**: Used to map DXF values to the internal C structures without hardcoding every field offset. [src/in_dxf.c:101-104]()

Sources: [src/in_dxf.c:91-145](), [src/in_dxf.h:56-73]()

---

# Page: Dynamic API

# Dynamic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/dwg.i](bindings/dwg.i)
- [doc/dynapi.texi](doc/dynapi.texi)
- [include/dwg.h](include/dwg.h)
- [include/dwg_api.h](include/dwg_api.h)
- [src/classes.c](src/classes.c)
- [src/classes.inc](src/classes.inc)
- [src/dwg.spec](src/dwg.spec)
- [src/dwg_api.c](src/dwg_api.c)
- [src/dynapi.c](src/dynapi.c)
- [src/dynapi.h](src/dynapi.h)
- [src/gen-dynapi.pl](src/gen-dynapi.pl)
- [src/objects.inc](src/objects.inc)
- [test/unit-testing/Makefile.am](test/unit-testing/Makefile.am)
- [test/unit-testing/dynapi_test.c](test/unit-testing/dynapi_test.c)
- [test/unit-testing/dynapi_test.c.in](test/unit-testing/dynapi_test.c.in)

</details>



The Dynamic API (DynAPI) in LibreDWG provides a flexible mechanism to access DWG object fields and properties by name at runtime, rather than using fixed struct member access. This capability is essential for implementing format converters (like DXF and JSON import/export), creating language bindings, and developing tools that need to work with various DWG versions without compile-time knowledge of their specific structures.

## Overview

The DynAPI creates a mapping between field names (as strings) and their actual memory locations within DWG data structures. This mapping consists of arrays of field descriptors (`Dwg_DYNAPI_field`) that are auto-generated from the DWG structures, providing a way to access any field by name without hard-coding the access path.

### Natural Language to Code Entity Space: Field Mapping
The following diagram illustrates how a field name in "Natural Language Space" (e.g., a user requesting "rotation") is mapped to the "Code Entity Space" within the library.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        input["String: 'rotation'"]
    end
    
    subgraph "Code Entity Space"
        lookup["dwg_dynapi_entity_field()"]
        table["_dwg_entity_TEXT_fields[]"]
        field["Dwg_DYNAPI_field"]
        struct["Dwg_Entity_TEXT"]
    end
    
    input --> lookup
    lookup --> table
    table --> field
    field -- "offset: 88" --> struct
```
Sources: [src/dynapi.c:16-19](), [src/dwg_api.c:142-166](), [include/dwg_api.h:128-132]()

## Core Components

### Field Descriptor Structure
The core of the Dynamic API is the `Dwg_DYNAPI_field` structure, defined in `include/dwg_api.h`. It describes the metadata for each field in a DWG entity or object.

```mermaid
classDiagram
    class Dwg_DYNAPI_field {
        +const char* name
        +const char* type
        +unsigned short size
        +unsigned short offset
        +unsigned short is_indirect
        +unsigned short is_malloc
        +unsigned short is_string
        +short dxf
    }
```
Sources: [include/dwg_api.h:90-103](), [bindings/dwg.i:40-50]()

| Member | Description |
| :--- | :--- |
| `name` | The field name (e.g., "ins_pt", "height", "text_value"). [include/dwg_api.h:92]() |
| `type` | The BITCODE type as a string (e.g., "BS", "BD", "TV"). [include/dwg_api.h:93]() |
| `size` | Size of the field in bytes (e.g., 2 for `BITCODE_BS`). [include/dwg_api.h:94]() |
| `offset` | Memory offset within the structure, typically calculated via `OFF()`. [src/dynapi.c:40-43]() |
| `is_indirect` | Flag for pointers or references (H, CMC, 3BD). [include/dwg_api.h:97]() |
| `is_malloc` | Flag for dynamically allocated strings or arrays. [include/dwg_api.h:98]() |
| `dxf` | The corresponding DXF group code. [include/dwg_api.h:102]() |

### Metadata Tables
The library contains massive static arrays for every object type. For example, `_dwg_header_variables_fields` contains the metadata for all global header variables.

Sources: [src/dynapi.c:39-140](), [src/dynapi.c:2894]()

## Data Flow and Implementation

### Code Generation (`gen-dynapi.pl`)
The DynAPI is not written by hand. The Perl script `src/gen-dynapi.pl` parses `include/dwg.h` using `Convert::Binary::C` to extract structure offsets and types.

```mermaid
flowchart LR
    dwgh["include/dwg.h"] -- "Parses structs" --> gen["src/gen-dynapi.pl"]
    gen -- "Generates" --> dynapi_c["src/dynapi.c"]
    gen -- "Generates" --> test_c["test/unit-testing/dynapi_test.c"]
    gen -- "Generates" --> texi["doc/dynapi.texi"]
```
Sources: [src/gen-dynapi.pl:1-10](), [src/gen-dynapi.pl:94-97](), [doc/dynapi.texi:1-2]()

### Field Access Logic
When an application calls a function like `dwg_dynapi_entity_value`, the library performs a lookup.

1.  **Lookup**: It searches for the `Dwg_DYNAPI_field` array associated with the `dxfname` (e.g., "TEXT"). [src/dwg_api.c:128-132]()
2.  **Match**: It iterates through the array to find a `name` matching the requested `fieldname`. [src/dynapi.c:4068-4088]()
3.  **Address Calculation**: It adds the `offset` from the field descriptor to the base pointer of the object. [src/dynapi.c:4080]()
4.  **Type Conversion**: It handles BITCODE-specific logic, such as converting `T` or `TU` strings to UTF-8 if requested via `dwg_dynapi_entity_utf8text`. [include/dwg_api.h:163-172]()

Sources: [src/dwg_api.c:142-183](), [include/dwg_api.h:128-132]()

## Key Functions

| Function | Purpose |
| :--- | :--- |
| `dwg_dynapi_header_value` | Retrieves a value from the `dwg->header_vars` structure. [include/dwg_api.h:117-121]() |
| `dwg_dynapi_entity_value` | Retrieves a value from a specific entity (e.g., `Dwg_Entity_LINE`). [include/dwg_api.h:128-132]() |
| `dwg_dynapi_entity_set_value` | Updates a field value by name. [include/dwg_api.h:178-182]() |
| `dwg_dynapi_subclass_value` | Accesses fields within specific subclasses (e.g., `AcDbText`). [include/dwg_api.h:148-153]() |
| `dwg_dynapi_entity_fields` | Returns the entire metadata table for a given entity type. [include/dwg_api.h:203-204]() |

## System Integration: The "Bridge" Diagram
This diagram shows how the Dynamic API bridges high-level bindings to the low-level DWG specifications.

```mermaid
flowchart TD
    subgraph "High-Level API"
        python["Python/Perl Bindings (dwg.i)"]
        json["JSON Importer/Exporter"]
    end
    
    subgraph "Dynamic API Layer"
        api_funcs["dwg_dynapi_entity_value()"]
        tables["Dwg_DYNAPI_field Tables"]
    end
    
    subgraph "DWG Core"
        spec["dwg.spec / include/dwg.h"]
        data["Dwg_Object Structures"]
    end
    
    python -- "Calls" --> api_funcs
    json -- "Calls" --> api_funcs
    api_funcs -- "Reads Metadata" --> tables
    tables -- "Generated from" --> spec
    api_funcs -- "Accesses" --> data
```
Sources: [bindings/dwg.i:51-122](), [src/gen-dynapi.pl:4-9](), [src/dwg_api.c:142-183]()

## Testing and Validation
The DynAPI is validated through generated unit tests in `test/unit-testing/dynapi_test.c`. These tests compare the results of direct struct access against the values returned by the DynAPI for every field in the library.

Sources: [test/unit-testing/dynapi_test.c:13-15](), [test/unit-testing/dynapi_test.c:43-52](), [test/unit-testing/dynapi_test.c:110-126]()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codepages.c](src/codepages.c)
- [src/codepages.h](src/codepages.h)
- [src/codepages/CP864.h](src/codepages/CP864.h)
- [src/codepages/CP932.h](src/codepages/CP932.h)
- [src/codepages/JOHAB.h](src/codepages/JOHAB.h)
- [src/codepages/Makefile.am](src/codepages/Makefile.am)
- [src/codepages/txt2h.pl](src/codepages/txt2h.pl)
- [src/common.c](src/common.c)
- [src/common.h](src/common.h)
- [src/logging.h](src/logging.h)

</details>



This page documents the common utilities, macros, and helper functions used throughout the LibreDWG library. These utilities form the foundation for low-level operations that enable reading, writing, and manipulating DWG files, including version mapping, sentinel management, endianness handling, logging levels, codepage support, and DoS safety limits.

## Version Mapping and Sentinels

LibreDWG maintains a comprehensive mapping of DWG versions and internal sentinels used to identify section boundaries in binary streams.

### DWG Version Table
The library defines a static array `dwg_versions` that maps internal version constants (e.g., `R_2000`) to their header strings (`AC1015`), descriptions, and maintenance release numbers.

[src/common.c:35-95]()

### Sentinel Management
Sentinels are 16-byte arrays used in the DWG format to mark the beginning and end of specific data sections (e.g., header, classes, or summary info). The function `dwg_sentinel` retrieves these byte patterns based on the `Dwg_Sentinel` ID.

[src/common.c:97-133]()

```mermaid
graph TD
    subgraph "Version and Sentinel Entities"
        V_STRUCT["dwg_versions[]"]
        S_FUNC["dwg_sentinel()"]
        V_ENUM["Dwg_Version_Type"]
        S_ENUM["Dwg_Sentinel"]
    end

    V_ENUM -->|index| V_STRUCT
    S_ENUM -->|id| S_FUNC
    S_FUNC -->|returns| BYTES["16-byte array"]
    V_STRUCT -->|contains| HDR["Header (e.g. AC1015)"]
```
Sources: [src/common.c:35-133]()

## Endianness and Byte Swapping

To ensure portability across different CPU architectures, LibreDWG provides macros for converting between Little-Endian (the native DWG format) and Host byte order.

### Implementation Details
- **Detection**: The library uses `WORDS_BIGENDIAN` and headers like `<endian.h>` or `<sys/endian.h>` to detect the host architecture. [src/common.h:82-92]()
- **Conversion Macros**:
    - `le16toh(x)`, `le32toh(x)`, `le64toh(x)`: Little-Endian to Host.
    - `htole16(x)`, `htole32(x)`, `htole64(x)`: Host to Little-Endian.
    - `be64toh(x)`, `htobe64(x)`: Big-Endian conversions.
- **Fallback**: On platforms without native byte-swap headers, the library defines `bswap_constant_16/32/64` macros. [src/common.h:207-213]()

Sources: [src/common.h:82-213]()

## DoS Safety Limits

To prevent Denial of Service (DoS) attacks via malformed files (e.g., allocation of massive arrays), LibreDWG enforces hard limits on vector sizes and memory allocations.

- `MAX_NUM`: Limits the number of vector elements to `0xFFFE`. [src/common.h:60-60]()
- `MAX_SIZE_T`: Limits string and general buffer sizes to `0xFFFE`. [src/common.h:63-63]()
- `MAX_SIZE_BUF`: A high-level safety cap for buffer allocations, adjusted if AddressSanitizer (ASAN) is present. [src/common.h:65-73]()

Sources: [src/common.h:58-73]()

## Logging and Debugging

The logging system uses a global `loglevel` to filter messages at runtime. Macros wrap the `logger` function to reduce overhead and allow for compile-time stripping during fuzzing.

### Log Levels
| Level | Constant | Purpose |
|-------|----------|---------|
| 0 | `DWG_LOGLEVEL_NONE` | No output |
| 1 | `DWG_LOGLEVEL_ERROR` | Errors and warnings only |
| 2 | `DWG_LOGLEVEL_INFO` | General info and object names |
| 3 | `DWG_LOGLEVEL_TRACE` | Field-level parsing details |
| 4 | `DWG_LOGLEVEL_HANDLE` | Handle and reference tracking |
| 5 | `DWG_LOGLEVEL_INSANE` | Full vector/string content dumps |

[src/logging.h:42-49]()

### Logging Macros
The library provides `LOG_INFO`, `LOG_TRACE`, `LOG_HANDLE`, and `LOG_INSANE`. During AFL fuzzing, these are redefined as empty blocks to maximize performance. [src/logging.h:81-102]()

Sources: [src/logging.h:42-102]()

## Codepage and Encoding Support

LibreDWG supports a wide array of codepages for pre-R2007 files where text is not stored as UTF-16.

### Data Flow for Text Conversion
1. **Lookup**: The `Dwg_Codepage` enum maps directly to the `dwg->header.codepage` value. [src/codepages.h:35-83]()
2. **Translation Tables**: The library includes generated headers (e.g., `CP932.h`, `JOHAB.h`) containing mapping tables from codepage bytes to Unicode. [src/codepages.c:38-79]()
3. **Utility Functions**:
    - `dwg_codepage_isasian(cp)`: Identifies double-byte encodings (e.g., Shift-JIS, Big5). [src/codepages.h:106-106]()
    - `dwg_codepage_uc(cp, c)`: Converts a single byte to a Unicode codepoint. [src/codepages.h:93-93]()
    - `dwg_codepage_is_twobyte(cp, c)`: Checks if a byte starts a two-byte sequence. [src/codepages.h:107-108]()

```mermaid
flowchart LR
    subgraph "Text Conversion Pipeline"
        RAW["Raw Bytes (BITCODE_T)"] -->|Dwg_Codepage| TBL["cp_fntbl[]"]
        TBL -->|Lookup| UC["Unicode Codepoint"]
        UC -->|bit_convert_TU| UTF8["UTF-8 Output"]
    end
    
    subgraph "Generated Tables"
        PERL["txt2h.pl"] -->|processes| TXT["Unicode.org .TXT"]
        TXT -->|generates| H_FILES["CP*.h / ISO*.h"]
    end
```
Sources: [src/codepages.c:80-125](), [src/codepages.h:35-116](), [src/codepages/txt2h.pl:1-30]()

## Memory Management Utilities

LibreDWG includes utilities to ensure safe handling of dynamic memory, particularly when dealing with the nested structures of DWG objects.

- **Allocation Limits**: Checks against `MAX_SIZE_BUF` before calling allocation routines. [src/common.h:65-73]()
- **Overflow Detection**: Macros like `CHK_OVERFLOW` (defined in `spec.h`) are used during bit-stream reading to ensure the `Bit_Chain` does not read past its `size`. [src/spec.h:65-103]()

Sources: [src/common.h:58-73](), [src/spec.h:65-103]()

---

# Page: File Format Support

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

# Page: DWG Format

# DWG Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/2ndheader.spec](src/2ndheader.spec)
- [src/acds.spec](src/acds.spec)
- [src/appinfo.spec](src/appinfo.spec)
- [src/auxheader.spec](src/auxheader.spec)
- [src/bits.c](src/bits.c)
- [src/bits.h](src/bits.h)
- [src/dec_macros.h](src/dec_macros.h)
- [src/decode.c](src/decode.c)
- [src/decode_r2007.c](src/decode_r2007.c)
- [src/dwg.c](src/dwg.c)
- [src/encode.c](src/encode.c)
- [src/free.c](src/free.c)
- [src/header.spec](src/header.spec)
- [src/header_variables.spec](src/header_variables.spec)
- [src/header_variables_dxf.spec](src/header_variables_dxf.spec)
- [src/header_variables_r11.spec](src/header_variables_r11.spec)
- [src/in_dxf.c](src/in_dxf.c)
- [src/in_dxf.h](src/in_dxf.h)
- [src/objfreespace.spec](src/objfreespace.spec)
- [src/print.c](src/print.c)
- [src/r2004_file_header.spec](src/r2004_file_header.spec)
- [src/security.spec](src/security.spec)
- [src/summaryinfo.spec](src/summaryinfo.spec)
- [src/template.spec](src/template.spec)

</details>



This document describes the DWG binary file format as handled by LibreDWG. It details version-specific section layouts, the object map, handle resolution, and the spec-driven architecture used to decode and encode the format.

## 1. Overview of the DWG Format

The DWG format is a proprietary binary format that has evolved through several distinct structural paradigms. LibreDWG categorizes these into major version groups that dictate the decoding strategy.

### DWG Structural Hierarchy

```mermaid
graph TD
    subgraph "File Layout"
        A["DWG File"] --> B["Header Section"]
        A --> C["Classes Section"]
        A --> D["Object Map (Handles)"]
        A --> E["Objects Section"]
        A --> F["Metadata Sections"]
    end
    
    subgraph "Code Entities"
        B -- "dwg->header" --> B1["header.spec"]
        C -- "dwg->dwg_class" --> C1["Dwg_Class"]
        D -- "dwg->object_map" --> D1["hash_t"]
        E -- "dwg->object" --> E1["Dwg_Object"]
        F -- "dwg->summaryinfo" --> F1["summaryinfo.spec"]
    end
```
Sources:
- [src/decode.c:110-147]()
- [include/dwg.h:278-340]()

## 2. Version-Specific Section Layouts

The `dwg_decode` function in `src/decode.c` acts as the primary dispatcher, identifying the version via the magic string and routing to the appropriate sub-decoder.

| Version Range | Decoder Function | Key Characteristics |
|:---|:---|:---|
| Pre-R13 | `decode_preR13` | Fixed structures, no object map, simple handle offsets. |
| R13 - R2000 | `decode_R13_R2000` | Introduction of sections, bit-packed object streams. |
| R2004 - R2006 | `decode_R2004` | 18-bit modular compression, Reed-Solomon error correction. |
| R2007 - R2024 | `decode_R2007` | Unicode (UTF-16) strings, advanced compression, page-based mapping. |

### Decoding Data Flow

```mermaid
flowchart TD
    START["dwg_decode"] --> MAGIC["dwg_version_hdr_type (magic)"]
    MAGIC -- "AC1009" --> R11["decode_preR13"]
    MAGIC -- "AC1015" --> R2000["decode_R13_R2000"]
    MAGIC -- "AC1018" --> R2004["decode_R2004"]
    MAGIC -- "AC1021+" --> R2007["decode_R2007"]

    subgraph "R2007 Pipeline"
        R2007 --> RS["rs_decode_block (Reed-Solomon)"]
        RS --> COMP["decompress_r2007"]
        COMP --> SEC["read_data_section"]
    end
```
Sources:
- [src/decode.c:177-222]()
- [src/decode_r2007.c:144-149]()

## 3. The Object Map and Handle Resolution

Handles are the unique identifiers (UIDs) for objects in a DWG. In memory, these are represented by `Dwg_Object_Ref` and resolved via a hash map.

### Handle Resolution Logic
1. **Decoding**: As objects are read, their file offsets and handles are stored in `dwg->object_map` (a hash table).
2. **Referencing**: Fields of type `HANDLE` (e.g., `CLAYER`) store a `Dwg_Object_Ref`.
3. **Linking**: After the initial pass, `dwg_resolve_objectrefs` iterates through all objects, looking up the `absref` (absolute handle) in the hash map to link the pointer to the actual `Dwg_Object`.

```mermaid
sequenceDiagram
    participant D as Decoder
    participant H as Hash Map (dwg->object_map)
    participant O as Dwg_Object
    
    D->>O: Read Object at Offset
    D->>H: hash_set (handle, object_ptr)
    Note over D,O: Later...
    D->>O: Read Field (Handle Ref)
    O->>H: hash_get (target_handle)
    H-->>O: Return target_object_ptr
```
Sources:
- [src/decode.c:127-137]()
- [src/dwg.c:73-86]()
- [src/bits.h:181-184]()

## 4. Spec-Driven Layout Definition

LibreDWG uses `.spec` files to define the binary layout of header variables and objects. These files are processed by macros in `dec_macros.h` (for decoding) and `enc_macros.h` (for encoding).

### Header Variables Specification
Header variables are defined in files like `header_variables.spec` and `header_variables_r11.spec`. They use conditional versioning macros:
- `SINCE(R_2013b)`: Field only exists in R2013 or newer.
- `VERSIONS(R_13b1, R_2000)`: Field exists in a specific range.
- `FIELD_BD(name, dxf)`: Defines a Binary Double field with a specific DXF group code.

```c
// Example from header_variables.spec
SINCE (R_2013b) {
  FIELD_BLL (REQUIREDVERSIONS, 160);
}
FIELD_BD (LTSCALE, 40);
FIELD_HANDLE (CLAYER, 5, 8);
```
Sources:
- [src/header_variables.spec:42-45]()
- [src/header_variables.spec:231-232]()
- [src/header_variables_r11.spec:74-74]()

## 5. Bit-Level I/O (Bit_Chain)

All DWG operations occur through the `Bit_Chain` structure, which tracks the byte and bit position in the stream.

```c
typedef struct _bit_chain
{
  unsigned char *chain;
  size_t size;
  size_t byte;
  unsigned char bit;
  Dwg_Version_Type version;
  // ...
} Bit_Chain;
```

### Key Functions
- `bit_read_B`: Reads a single bit [src/bits.c:162-174]().
- `bit_read_BS`: Reads a "Bit Short" (compacted 2-byte value) [src/bits.c:1336-1337]().
- `bit_read_H`: Reads a handle structure, including its code and relative value [src/bits.c:181-182]().

Sources:
- [src/bits.h:69-80]()
- [src/bits.c:88-109]()

## 6. Encoding Process

The encoding process (`src/encode.c`) mirrors decoding but must calculate section sizes and CRC checksums before final output.

```mermaid
flowchart LR
    DATA["Dwg_Data"] --> SPEC["spec.h / enc_macros.h"]
    SPEC --> BITS["bit_write_..."]
    BITS --> CRC["bit_write_CRC"]
    CRC --> FILE["DWG Output"]
```

Encoding often requires "downgrading" or "upgrading" structures if the target version differs from the source (e.g., `dwg_downgrade_MLINESTYLE`).

Sources:
- [src/encode.c:78-81]()
- [src/encode.c:120-123]()
- [src/bits.c:188-195]()

---

# Page: DXF Format

# DXF Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dxfclasses.c](src/dxfclasses.c)
- [src/dxfclasses.in](src/dxfclasses.in)
- [src/in_json.c](src/in_json.c)
- [src/objects.c](src/objects.c)
- [src/objects.in](src/objects.in)
- [src/out_dxf.c](src/out_dxf.c)
- [src/out_dxf.h](src/out_dxf.h)
- [src/out_dxfb.c](src/out_dxfb.c)
- [src/out_json.c](src/out_json.c)
- [src/spec.h](src/spec.h)

</details>



This document describes how LibreDWG handles the DXF (Drawing Exchange Format) file format, providing both import and export capabilities. DXF is a tagged data exchange format developed by Autodesk. LibreDWG implements support for ASCII DXF (via `out_dxf.c`), binary DXF (via `out_dxfb.c`), and DXF import (via `in_dxf.c`).

## 1. DXF Format Overview

DXF is a tagged data format where each data element is preceded by an integer "group code" that identifies the type of data that follows. LibreDWG uses a spec-driven pipeline to map these codes to internal `Dwg_Data` structures.

### 1.1 DXF Section Structure
LibreDWG organizes the output and input of DXF files into standard sections:
- **HEADER**: General drawing variables.
- **CLASSES**: Information for application-defined classes.
- **TABLES**: Definitions for Layers, Linetypes, Styles, etc.
- **BLOCKS**: Block definition entities.
- **ENTITIES**: Graphical drawing entities.
- **OBJECTS**: Non-graphical objects and dictionaries.

```mermaid
graph TD
    subgraph "DXF File Structure"
        Header["HEADER SECTION"]
        Classes["CLASSES SECTION"]
        Tables["TABLES SECTION"]
        Blocks["BLOCKS SECTION"]
        Entities["ENTITIES SECTION"]
        Objects["OBJECTS SECTION"]
    end

    Tables --> LayerTable["LAYER Table"]
    Tables --> StyleTable["STYLE Table"]

    Entities --> Entity1["LINE/CIRCLE/etc"]
    Objects --> Object1["DICTIONARY/XRECORD"]
```
Sources: [src/out_dxf.c:13-26](), [src/out_dxf.c:283-291]()

## 2. DXF Export Implementation

LibreDWG provides two primary exporters for DXF: ASCII and Binary.

### 2.1 ASCII DXF Output (`out_dxf.c`)
The ASCII exporter uses a series of macros to write group codes and values to a file stream. It handles version-specific logic, such as UTF-8 conversion for versions R2007 and later.

**Key Export Macros:**
- `VALUE_TV(value, dxf)`: Handles string conversion to UTF-8 for R2007+ [src/out_dxf.c:90-103]().
- `VALUE_TU(wstr, dxf)`: Converts wide strings (Unicode) to UTF-8 [src/out_dxf.c:124-137]().
- `FIELDG(nam, type, dxf)`: Conditionally writes a field based on the DXF group code [src/out_dxf.c:84]().

### 2.2 Binary DXF Output (`out_dxfb.c`)
Binary DXF (DXFb) follows the same logical structure as ASCII DXF but writes data in a packed binary format.
- Group codes are written as a single byte (if < 255) or a 0 byte followed by a 2-byte integer [src/out_dxfb.c:139-145]().
- Strings are null-terminated [src/out_dxfb.c:100-104]().
- Binary data chunks are preceded by a length byte [src/out_dxfb.c:127-138]().

### 2.3 Spec-Driven Pipeline
The export process is driven by `.spec` files which define how fields map to group codes. The `ACTION` macro is defined as `dxf` or `dxfb` to select the appropriate output logic at compile time.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        DwgData["Dwg_Data"]
        OutDxf["out_dxf.c"]
        OutDxfb["out_dxfb.c"]
        Spec["spec.h macros"]
    end

    DwgData --> OutDxf
    DwgData --> OutDxfb
    OutDxf -- "ACTION dxf" --> Spec
    OutDxfb -- "ACTION dxfb" --> Spec
    Spec --> Output["DXF/DXFb Stream"]
```
Sources: [src/out_dxf.c:80-81](), [src/out_dxfb.c:65-66](), [src/spec.h:49-55]()

## 3. DXF Import Implementation

DXF Import (`in_dxf.c`) is the inverse of the export process. It parses group codes and values, then populates the `Dwg_Data` structure.

### 3.1 Class and Object Lookup
LibreDWG uses `gperf` generated hash tables to quickly map DXF names to internal types:
- `dwg_require_class`: Looks up or adds a class based on its DXF name [src/dxfclasses.c:66-67]().
- `in_word_set`: A fast lookup function for entity and object names [src/objects.c:62]().

### 3.2 Handle Resolution
Since DXF files use string-based handles that may appear before the object they refer to, the importer maintains an internal map to resolve these references once the entire file is parsed.

## 4. Version-Specific Handling

The DXF format changes significantly across versions. LibreDWG handles these via version checks in the spec pipeline:
- **R2007+**: Uses UTF-8 for all strings [src/out_dxf.c:92-98]().
- **Pre-R13**: Lacks support for many modern entities like `LWPOLYLINE` or `IMAGE` [src/out_dxf.c:22-25]().
- **Binary DXF**: Uses a special 0x00 marker for group codes in certain versions [src/out_dxfb.c:139-141]().

| Feature | Pre-R2007 | R2007 and Later |
| :--- | :--- | :--- |
| **String Encoding** | Codepage-based | UTF-8 (converted from TU) |
| **Group Codes** | ASCII text | ASCII text or Binary |
| **Header Vars** | Limited | Extensive |

Sources: [src/out_dxf.c:92-103](), [src/out_dxfb.c:139-145](), [src/spec.h:33-43]()

## 5. Implementation Details

### 5.1 Data Flow: DWG to DXF
```mermaid
sequenceDiagram
    participant D as Dwg_Data
    participant O as out_dxf.c
    participant S as spec.h
    participant F as File System

    D->>O: dwg_write_dxf(dat, dwg)
    O->>S: FIELDG(name, type, group)
    S->>O: VALUE_xx(val, group)
    O->>F: fprintf(dat->fh, "%d\n%s\n", group, val)
```
Sources: [src/out_dxf.c:44-45](), [src/out_dxf.h:44-45]()

### 5.2 Key Functions
- `dwg_write_dxf`: Main entry point for ASCII DXF export [src/out_dxf.h:44]().
- `dwg_write_dxfb`: Main entry point for Binary DXF export [src/out_dxf.h:45]().
- `dxf_fixup_string`: Escapes special characters and handles Unicode conversion [src/out_dxf.c:71-72]().
- `dxf_CMC`: Handles Color Management (Color Book, RGB, and ACI) [src/out_dxf.c:73-74]().

## 6. Known Limitations
- **MIF Encodings**: Encodings 2, 3, 4, and 6 are currently TODO [src/out_dxf.c:20]().
- **Down-conversions**: Automatic conversion of modern entities (like `LWPOLYLINE`) to older versions (like `POLYLINE`) is partially implemented [src/out_dxf.c:21-25]().

Sources: [src/out_dxf.c:18-26]()

---

# Page: JSON Format

# JSON Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/in_json.c](src/in_json.c)
- [src/in_json.h](src/in_json.h)
- [src/out_dxf.c](src/out_dxf.c)
- [src/out_dxfb.c](src/out_dxfb.c)
- [src/out_geojson.c](src/out_geojson.c)
- [src/out_json.c](src/out_json.c)
- [src/out_json.h](src/out_json.h)
- [src/spec.h](src/spec.h)

</details>



The JSON Format in LibreDWG provides a human-readable representation of DWG files, enabling export, import, and deep inspection of CAD data. The implementation leverages a spec-driven architecture and the Dynamic API (DynAPI) to map complex binary structures to JSON objects.

## Overview and Purpose

LibreDWG supports conversion between DWG files and JSON format in both directions:
- **Export**: Converts `Dwg_Data` to JSON using `dwg_write_json` [src/out_json.c:28-28]().
- **Import**: Parses JSON into `Dwg_Data` using `dwg_read_json` [src/in_json.c:29-30]().

The JSON subsystem supports three main variants:
1.  **Standard JSON**: Formatted with indentation for readability [src/out_json.c:75-76]().
2.  **Minimal JSON (minJSON)**: Stripped of whitespace for reduced file size, enabled via `DWG_OPTS_MINIMAL` [src/out_json.c:74-75]().
3.  **GeoJSON**: A specialized output for geographic features (points, lines, polygons), following RFC 7946 [src/out_geojson.c:22-25]().

### Data Flow Architecture

The following diagram illustrates the "Natural Language Space" of user requirements mapped to the "Code Entity Space" of the JSON subsystem.

**JSON System Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Input["JSON Text File"]
        Output["JSON/GeoJSON Output"]
        Mapping["Field Mapping"]
    end

    subgraph "Code Entity Space"
        JSMN["jsmn.h (Parser)"]
        IN_JSON["in_json.c (Importer)"]
        OUT_JSON["out_json.c (Exporter)"]
        OUT_GEO["out_geojson.c (GeoJSON)"]
        DYN["dynapi.c (Field Access)"]
        SPEC["*.spec (Structure Definitions)"]
    end

    Input --> JSMN
    JSMN --> IN_JSON
    IN_JSON --> DYN
    DYN --> SPEC
    SPEC --> OUT_JSON
    OUT_JSON --> Output
    OUT_GEO --> Output
```
Sources: [src/in_json.c:54-54](), [src/out_json.c:35-35](), [src/out_geojson.c:92-92](), [src/in_json.c:35-35]()

---

## JSON Import (JSON to DWG)

The importer in `src/in_json.c` is responsible for reconstructing a `Dwg_Data` structure from JSON text.

### JSMN Parser Integration
LibreDWG uses the **JSMN** (Jasmine) parser, a minimalistic, no-allocation JSON parser [src/in_json.c:54-54](). It tokenizes the input into a linear array of `jsmntok_t` structures representing objects, arrays, strings, and primitives [src/in_json.c:56-61]().

### Import Logic
The importer uses a series of macros to match JSON keys to DWG fields, often utilizing the `DynAPI` to set values by name.

| Macro | Purpose | Implementation Reference |
| :--- | :--- | :--- |
| `_FIELD_LONG` | Maps JSON integer to DWG long | [src/in_json.c:89-94]() |
| `_FIELD_FLOAT` | Maps JSON number to DWG double | [src/in_json.c:83-88]() |
| `FIELD_TFF` | Maps JSON string to fixed-length char array | [src/in_json.c:113-128]() |
| `FIELD_BINARY` | Decodes hex strings into binary buffers | [src/in_json.c:142-149]() |

**JSON Import Execution Flow**
```mermaid
flowchart TD
    A["dwg_read_json()"] --> B["jsmn_parse()"]
    B --> C["Iterate Tokens"]
    C --> D{"Key Match?"}
    D -- "Header" --> E["dwg_injson_header()"]
    D -- "Object" --> F["dwg_injson_object()"]
    D -- "Entity" --> G["dwg_injson_entity()"]
    E --> H["DynAPI Field Access"]
    F --> H
    G --> H
    H --> I["Update Dwg_Data"]
```
Sources: [src/in_json.c:740-788](), [src/in_json.c:35-35]()

---

## JSON Export (DWG to JSON)

The exporter in `src/out_json.c` serializes the in-memory `Dwg_Data` to a text stream.

### Output Variants
- **Standard**: Uses `JSON_SPC` (" ") and `JSON_NL` ("\n") for formatting [src/out_json.c:75-76]().
- **Minimal**: Controlled by `DWG_OPTS_MINIMAL`; sets these constants to empty strings [src/out_json.c:74-76]().
- **GeoJSON**: Implemented in `src/out_geojson.c`, it specifically extracts geometry for entities like `LINE`, `POLYLINE`, and `HATCH` [src/out_geojson.c:64-87]().

### Handling EED and XDATA
Extended Entity Data (EED/XDATA) is exported as nested JSON objects within the entity. The logic handles the various DXF group codes (1000-1071) associated with XDATA [src/out_json.c:740-780]().

### Codepage and String Conversion
LibreDWG ensures JSON compatibility by converting all strings to UTF-8.
- **Pre-R2007**: Strings are converted from the DWG's specified codepage (e.g., CP1252) to UTF-8 using `bit_TV_to_utf8` [src/out_dxf.c:94-94]().
- **R2007+**: Unicode strings (TU) are converted to UTF-8 using `bit_convert_TU` [src/out_dxf.c:132-132]().
- **Quoting**: The `json_cquote` function handles escaping of control characters and quotes [src/out_json.h:33-34]().

Sources: [src/out_json.c:74-76](), [src/out_geojson.c:92-92](), [src/out_json.h:33-34]()

---

## Technical Details: Data Structures

### Handles and References
In JSON, DWG handles are not just single integers but arrays representing the internal `Dwg_Handle` structure.
- **Format**: `[code, size, value]` [src/out_json.c:154-154]().
- **References**: References to other objects include the absolute handle value: `[code, size, value, absolute_ref]` [src/out_json.c:150-153]().

### Implementation of Coordinates
Coordinates are serialized using the `FORMAT_RD` macro, which defaults to 14 decimal places for standard JSON [src/out_json.c:146-146]() but can be restricted for GeoJSON (e.g., 6 places for RFC 7946 compliance) [src/out_geojson.c:55-57]().

**Entity Serialization Mapping**
```mermaid
classDiagram
    class "Dwg_Object" {
        +BITCODE_H handle
        +BITCODE_BS type
        +Dwg_Object_Entity* entity
    }
    class "JSON_Output" {
        +String type
        +Array handle
        +Object properties
    }
    Dwg_Object --|> JSON_Output : "out_json.c:340"
```
Sources: [src/out_json.c:150-154](), [src/out_json.c:146-146](), [src/out_geojson.c:55-57]()

---

## GeoJSON Support

The GeoJSON exporter (`src/out_geojson.c`) maps DWG entities to GeoJSON Geometry Objects:
- **LINE** -> `LineString` [src/out_geojson.c:79-84]()
- **POINT** -> `Point` [src/out_geojson.c:64-65]()
- **LWPOLYLINE/POLYLINE** -> `Polygon` or `LineString` [src/out_geojson.c:64-66]()

It includes a `properties` object for each feature containing DWG-specific metadata like `Layer`, `Handle`, and `Linetype` [src/out_geojson.c:70-77]().

Sources: [src/out_geojson.c:64-87]()

---

# Page: Other Formats

# Other Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dwg2svg2.c](examples/dwg2svg2.c)
- [examples/dwgfuzz.c](examples/dwgfuzz.c)
- [programs/dwg2SVG.c](programs/dwg2SVG.c)
- [programs/dwg2dxf.c](programs/dwg2dxf.c)
- [programs/dwg2ps.c](programs/dwg2ps.c)
- [programs/dwgbmp.c](programs/dwgbmp.c)
- [programs/dwglayers.c](programs/dwglayers.c)
- [programs/dwgread.c](programs/dwgread.c)
- [programs/dwgrewrite.c](programs/dwgrewrite.c)
- [programs/dwgwrite.c](programs/dwgwrite.c)
- [programs/dxf2dwg.c](programs/dxf2dwg.c)
- [programs/dxfwrite.c](programs/dxfwrite.c)

</details>



This page documents the additional file formats that LibreDWG supports beyond the native DWG format. While LibreDWG primarily focuses on reading and writing DWG files, it also provides robust conversion capabilities to and from several other popular formats used in CAD workflows, including SVG, PostScript, and Binary DXF.

## Overview of Supported Formats

LibreDWG supports conversion between DWG and the following formats:

- **DXF**: Drawing Exchange Format (ASCII).
- **DXFB**: Binary DXF (often referred to as DXB).
- **JSON**: JavaScript Object Notation representation (including minified and GeoJSON variants).
- **SVG**: Scalable Vector Graphics output for web and vector editors.
- **PS**: PostScript output for printing and plotting.
- **Thumbnails**: Extraction of embedded BMP, PNG, and WMF thumbnails.

Sources: [programs/dwgread.c:81-88](), [programs/dwg2SVG.c:15-28](), [programs/dwg2ps.c:15-22]()

## Format Conversion Architecture

The format conversion capabilities in LibreDWG revolve around the central `Dwg_Data` structure, which serves as the in-memory representation of a DWG file. When converting between formats, data flows through this structure as an intermediate representation.

### Format Conversion Flow Diagram

```mermaid
flowchart TD
    DWG_File["DWG File"] --> dwg_read_file["dwg_read_file()"]
    dwg_read_file --> Dwg_Data["Dwg_Data Structure"]
    
    DXF_File["DXF File"] --> dwg_read_dxf["dwg_read_dxf()"]
    dwg_read_dxf --> Dwg_Data
    
    JSON_File["JSON File"] --> dwg_read_json["dwg_read_json()"]
    dwg_read_json --> Dwg_Data
    
    Dwg_Data --> dwg_write_file["dwg_write_file()"]
    dwg_write_file --> New_DWG["New DWG File"]
    
    Dwg_Data --> dwg_write_dxf["dwg_write_dxf()"]
    dwg_write_dxf --> New_DXF["DXF File"]
    
    Dwg_Data --> dwg_write_dxfb["dwg_write_dxfb()"]
    dwg_write_dxfb --> New_DXFB["Binary DXF File"]
    
    Dwg_Data --> output_SVG["output_SVG()"]
    output_SVG --> SVG_File["SVG File"]
    
    Dwg_Data --> create_postscript["create_postscript()"]
    create_postscript --> PS_File["PostScript File"]
    
    Dwg_Data --> dwg_bmp["dwg_bmp()"]
    dwg_bmp --> Thumbnail["BMP/PNG/WMF Thumbnail"]
```

Sources: [programs/dwgread.c:266-310](), [programs/dwgwrite.c:161-170](), [programs/dwg2SVG.c:69-70](), [programs/dwg2ps.c:101-102](), [programs/dwgbmp.c:133-134]()

### Format Conversion Components

```mermaid
classDiagram
    class Dwg_Data {
        +Dwg_Header header
        +Dwg_Object* object
        +BITCODE_BL num_objects
        +Dwg_Version_Type version
        +Bit_Chain thumbnail
    }
    
    class out_dxf {
        +dwg_write_dxf()
        +dwg_write_dxfb()
    }
    
    class in_dxf {
        +dwg_read_dxf()
        +dwg_read_dxfb()
    }
    
    class dwg2SVG {
        +output_SVG()
        +output_LINE()
        +output_CIRCLE()
        +output_ARC()
        +output_TEXT()
        +transform_X()
        +transform_Y()
    }
    
    class dwg2ps {
        +create_postscript()
        +transform_OCS()
    }
    
    Dwg_Data --> out_dxf : "Export via dwg_write_dxf"
    in_dxf --> Dwg_Data : "Import via dwg_read_dxf"
    Dwg_Data --> dwg2SVG : "SVG conversion"
    Dwg_Data --> dwg2ps : "PostScript conversion"
```

Sources: [programs/dwg2SVG.c:65-68](), [programs/dwg2ps.c:171-181](), [programs/dwg2dxf.c:39-40](), [programs/dxf2dwg.c:160-161]()

## Command-Line Tools for Format Conversion

LibreDWG provides several command-line utilities for format conversion:

| Tool | Description | Format |
|------|-------------|--------|
| `dwg2dxf` | Converts DWG to ASCII or Binary DXF | DXF/DXFB [programs/dwg2dxf.c:81-82]() |
| `dxf2dwg` | Converts ASCII or binary DXF to DWG | DXF/DXFB [programs/dxf2dwg.c:70-71]() |
| `dwg2SVG` | Converts DWG to SVG | SVG [programs/dwg2SVG.c:86-87]() |
| `dwg2ps` | Converts DWG to PostScript | PS [programs/dwg2ps.c:55-56]() |
| `dwgbmp` | Extracts thumbnails from DWG | BMP/PNG/WMF [programs/dwgbmp.c:55-56]() |
| `dwgwrite` | Creates DWG from DXF, DXFB, or JSON | Various [programs/dwgwrite.c:81-85]() |
| `dwgread` | Reads DWG and outputs to various formats | Various [programs/dwgread.c:81-85]() |

## DXF and Binary DXF (DXFB) Support

LibreDWG supports the Drawing Exchange Format in both its text-based (ASCII) and binary (DXFB/DXB) forms.

### Binary DXF Export
The `dwg2dxf` tool supports binary output via the `-b` or `--binary` flag. This invokes the binary DXF writer which produces a more compact representation than standard ASCII DXF.

Sources: [programs/dwg2dxf.c:190-191](), [programs/dwg2dxf.c:81-82]()

### DXF Import Detection
The `dxf2dwg` tool automatically detects whether an input file is ASCII or binary DXF during the read process.

Sources: [programs/dxf2dwg.c:14-15]()

## SVG Format Support

The `dwg2SVG.c` program converts 2D DWG elements into Scalable Vector Graphics.

### Coordinate Transformation
Because DWG uses a Cartesian coordinate system (WCS/OCS) while SVG uses a screen-space coordinate system (origin at top-left, Y-axis pointing down), the converter applies transformations:

*   **transform_X**: Offsets X by the model's minimum X value. [programs/dwg2SVG.c:114-118]()
*   **transform_Y**: Flips the Y axis based on the page height and model minimum Y. [programs/dwg2SVG.c:120-124]()
*   **transform_ANGLE**: Adjusts angles for the SVG coordinate system (180 - angle). [programs/dwg2SVG.c:108-112]()

### Entity Handling
The converter iterates through entities and maps them to SVG elements:
*   **LINE**: Becomes a `<path>` element. [programs/dwg2SVG.c:248-254]()
*   **CIRCLE**: Becomes a `<circle>` element. [programs/dwg2SVG.c:264-270]()
*   **TEXT**: Becomes a `<text>` element, with font-family and font-size mapping. [programs/dwg2SVG.c:228-246]()

Sources: [programs/dwg2SVG.c:108-270]()

## PostScript Format Support

The `dwg2ps.c` utility utilizes `pslib` to generate PostScript files.

### PostScript Implementation
The process involves:
1.  **Initialization**: Booting the PS library and opening the output file. [programs/dwg2ps.c:115-121]()
2.  **Metadata Mapping**: Mapping DWG `summaryinfo` (Subject, Author, Title, Keywords) to PostScript document info. [programs/dwg2ps.c:124-132]()
3.  **Coordinate Transformation**: Using `transform_OCS` and `transform_OCS_2d` to map Object Coordinate System data to the display coordinates. [programs/dwg2ps.c:176-177](), [programs/dwg2ps.c:194-201]()
4.  **Scaling**: Calculating scale factors based on DWG model limits to fit the drawing onto the PostScript page. [programs/dwg2ps.c:136-145]()

Sources: [programs/dwg2ps.c:113-211]()

## Thumbnail Extraction

The `dwgbmp` utility extracts embedded preview images.

### Extraction Logic
The tool calls `dwg_bmp()` to retrieve the raw data, size, and type of the thumbnail. [programs/dwgbmp.c:133-134]()
It supports several types:
*   **Type 2**: BMP (requires prepending a `_BITMAP_HEADER`). [programs/dwgbmp.c:188-215]()
*   **Type 3**: WMF. [programs/dwgbmp.c:116-117]()
*   **Type 6**: PNG. [programs/dwgbmp.c:116-117]()

Sources: [programs/dwgbmp.c:99-234]()

## Summary of Program Files

| File | Primary Purpose |
| :--- | :--- |
| `programs/dwg2SVG.c` | DWG to SVG conversion with coordinate transforms. |
| `examples/dwg2svg2.c` | Alternative SVG exporter using the high-level API. |
| `programs/dwg2ps.c` | DWG to PostScript conversion using `pslib`. |
| `programs/dwgbmp.c` | Extraction of embedded thumbnails (BMP, WMF, PNG). |
| `programs/dwglayers.c` | Listing and filtering layers within a DWG. |

Sources: [programs/dwg2SVG.c:1-28](), [examples/dwg2svg2.c:13-19](), [programs/dwg2ps.c:14-22](), [programs/dwgbmp.c:14-22](), [programs/dwglayers.c:13-17]()

---

# Page: Command-line Tools

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [examples/Makefile.am](examples/Makefile.am)
- [examples/dwgfuzz.c](examples/dwgfuzz.c)
- [programs/Makefile.am](programs/Makefile.am)
- [programs/dwg2SVG.1](programs/dwg2SVG.1)
- [programs/dwg2SVG.c](programs/dwg2SVG.c)
- [programs/dwg2dxf.1](programs/dwg2dxf.1)
- [programs/dwg2dxf.c](programs/dwg2dxf.c)
- [programs/dwg2ps.1](programs/dwg2ps.1)
- [programs/dwg2ps.c](programs/dwg2ps.c)
- [programs/dwgbmp.1](programs/dwgbmp.1)
- [programs/dwgbmp.c](programs/dwgbmp.c)
- [programs/dwggrep.1](programs/dwggrep.1)
- [programs/dwglayers.1](programs/dwglayers.1)
- [programs/dwglayers.c](programs/dwglayers.c)
- [programs/dwgread.1](programs/dwgread.1)
- [programs/dwgread.c](programs/dwgread.c)
- [programs/dwgrewrite.1](programs/dwgrewrite.1)
- [programs/dwgrewrite.c](programs/dwgrewrite.c)
- [programs/dwgwrite.1](programs/dwgwrite.1)
- [programs/dwgwrite.c](programs/dwgwrite.c)
- [programs/dxf2dwg.1](programs/dxf2dwg.1)
- [programs/dxf2dwg.c](programs/dxf2dwg.c)
- [programs/dxfwrite.c](programs/dxfwrite.c)
- [src/Makefile.am](src/Makefile.am)

</details>



LibreDWG provides a comprehensive set of command-line utilities for working with DWG files. These tools enable various operations such as format conversion, file inspection, layer listing, and thumbnail extraction. This page documents the available tools, their options, and usage patterns.

## Overview of Available Tools

LibreDWG's command-line tools are categorized by their primary functions. Most of these tools are defined in the `programs/` directory and are linked against the core `libredwg.la` library.

```mermaid
graph TD
    subgraph "Format Conversion [Child 4.1]"
        dwg2dxf["dwg2dxf\nDWG → DXF/DXFB"]
        dwg2SVG["dwg2SVG\nDWG → SVG"]
        dwg2ps["dwg2ps\nDWG → PostScript"]
        dxf2dwg["dxf2dwg\nDXF → DWG"]
        dwgwrite["dwgwrite\nJSON/DXF → DWG"]
        dwgrewrite["dwgrewrite\nVersion converter"]
    end
    subgraph "Analysis & Inspection [Child 4.2]"
        dwgread["dwgread\nGeneral-purpose reader"]
        dwglayers["dwglayers\nLayer listing"]
        dwggrep["dwggrep\nPattern search"]
        dwgfilter["dwgfilter\njq-based JSON query"]
        dwgbmp["dwgbmp\nThumbnail extractor"]
        dwgadd["dwgadd\nProgrammatic creation"]
    end
    
    DWG((DWG Files)) --> dwg2dxf
    DWG --> dwg2SVG
    DWG --> dwg2ps
    DWG --> dwgread
    DWG --> dwglayers
    DWG --> dwggrep
    DWG --> dwgbmp
    DWG --> dwgrewrite
    
    dwg2dxf --> DXF((DXF Files))
    dwg2SVG --> SVG((SVG Files))
    dwg2ps --> PS((PS Files))
    
    dwgread --> Various["Various\nOutput Formats"]
    
    DXF --> dxf2dwg
    DXF --> dwgwrite
    JSON((JSON Files)) --> dwgwrite
    
    dxf2dwg --> DWG
    dwgwrite --> DWG
    dwgrewrite --> DWG
```

Sources: [programs/Makefile.am:25-65](), [examples/Makefile.am:26-29](), [programs/dwgread.c:13-22](), [programs/dwgwrite.c:13-15](), [programs/dwg2dxf.c:13-18]()

## Common Command-Line Interface Pattern

Most LibreDWG tools follow a consistent interface pattern using `getopt` or `getopt_long` to handle standard options across the suite.

| Option | Description |
|--------|-------------|
| `-v[0-9]`, `--verbose [0-9]` | Set verbosity level (0-9) |
| `--as rNNNN` | Specify output DWG version (e.g., r14, r2000) |
| `-o outfile`, `--file` | Specify output file path |
| `-y`, `--overwrite` | Overwrite existing files without asking |
| `-h`, `--help` | Display help information |
| `--version` | Display version information |

Sources: [programs/dwgread.c:126-130](), [programs/dwgwrite.c:198-203](), [programs/dwg2dxf.c:125-131](), [programs/dwgrewrite.c:168-172]()

## Format Conversion Tools

These tools handle the transformation of data between binary DWG, ASCII/Binary DXF, and other vector or data interchange formats.

- **dwgread**: A general-purpose reader that can output to DXF, DXFB, JSON, minJSON, and GeoJSON [programs/dwgread.c:186-224]().
- **dwgwrite**: Creates a DWG from DXF, DXFB, or JSON inputs [programs/dwgwrite.c:40-45]().
- **dwg2dxf**: Specifically optimized for DWG to DXF/DXFB conversion with a `--minimal` mode for stripped-down headers [programs/dwg2dxf.c:79-81]().
- **dwg2SVG**: Converts 2D geometry to Scalable Vector Graphics, handling coordinate transformations via `transform_X` and `transform_Y` [programs/dwg2SVG.c:115-124]().
- **dwgrewrite**: Performs a round-trip (read then write) to change the DWG version [programs/dwgrewrite.c:13-19]().

For detailed usage and format-specific options, see [Format Conversion Tools](#4.1).

Sources: [programs/dwgread.c:37-45](), [programs/dwgwrite.c:34-45](), [programs/dwg2dxf.c:33-40](), [programs/dwg2SVG.c:54-62](), [programs/dwgrewrite.c:31-34]()

## Analysis and Inspection Tools

These utilities are designed for querying DWG internal structures, extracting metadata, or programmatic generation.

- **dwglayers**: Iterates through the `LAYER_CONTROL` object to list all layers and their states (frozen, locked, off) [programs/dwglayers.c:153-175]().
- **dwggrep**: Uses PCRE2 to perform regex searches across entity text values and DXF group codes [programs/dwggrep.c:50-52]().
- **dwgfilter**: A shell wrapper around `dwgread -O json` and `jq` for advanced structural queries [programs/Makefile.am:30-33]().
- **dwgbmp**: Extracts the binary thumbnail (BMP/WMF) stored in the DWG header [programs/dwgbmp.c:15-22]().
- **dwgadd**: A tool for creating DWG files from a simple command-based script format [examples/Makefile.am:26-27]().

For details on inspection and metadata extraction, see [Analysis and Inspection Tools](#4.2).

Sources: [programs/dwglayers.c:85-88](), [programs/dwgbmp.c:46-47](), [programs/Makefile.am:45-52](), [examples/dwgadd.c:37]()

## Implementation Architecture

The CLI tools bridge the "Natural Language Space" of user commands to the "Code Entity Space" of the LibreDWG library.

```mermaid
classDiagram
    class Tool_Main {
        +main(argc, argv)
        +parse_options()
    }
    class Bit_Chain {
        +unsigned char* chain
        +size_t size
        +Dwg_Version_Type version
    }
    class Dwg_Data {
        +Dwg_Header header
        +Dwg_Object* object
        +BITCODE_BL num_objects
    }
    class Libredwg_API {
        +dwg_read_file(char* filename, Dwg_Data* dwg)
        +dwg_write_file(char* filename, Dwg_Data* dwg)
        +dwg_decode(Bit_Chain* dat, Dwg_Data* dwg)
        +dwg_encode(Dwg_Data* dwg, Bit_Chain* dat)
    }

    Tool_Main ..> Libredwg_API : calls
    Libredwg_API ..> Dwg_Data : populates/serializes
    Libredwg_API ..> Bit_Chain : uses for bitstream
```

Sources: [programs/dwgread.c:114-118](), [programs/dwgwrite.c:126-128](), [programs/dwgrewrite.c:100-102](), [src/dwg.c:1-10]()

## Build and Packaging

The tools are defined in `programs/Makefile.am` and `examples/Makefile.am`. Most tools are installed into the binary directory (`bin_PROGRAMS`), while some experimental or fuzzing tools remain in the build tree (`noinst_PROGRAMS` or `check_PROGRAMS`).

- **Man Pages**: Automated generation of man pages is supported via `help2man` [programs/Makefile.am:135-139]().
- **Fuzzing**: Several tools include AFL (American Fuzzy Lop) persistent loops for security testing [programs/dwgwrite.c:118-125](), [programs/dwgrewrite.c:92-96]().

Sources: [programs/Makefile.am:25-34](), [programs/Makefile.am:113-117](), [examples/Makefile.am:25-29]()

---

# Page: Format Conversion Tools

# Format Conversion Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dwg.in](dwg.in)
- [dxf.in](dxf.in)
- [examples/dwgfuzz.c](examples/dwgfuzz.c)
- [json.in](json.in)
- [log.in](log.in)
- [programs/common.inc](programs/common.inc)
- [programs/dwg2SVG.1](programs/dwg2SVG.1)
- [programs/dwg2SVG.c](programs/dwg2SVG.c)
- [programs/dwg2dxf.1](programs/dwg2dxf.1)
- [programs/dwg2dxf.c](programs/dwg2dxf.c)
- [programs/dwg2ps.1](programs/dwg2ps.1)
- [programs/dwg2ps.c](programs/dwg2ps.c)
- [programs/dwgbmp.1](programs/dwgbmp.1)
- [programs/dwgbmp.c](programs/dwgbmp.c)
- [programs/dwggrep.1](programs/dwggrep.1)
- [programs/dwglayers.1](programs/dwglayers.1)
- [programs/dwglayers.c](programs/dwglayers.c)
- [programs/dwgread.1](programs/dwgread.1)
- [programs/dwgread.c](programs/dwgread.c)
- [programs/dwgrewrite.1](programs/dwgrewrite.1)
- [programs/dwgrewrite.c](programs/dwgrewrite.c)
- [programs/dwgwrite.1](programs/dwgwrite.1)
- [programs/dwgwrite.c](programs/dwgwrite.c)
- [programs/dxf2dwg.1](programs/dxf2dwg.1)
- [programs/dxf2dwg.c](programs/dxf2dwg.c)
- [programs/dxfwrite.c](programs/dxfwrite.c)
- [programs/escape.c](programs/escape.c)
- [programs/escape.h](programs/escape.h)
- [programs/suffix.inc](programs/suffix.inc)
- [rw.in](rw.in)
- [svg.in](svg.in)

</details>



This document covers the command-line utilities provided by LibreDWG for converting between DWG and other file formats. These tools allow users to convert DWG files to formats like DXF, JSON, SVG, and PS, as well as convert from external formats to DWG.

For information about the internal format-specific code implementation, see [File Format Support](#3).

## Overview of Conversion Capabilities

LibreDWG provides bidirectional conversion capabilities between DWG and several other formats, with varying degrees of feature support.

Title: LibreDWG Format Conversion Flow
```mermaid
flowchart LR
    subgraph "Input Formats"
        DWG_IN["DWG"]
        DXF_IN["DXF/DXFB"]
        JSON_IN["JSON"]
    end
    
    subgraph "LibreDWG Tools"
        dwgread["dwgread"]
        dwgwrite["dwgwrite"]
        dwg2dxf["dwg2dxf"]
        dxf2dwg["dxf2dwg"]
        dwg2SVG["dwg2SVG"]
        dwg2ps["dwg2ps"]
        dwgbmp["dwgbmp"]
        dwgrewrite["dwgrewrite"]
    end
    
    subgraph "Output Formats"
        DWG_OUT["DWG"]
        DXF_OUT["DXF/DXFB"]
        JSON_OUT["JSON/GeoJSON"]
        SVG_OUT["SVG"]
        PS_OUT["PS"]
        BMP_OUT["BMP/WMF/PNG"]
    end
    
    DWG_IN --> dwgread
    DWG_IN --> dwg2dxf
    DWG_IN --> dwg2SVG
    DWG_IN --> dwg2ps
    DWG_IN --> dwgbmp
    DWG_IN --> dwgrewrite
    
    DXF_IN --> dwgwrite
    DXF_IN --> dxf2dwg
    
    JSON_IN --> dwgwrite
    
    dwgread --> DXF_OUT
    dwgread --> JSON_OUT
    
    dwgwrite --> DWG_OUT
    dxf2dwg --> DWG_OUT
    dwgrewrite --> DWG_OUT
    
    dwg2dxf --> DXF_OUT
    dwg2SVG --> SVG_OUT
    dwg2ps --> PS_OUT
    dwgbmp --> BMP_OUT
```

Sources: [programs/dwgread.c:24-37](), [programs/dwgwrite.c:13-15](), [programs/dwg2dxf.c:14-16](), [programs/dxf2dwg.c:14-18](), [programs/dwg2SVG.c:14-28](), [programs/dwg2ps.c:15-22](), [programs/dwgbmp.c:15-22](), [programs/dwgrewrite.c:14-19]()

## Version Support Matrix

The following table summarizes which DWG versions are supported for reading and writing by the command-line tools:

| DWG Version | Read Support | Write Support | Notes |
|-------------|--------------|--------------|-------|
| R1.1 - R1.4 | ✓ | ✓ | Pre-AutoCAD R2.0 [programs/dwgwrite.c:76-78]() |
| R2.0 - R2.6 | ✓ | ✓ | [programs/dwgwrite.c:76-78]() |
| R9 - R11 | ✓ | ✓ | [programs/dxf2dwg.c:83-83]() |
| R13 - R14 | ✓ | ✓ | [programs/dwgrewrite.c:67-68]() |
| R2000 | ✓ | ✓ | Default target version for conversion [programs/dwgrewrite.c:68-68]() |
| R2004 - R2018 | ✓ | Planned/Partial | Writing supported for R2004; R2007-R2018 planned [programs/dwgwrite.c:78-80]() |

Sources: [programs/dwgwrite.c:74-77](), [programs/dxf2dwg.c:80-83](), [programs/dwgrewrite.c:67-70]()

## Command-Line Tools

### DWG Reading and Export Tools

#### dwgread
`dwgread` is a general-purpose tool for reading DWG files and exporting to various formats. It utilizes `dwg_read_file` to populate the `Dwg_Data` structure before calling format-specific output functions.

```
Usage: dwgread [-v[0-9]] [-O FMT] [-o OUTFILE] [DWGFILE|-]
```

Supported output formats via `-O`:
- `DXF`: ASCII DXF via `dwg_write_dxf` [programs/dwgread.c:286-287]()
- `DXFB`: Binary DXF via `dwg_write_dxfb` [programs/dwgread.c:208-209]()
- `JSON`: JSON output via `dwg_write_json` [programs/dwgread.c:219-220]()
- `minJSON`: Minimal JSON [programs/dwgread.c:193-198]()
- `GeoJSON`: Geographic JSON [programs/dwgread.c:221-222]()

Sources: [programs/dwgread.c:54-60](), [programs/dwgread.c:286-314]()

#### dwg2dxf
`dwg2dxf` specifically converts DWG files to DXF format, allowing for version targeting via the `--as` flag.

```
Usage: dwg2dxf [-v[N]] [--as rNNNN] [-m|--minimal] [-b|--binary] DWGFILES...
```

Key options:
- `-m, --minimal`: Sets the `minimal` flag, including only `$ACADVER`, `HANDSEED`, and `ENTITIES` [programs/dwg2dxf.c:79-80]().
- `-b, --binary`: Sets the `binary` flag for DXFB output [programs/dwg2dxf.c:81-81]().
- `--as rNNNN`: Maps the string version to `Dwg_Version_Type` using `dwg_version_as` [programs/dwg2dxf.c:200-201]().

Sources: [programs/dwg2dxf.c:49-54](), [programs/dwg2dxf.c:185-189]()

#### dwg2SVG
`dwg2SVG` converts 2D elements of a DWG to SVG. It iterates through entities in the `Dwg_Data` structure and applies coordinate transformations to map WCS/OCS to SVG page coordinates.

Key functions:
- `transform_X`, `transform_Y`: Maps DWG coordinates to SVG page space [programs/dwg2SVG.c:115-124]().
- `output_TEXT`: Escapes and converts DWG text to SVG `<text>` elements [programs/dwg2SVG.c:229-260]().
- `entity_color`: Resolves DWG color indices or RGB values to CSS colors [programs/dwg2SVG.c:173-212]().

Sources: [programs/dwg2SVG.c:21-28](), [programs/dwg2SVG.c:705-755]()

#### dwgbmp
`dwgbmp` extracts the thumbnail image from the DWG's `THUMBNAIL_CONTROL` object or the R13-R2000 binary header.

Sources: [programs/dwgbmp.c:15-22](), [programs/dwgbmp.c:99-234]()

### DWG Writing and Import Tools

#### dwgwrite
`dwgwrite` creates a DWG file from external formats. It uses `dwg_read_json` or `dwg_read_dxf` to populate memory.

```
Usage: dwgwrite [-v[0-9]] [-y] [--as rNNNN] [-I FMT] [-o DWGFILE] INFILE
```

- `-I FMT`: Selects the input parser (DXF, DXFB, or JSON) [programs/dwgwrite.c:82-82]().
- `dwg_encode`: The core function called to serialize the `Dwg_Data` structure into a binary DWG stream [programs/dwgwrite.c:167-168]().

Sources: [programs/dwgwrite.c:13-15](), [programs/dwgwrite.c:53-57](), [programs/dwgwrite.c:351-404]()

#### dxf2dwg
`dxf2dwg` is a specialized wrapper for converting DXF (ASCII or Binary) to DWG. It detects the DXF type and uses `dwg_read_dxf` [programs/dxf2dwg.c:160-160]().

Sources: [programs/dxf2dwg.c:14-18](), [programs/dxf2dwg.c:56-59]()

#### dwgrewrite
`dwgrewrite` is a round-trip utility. It decodes a DWG, then immediately encodes it. This is used extensively for testing the integrity of the encoder [programs/dwgrewrite.c:132-142]().

Sources: [programs/dwgrewrite.c:14-19](), [programs/dwgrewrite.c:45-48]()

## Internal Conversion Process

The format conversion tools follow a standard data flow lifecycle centered around the `Dwg_Data` structure.

Title: Data Flow Lifecycle
```mermaid
flowchart TD
    subgraph "Input Processing"
        READ["Read Input"]
        PARSE["Parse Arguments\n(getopt_long)"]
        INIT["Initialize Dwg_Data\n(memset)"]
    end
    
    subgraph "Data Conversion"
        READ_FUNC["dwg_read_file\ndwg_read_dxf\ndwg_read_json"]
        PROCESS["Process Data\n(Version Mapping)"]
        WRITE_FUNC["dwg_write_file\ndwg_write_dxf\ndwg_write_json\ndwg_write_svg"]
    end
    
    subgraph "Output Handling"
        OUT_FILE["Create Output File"]
        WRITE["Write Serialized Stream"]
        CLEANUP["dwg_free"]
    end
    
    PARSE --> INIT
    INIT --> READ
    READ --> READ_FUNC
    READ_FUNC --> PROCESS
    PROCESS --> OUT_FILE
    OUT_FILE --> WRITE_FUNC
    WRITE_FUNC --> WRITE
    WRITE --> CLEANUP
```

Sources: [programs/dwgread.c:256-273](), [programs/dwgwrite.c:349-394](), [programs/dwg2dxf.c:281-340](), [programs/dxf2dwg.c:322-387]()

## Data Structures and Key Components

Title: Conversion System Code Entities
```mermaid
classDiagram
    class main{
        +getopt_long()
        +dwg_read_file()
        +dwg_encode()
        +dwg_free()
    }
    
    class Dwg_Data{
        +Dwg_Header header
        +Dwg_Object* object
        +BITCODE_BL num_objects
        +Dwg_Version_Type version
    }
    
    class Bit_Chain{
        +unsigned char* chain
        +BITCODE_RL size
        +BITCODE_RL byte
        +Dwg_Version_Type version
    }
    
    class out_dxf_c{
        +dwg_write_dxf()
        +dwg_write_dxfb()
    }

    class in_json_c{
        +dwg_read_json()
    }
    
    main --> Dwg_Data : Manages
    main --> Bit_Chain : Serializes to/from
    main --> out_dxf_c : Calls for DXF output
    main --> in_json_c : Calls for JSON input
```

Sources: [programs/dwgread.c:248-249](), [programs/dwgwrite.c:185-186](), [programs/dwg2dxf.c:257-258](), [programs/dwgwrite.c:126-128]()

## Version Conversion Logic

When converting between versions, tools resolve the target version using `dwg_version_as` and set the `header.version` field in the `Dwg_Data` structure before encoding.

Title: Version Resolution Logic
```mermaid
flowchart LR
    subgraph "Input"
        INPUT["Input File\n(header.from_version)"]
        CMD["--as rNNNN"]
    end
    
    subgraph "Logic"
        V_AS["dwg_version_as()"]
        SET_V["Set dwg.header.version"]
    end
    
    CMD --> V_AS
    V_AS --> SET_V
    INPUT --> SET_V
```

Sources: [programs/dwgwrite.c:414-425](), [programs/dxf2dwg.c:339-360](), [programs/dwgrewrite.c:319-338]()

## Error Handling

All tools utilize standard LibreDWG error codes. Errors greater than or equal to `DWG_ERR_CRITICAL` (0x80) trigger an immediate stop and resource cleanup.

```c
error = dwg_read_file (filename_in, &dwg);
if (error >= DWG_ERR_CRITICAL)
  {
    fprintf (stderr, "READ ERROR %s: 0x%x\n", filename_in, error);
    goto done;
  }
```

Sources: [programs/dwgread.c:270-271](), [programs/dwgwrite.c:411-413](), [programs/dwg2dxf.c:262-266](), [programs/dwglayers.c:147-151]()

---

# Page: Analysis and Inspection Tools

# Analysis and Inspection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dwgadd.c](examples/dwgadd.c)
- [examples/dwgadd.example](examples/dwgadd.example)
- [examples/dwgadd.example_r10](examples/dwgadd.example_r10)
- [examples/dwgadd.example_r11](examples/dwgadd.example_r11)
- [examples/dwgadd.example_r1_4](examples/dwgadd.example_r1_4)
- [examples/dwgadd.example_r2_10](examples/dwgadd.example_r2_10)
- [examples/dwgadd_test.sh.in](examples/dwgadd_test.sh.in)
- [examples/load_dwg.c](examples/load_dwg.c)
- [programs/dwgfilter.1](programs/dwgfilter.1)
- [programs/dwggrep.c](programs/dwggrep.c)
- [programs/dxfwrite.1](programs/dxfwrite.1)

</details>



This document covers the command-line utilities within LibreDWG designed for analyzing, inspecting, and programmatically creating DWG files. While format conversion tools focus on transforming entire files, these tools provide specialized views into the DWG file structure or allow for scripted manipulation.

## Overview

The LibreDWG repository provides several specialized tools for analyzing and manipulating DWG data:

- **dwglayers**: Lists layer information and status flags.
- **dwgbmp**: Extracts embedded thumbnail images (BMP/WMF/PNG).
- **dwggrep**: Performs regex-based text searches across entities and tables using PCRE2.
- **dwgfilter**: Provides a wrapper for `jq` to query DWG data via temporary JSON dumps.
- **dwgadd**: Interprets a domain-specific language (DSL) to programmatically create or modify DWG files.

### Diagram: Tool-to-Code Mapping

This diagram bridges the natural language tool names to their primary implementation files and core data structures.

```mermaid
flowchart LR
    subgraph "CLI Space"
        T1["dwglayers"]
        T2["dwgbmp"]
        T3["dwggrep"]
        T4["dwgfilter"]
        T5["dwgadd"]
    end

    subgraph "Code Entity Space"
        C1["programs/dwglayers.c"]
        C2["programs/dwgbmp.c"]
        C3["programs/dwggrep.c"]
        C4["programs/dwgfilter.1"]
        C5["examples/dwgadd.c"]
        D1[("Dwg_Data")]
        D2[("Bit_Chain")]
    end

    T1 --> C1
    T2 --> C2
    T3 --> C3
    T4 --> C4
    T5 --> C5

    C1 & C2 & C3 & C5 --> D1
    C5 --> D2
```

Sources: [programs/dwglayers.c:1-20](), [programs/dwgbmp.c:1-20](), [programs/dwggrep.c:1-20](), [examples/dwgadd.c:1-20]()

## Programmatic DWG Creation (dwgadd)

The `dwgadd` tool interprets a simple scripting language to add entities and set header variables in a DWG or DXF file. It is extensively used for testing and automated generation of CAD drawings.

### Implementation and Data Flow

`dwgadd` uses `sscanf` based parsing to interpret commands from an input script [examples/dwgadd.c:65-83](). It maintains a `Dwg_Data` pointer and uses the LibreDWG Add API (e.g., `dwg_add_LINE`) to populate the object map.

#### Key Functions
- `dwg_add_dat`: The main interpreter loop that reads commands from a `Bit_Chain` [examples/dwgadd.c:51-51]().
- `main`: Handles command line arguments, including version targeting via the `--as` flag [examples/dwgadd.c:155-234]().

### Scripting Language Examples
The tool supports adding various entities and setting header variables:
- **Header Variables**: `HEADER.VIEWSIZE = 1.2345` [examples/dwgadd.example:6-6]().
- **Entities**: `line (0 1 0) (1 1 0)` or `circle (0.0 1.0 0.0) 0.5` [examples/dwgadd.example:16-26]().
- **Blocks**: `block "name" ... endblk` [examples/dwgadd.example:14-17]().

### Diagram: dwgadd Execution Flow

```mermaid
flowchart TD
    Input["Script File (.example)"] --> Parser["dwgadd.c: SSCANF_S"]
    Parser --> Logic{"Command Type"}
    
    Logic -- "Header" --> SetHeader["dwg_dynapi_header_set"]
    Logic -- "Entity" --> AddAPI["dwg_add_ENTITY()"]
    Logic -- "Read" --> ReadFile["dwg_read_file()"]
    
    AddAPI --> DwgData["Dwg_Data Structure"]
    SetHeader --> DwgData
    ReadFile --> DwgData
    
    DwgData --> Encoder["dwg_write_file()"]
    Encoder --> Output["Output DWG/DXF/JSON"]
```

Sources: [examples/dwgadd.c:155-234](), [examples/dwgadd.example:1-65](), [examples/dwgadd_test.sh.in:53-110]()

## Regex Searching (dwggrep)

`dwggrep` provides a powerful way to search for text within DWG files. It supports both 8-bit and 16-bit (R2007+) string searching using the PCRE2 library [programs/dwggrep.c:40-44]().

### Search Capabilities
- **Filtering**: Can filter by entity type (e.g., `TEXT`, `MTEXT`) or specific DXF group codes [programs/dwggrep.c:70-80]().
- **Contexts**: Supports searching within block definitions (`-b`) and table names (`-n`) [programs/dwggrep.c:140-145]().
- **Implementation**: It utilizes `pcre2_match_8` and `pcre2_match_16` for pattern matching [programs/dwggrep.c:177-191]().

### Example Usage
```bash
# Search for "Wall" in all TEXT entities, case-insensitive
dwggrep -i -t "Wall" floorplan.dwg
```

Sources: [programs/dwggrep.c:107-158](), [programs/dwggrep.c:173-204]()

## JSON Querying (dwgfilter)

`dwgfilter` is a wrapper script that allows users to run `jq` queries against a DWG file. It performs a temporary JSON dump of the DWG and pipes it into `jq`.

### Features
- **Querying**: Pass any standard `jq` filter to inspect specific object properties [programs/dwgfilter.1:8-8]().
- **In-place updates**: The `-i` flag allows for writing changes back to the DWG via an updating JQ query [programs/dwgfilter.1:15-16]().
- **Debugging**: The `--debug` flag preserves the intermediate JSON file for manual inspection [programs/dwgfilter.1:12-13]().

Sources: [programs/dwgfilter.1:1-32]()

## Layer and Thumbnail Extraction

### dwglayers
This tool iterates through the `LTYPE_CONTROL` and `LAYER_CONTROL` objects to list all defined layers.
- **Flags**: Displays status such as frozen, off, or locked [programs/dwglayers.1:13-15]().
- **Filtering**: Can be restricted to only show layers that are currently "ON" [programs/dwglayers.1:16-16]().

### dwgbmp
DWG files often contain a preview image in the "SummaryInfo" or a specific system section. `dwgbmp` locates this data and extracts it.
- **Formats**: Supports BMP, WMF, and PNG extraction depending on the DWG version [programs/dwgbmp.1:1-20]().
- **Logic**: It reads the `Dwg_Data` and identifies the thumbnail section offset and size before streaming it to a file [programs/dwgbmp.c:99-234]().

Sources: [programs/dwglayers.c:78-216](), [programs/dwgbmp.c:99-234]()

## Summary of Inspection Tools

| Tool | Primary Purpose | Key Dependency | Output |
| :--- | :--- | :--- | :--- |
| `dwgadd` | Programmatic creation | Add API | DWG/DXF/JSON |
| `dwggrep` | Text search | PCRE2 | Stdout (Matches) |
| `dwgfilter` | Data querying | jq | Stdout (JSON) |
| `dwglayers` | Layer auditing | Core API | Stdout (List) |
| `dwgbmp` | Preview extraction | Core API | BMP/WMF/PNG |

Sources: [examples/dwgadd.c:51-150](), [programs/dwggrep.c:107-158](), [programs/dwgfilter.1:1-20](), [programs/dwglayers.c:1-50]()

---

# Page: Development and Build System

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [HACKING](HACKING)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [examples/Makefile.am](examples/Makefile.am)
- [programs/Makefile.am](programs/Makefile.am)
- [src/Makefile.am](src/Makefile.am)
- [src/cmakeconfig.h.in](src/cmakeconfig.h.in)
- [src/config.h.in](src/config.h.in)
- [src/decode2.c](src/decode2.c)
- [src/encode2.c](src/encode2.c)
- [test/unit-testing/CMakeLists.txt](test/unit-testing/CMakeLists.txt)

</details>



This page provides a detailed overview of the LibreDWG development and build system. It covers how to configure, build, and test the library, as well as the continuous integration setup that ensures code quality. For information about the architectural components of the library itself, see [Core Architecture](#2).

## Build System Overview

LibreDWG employs dual build systems to maximize platform compatibility and developer flexibility: a primary GNU Autotools-based system and an alternative CMake-based system. This approach allows developers to choose the most suitable build system for their platform and preferences.

```mermaid
flowchart TD
    subgraph "LibreDWG_Source_Code"
        src["Source Files (.c/.h)"]
        includes["Header Files (include/)"]
        tests["Test Files (test/)"]
        programs["Programs (programs/)"]
        examples["Examples (examples/)"]
    end
    
    subgraph "Build_Systems"
        autotools["GNU Autotools (configure.ac)"]
        cmake["CMake (CMakeLists.txt)"]
    end
    
    subgraph "Build_Outputs"
        lib["libredwg.la / .so / .dll"]
        binaries["dwgread / dwgwrite / etc"]
        testexec["bits_test / decode_test / etc"]
    end
    
    src --> autotools
    src --> cmake
    includes --> autotools
    includes --> cmake
    tests --> autotools
    tests --> cmake
    programs --> autotools
    programs --> cmake
    examples --> autotools
    examples --> cmake
    
    autotools --> lib
    autotools --> binaries
    autotools --> testexec
    
    cmake --> lib
    cmake --> binaries
    cmake --> testexec
```

Sources: [configure.ac:1-15](), [Makefile.am:1-22](), [CMakeLists.txt:1-10]()

## Autotools Build System

The Autotools build system is the primary build mechanism for LibreDWG, providing robust configuration options and platform compatibility.

### Prerequisites

To build LibreDWG with Autotools, you need:

- C compiler (gcc, clang, or tinycc) [HACKING:19-22]()
- GNU Autotools (autoconf, automake, libtool) [HACKING:8-11]()
- pkg-config [configure.ac:67]()
- Optional dependencies:
  - SWIG and Python/Perl (for bindings) [Makefile.am:23-27]()
  - libpcre2 (for `dwggrep`) [configure.ac:94-111]()
  - libps (for `dwg2ps`) [configure.ac:89-91]()
  - libxml2 (for test/xmlsuite) [configure.ac:114-127]()
  - mimalloc (optional allocator) [configure.ac:142-143]()

### Basic Build Process

```mermaid
flowchart LR
    autogen["./autogen.sh"] --> configure["./configure"]
    configure --> make["make"]
    make --> makecheck["make check"]
    makecheck --> makeinstall["make install"]
```

The general build process follows these steps:

1. Run `./autogen.sh` to generate the `configure` script [HACKING:8-12]().
2. Run `./configure` with desired options [configure.ac:11-15]().
3. Run `make` to build `libredwg.la` [src/Makefile.am:20]().
4. Run `make check` to execute the test suite [Makefile.am:192]().
5. Run `make install` to install headers like `dwg.h` and `dwg_api.h` [Makefile.am:39-41]().

Sources: [Makefile.am:1-50](), [configure.ac:1-100](), [HACKING:1-30]()

### Configuration Options

For details, see [Build Configuration](#5.1).

LibreDWG provides numerous configuration options via `configure.ac`:

| Option | Description | File Reference |
|--------|-------------|----------------|
| `--enable-release` | Build in release mode | [Makefile.am:33]() |
| `--disable-write` | Disable encoding support | [src/Makefile.am:64]() |
| `--disable-json` | Disable JSON/GeoJSON | [src/Makefile.am:58-62]() |
| `--disable-bindings` | Disable SWIG bindings | [Makefile.am:24]() |
| `--with-mimalloc` | Use mimalloc allocator | [configure.ac:142]() |

Sources: [configure.ac:378-562](), [src/Makefile.am:52-80]()

## CMake Build System

The CMake build system provides an alternative way to build LibreDWG, which is particularly useful for Windows development (MSVC) and cross-compilation scenarios.

### Basic Build Process

```mermaid
flowchart LR
    cmakecfg["cmake ."] --> cmakebuild["cmake --build ."]
    cmakebuild --> test["ctest ."]
    test --> install["cmake --install ."]
```

Sources: [CMakeLists.txt:1-40]()

### CMake Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `LIBREDWG_LIBONLY` | Build only the library | OFF [CMakeLists.txt:39]() |
| `LIBREDWG_DISABLE_WRITE` | Disable write support | OFF [CMakeLists.txt:40]() |
| `LIBREDWG_DISABLE_JSON` | Disable JSON support | OFF [CMakeLists.txt:45]() |
| `ENABLE_MIMALLOC` | Use mimalloc allocator | OFF [CMakeLists.txt:6]() |
| `DXF_PRECISION` | DXF output precision | 16 [CMakeLists.txt:54]() |

Sources: [CMakeLists.txt:3-60]()

## Build System Components

The build system is organized into several key components:

```mermaid
flowchart TB
    subgraph "Top_Level"
        configure["configure.ac"]
        makefile["Makefile.am"]
        cmake["CMakeLists.txt"]
    end

    subgraph "Component_Makefiles"
        srcmake["src/Makefile.am"]
        progmake["programs/Makefile.am"]
        exmake["examples/Makefile.am"]
    end

    subgraph "Code_Generation"
        gendyn["gen-dynapi.pl"]
        gperf["dxfclasses.in / objects.in"]
    end

    configure --> makefile
    makefile --> srcmake
    makefile --> progmake
    makefile --> exmake
    
    srcmake --> gendyn
    srcmake --> gperf
```

Sources: [Makefile.am:22-32](), [src/Makefile.am:1-19]()

### Source Directory Structure

| Directory | Purpose | Makefile |
|-----------|---------|----------|
| `src/` | Core library source code | [src/Makefile.am]() |
| `programs/` | Command-line tools (dwgread, etc.) | [programs/Makefile.am]() |
| `examples/` | Example code and `dwgadd` | [examples/Makefile.am]() |
| `test/unit-testing/` | Unit tests | [test/unit-testing/CMakeLists.txt]() |

Sources: [Makefile.am:22-32]()

## Continuous Integration

LibreDWG uses GitHub Actions and other CI services to ensure code quality across multiple platforms. For details, see [Continuous Integration](#5.2).

### CI Pipelines
- **GitHub Actions**: Linux, macOS, and Windows (MinGW/MSVC) builds.
- **Fuzzing**: Integration with OSS-Fuzz via `llvmfuzz.c` [examples/Makefile.am:52-71]().
- **Static Analysis**: CodeQL and `cppcheck` [src/Makefile.am:188-191]().

Sources: [Makefile.am:193-210](), [examples/Makefile.am:49-72]()

## Testing Framework

LibreDWG includes a comprehensive testing framework. For details, see [Testing Framework](#6).

### Test Categories
- **Unit Tests**: Found in `test/unit-testing/`, covering `bits_test`, `decode_test`, `dynapi_test`, etc. [test/unit-testing/CMakeLists.txt:13-90]().
- **Integration Tests**: `alive.test` ensures programs can load files without crashing [programs/Makefile.am:89]().
- **Format Conversion**: `dxf.test`, `json.test`, and `svg.test` verify output correctness [programs/Makefile.am:91-99]().

Sources: [test/unit-testing/CMakeLists.txt:1-105](), [programs/Makefile.am:89-100]()

## Development Tools and Helpers

The build system includes targets for code generation and maintenance:

- **Dynamic API**: `make regen-dynapi` runs `gen-dynapi.pl` to update `dynapi.c` [Makefile.am:142-144]().
- **Gperf Hash Tables**: `make regen-gperf` processes `dxfclasses.in` and `objects.in` [src/Makefile.am:157-171]().
- **Code Formatting**: `build-aux/clang-format-all.sh` applies consistent styling [HACKING:30-38]().
- **Reverse Engineering**: `make unknown` and `regen-unknown` help map bitstream data [Makefile.am:113-140]().

Sources: [Makefile.am:142-175](), [src/Makefile.am:154-171](), [HACKING:30-38]()

## Library Versioning

LibreDWG follows semantic versioning [HACKING:43-60](). Shared library versioning is managed via `LIBREDWG_SO_VERSION` in `configure.ac` [configure.ac:40-43]().

- **Major**: Breaking API changes.
- **Minor**: New features and bugfixes.
- **Patch**: Backwards-compatible bug fixes.

Sources: [configure.ac:40-43](), [HACKING:43-67]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [bindings/Makefile.am](bindings/Makefile.am)
- [bindings/perl/.gitignore](bindings/perl/.gitignore)
- [bindings/perl/MANIFEST](bindings/perl/MANIFEST)
- [bindings/perl/t/0_basic.t](bindings/perl/t/0_basic.t)
- [bindings/python/Makefile.am](bindings/python/Makefile.am)
- [build-aux/clang-format-all.sh](build-aux/clang-format-all.sh)
- [build-aux/git-version-gen](build-aux/git-version-gen)
- [build-aux/swig_python.patch](build-aux/swig_python.patch)
- [configure.ac](configure.ac)
- [dxf-allcvt.lsp](dxf-allcvt.lsp)
- [dxf-allcvt.sh](dxf-allcvt.sh)
- [dxf-roundtrip.sh](dxf-roundtrip.sh)
- [examples/Makefile.am](examples/Makefile.am)
- [m4/ax_add_fortify_source.m4](m4/ax_add_fortify_source.m4)
- [m4/ax_append_compile_flags.m4](m4/ax_append_compile_flags.m4)
- [m4/ax_append_flag.m4](m4/ax_append_flag.m4)
- [m4/ax_append_link_flags.m4](m4/ax_append_link_flags.m4)
- [m4/ax_check_compile_flag.m4](m4/ax_check_compile_flag.m4)
- [m4/ax_check_link_flag.m4](m4/ax_check_link_flag.m4)
- [m4/ax_compile_check_sizeof.m4](m4/ax_compile_check_sizeof.m4)
- [m4/ax_compiler_flags_ldflags.m4](m4/ax_compiler_flags_ldflags.m4)
- [m4/ax_gcc_func_attribute.m4](m4/ax_gcc_func_attribute.m4)
- [m4/ax_is_release.m4](m4/ax_is_release.m4)
- [m4/ax_pkg_swig.m4](m4/ax_pkg_swig.m4)
- [m4/ax_python_devel.m4](m4/ax_python_devel.m4)
- [m4/ax_swig_python.m4](m4/ax_swig_python.m4)
- [m4/ax_valgrind_check.m4](m4/ax_valgrind_check.m4)
- [programs/Makefile.am](programs/Makefile.am)
- [src/Makefile.am](src/Makefile.am)
- [src/cmakeconfig.h.in](src/cmakeconfig.h.in)
- [src/config.h.in](src/config.h.in)
- [src/decode2.c](src/decode2.c)
- [src/encode2.c](src/encode2.c)
- [test-dxf.sh](test-dxf.sh)
- [test/unit-testing/CMakeLists.txt](test/unit-testing/CMakeLists.txt)
- [unknown.sh](unknown.sh)

</details>



This page documents the build configuration system of LibreDWG, including how to configure, build, and install the library using both GNU Autotools and CMake. It covers configuration options, dependencies, language bindings, and automated code generation steps.

## Overview

LibreDWG supports two primary build systems: **GNU Autotools** (the primary system for Linux/Unix) and **CMake** (the alternative for Windows/MSVC and IDE integration). The build process involves several code generation steps using Perl and Gperf to create the Dynamic API and object dispatchers.

```mermaid
flowchart TD
    subgraph "Input Space"
        spec["dwg.spec / header.spec"]
        in_files["dxfclasses.in / objects.in"]
        git[".git / .tarball-version"]
    end

    subgraph "Generator Space"
        perl_gen["gen-dynapi.pl"]
        gperf_gen["gperf"]
        v_gen["git-version-gen"]
    end

    subgraph "Code Entity Space"
        dynapi["dynapi.c / dynapi.h"]
        dxfc["dxfclasses.c"]
        objc["objects.c"]
        config["config.h / cmakeconfig.h"]
    end

    spec --> perl_gen --> dynapi
    in_files --> gperf_gen --> dxfc
    in_files --> gperf_gen --> objc
    git --> v_gen --> config
```

Sources: [configure.ac:11-21](), [Makefile.am:142-156](), [src/Makefile.am:155-171]()

## Build Systems

### GNU Autotools
The Autotools setup uses `configure.ac` to probe the system and `Makefile.am` to define build targets.

*   **Initialization**: `AC_INIT` sets the package version using `build-aux/git-version-gen` [configure.ac:12-15]().
*   **Configuration**: `AC_CONFIG_HEADERS` generates `src/config.h` [configure.ac:52]().
*   **Library Versioning**: `LIBREDWG_SO_VERSION` (currently `0:14:0`) tracks ABI compatibility [configure.ac:40]().
*   **Subdirectories**: The build is recursive across `src`, `programs`, `examples`, `test`, and optionally `bindings` and `doc` [Makefile.am:22-32]().

### CMake
The CMake system is defined in `CMakeLists.txt` and provides parity for core library and tool compilation.

*   **Version Detection**: CMake reads `.version` or calls `git describe` to determine the build version [CMakeLists.txt:21-30]().
*   **Config Generation**: It uses `src/cmakeconfig.h.in` to produce the build-time configuration [CMakeLists.txt:234]().
*   **MSVC Support**: Includes specific flags to disable strict warnings like `wd4244` and `wd4800` [CMakeLists.txt:13-16]().

Sources: [configure.ac:40-52](), [Makefile.am:22-32](), [CMakeLists.txt:1-40]()

## Configuration Options

Both build systems support feature toggles to include or exclude specific functionality.

### Feature Toggles
| Autotools Flag | CMake Option | Description |
| :--- | :--- | :--- |
| `--enable-release` | `IS_RELEASE` | Disables unstable features and `DEBUG_CLASSES` [configure.ac:378-384](). |
| `--disable-write` | `LIBREDWG_DISABLE_WRITE` | Excludes `encode.c` and `dwgwrite` tools [src/Makefile.am:64-80](). |
| `--disable-json` | `LIBREDWG_DISABLE_JSON` | Excludes `out_json.c` and `in_json.c` [src/Makefile.am:58-62](). |
| `--enable-mimalloc` | `ENABLE_MIMALLOC` | Links against `mimalloc` for optimized allocation [src/Makefile.am:27-29](). |
| `--enable-debug` | N/A | Defines `DEBUG_CLASSES` to enable unstable DWG objects [src/config.h.in:16](). |

### Dependency Management
The build system checks for several external libraries:
*   **libpcre2**: Required for `dwggrep`. Checks for both 8-bit and 16-bit variants [configure.ac:94-108]().
*   **libps**: Required for `dwg2ps` PostScript export [configure.ac:89-91]().
*   **libxml2**: Used for the XML test suite [configure.ac:114-126]().
*   **iconv**: Handles character set conversions for DWG strings [configure.ac:87]().

Sources: [configure.ac:87-126](), [src/Makefile.am:52-80](), [CMakeLists.txt:3-10]()

## Code Generation Pipeline

LibreDWG relies heavily on generated code to handle the vast number of DWG entity types.

### Dynamic API (DynAPI)
The `gen-dynapi.pl` script parses `include/dwg.h` and the `.spec` files in `src/` to generate `src/dynapi.c`. This provides a runtime-queryable interface to DWG structures without requiring users to link against every specific entity header.
*   **Execution**: Triggered by `make regen-dynapi` [Makefile.am:142-143]().

### Gperf Hash Tables
The project uses `gperf` to generate perfect hash tables for fast lookup of DXF class names and object types.
*   **dxfclasses.c**: Generated from `src/dxfclasses.in` [src/Makefile.am:158-164]().
*   **objects.c**: Generated from `src/objects.in` [src/Makefile.am:165-171]().

```mermaid
graph LR
    subgraph "Generation Step"
        direction TB
        G1["gen-dynapi.pl"]
        G2["gperf (dxfclasses.in)"]
        G3["gperf (objects.in)"]
    end

    subgraph "Output C Files"
        direction TB
        O1["dynapi.c"]
        O2["dxfclasses.c"]
        O3["objects.c"]
    end

    G1 --> O1
    G2 --> O2
    G3 --> O3
    O1 --> lib["libredwg.la"]
    O2 --> lib
    O3 --> lib
```

Sources: [Makefile.am:142-156](), [src/Makefile.am:155-171]()

## Language Bindings

LibreDWG uses **SWIG** to generate bindings for high-level languages.

### Python Bindings
*   **Process**: SWIG processes `bindings/dwg.i` to create `swig_python.c` [bindings/python/Makefile.am:58-59]().
*   **Patching**: A custom patch `build-aux/swig_python.patch` is applied to the generated code to fix compatibility issues [bindings/python/Makefile.am:55-61]().
*   **Output**: Produces `LibreDWG.py` and the shared object `_LibreDWG.la` [bindings/python/Makefile.am:40-41]().

### Perl Bindings
*   **Process**: SWIG generates `perl/LibreDWG.c` from `bindings/dwg.i` [bindings/Makefile.am:91-92]().
*   **Tooling**: Uses standard Perl `Makefile.PL` to manage the extension build [bindings/Makefile.am:52-58]().

Sources: [bindings/python/Makefile.am:35-61](), [bindings/Makefile.am:31-58]()

## Build Process Flow

The standard build flow follows the Autotools lifecycle:

1.  **autogen.sh**: Runs `autoreconf` and fetches submodules (like `jsmn`) [autogen.sh:36-43]().
2.  **configure**: Probes system headers (e.g., `endian.h`, `malloc.h`) and sets `AM_CONDITIONAL` flags [configure.ac:137-145]().
3.  **make**: 
    *   Compiles `src/` into `libredwg.la` [src/Makefile.am:20]().
    *   Compiles `programs/` (e.g., `dwgread`, `dwgwrite`) [programs/Makefile.am:25-65]().
    *   Builds `examples/` (e.g., `dwgadd`) [examples/Makefile.am:26]().
4.  **make check**: Executes the test suite, including `alive.test` and unit tests [programs/Makefile.am:89-100]().

Sources: [autogen.sh:1-45](), [Makefile.am:22-32](), [programs/Makefile.am:25-100]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.cirrus.yml](.cirrus.yml)
- [.drone.yml](.drone.yml)
- [.github/workflows/cifuzz.yml](.github/workflows/cifuzz.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/oda.yml](.github/workflows/oda.yml)
- [build-aux/appveyor-deploy.bat](build-aux/appveyor-deploy.bat)
- [build-aux/msys2.bat](build-aux/msys2.bat)
- [build-aux/smoke.sh](build-aux/smoke.sh)
- [clang-cl-msvc.cmake](clang-cl-msvc.cmake)
- [libredwg.spec](libredwg.spec)

</details>



This document describes the continuous integration (CI) system used by LibreDWG to automatically test code changes across multiple platforms, architectures, and configurations. For information about the build configuration, see [Build Configuration](#5.1).

## Purpose and Overview

LibreDWG implements a comprehensive CI system using GitHub Actions, AppVeyor, Cirrus CI, and Drone CI to ensure the library works correctly across:
- Multiple operating systems (Linux, macOS, Windows, FreeBSD)
- Various architectures (x86, x86_64, PPC64, MIPS32)
- Different compiler configurations (GCC, Clang, MSVC)
- Various build systems (Make, CMake, Visual Studio, Ninja)

The CI system automatically runs on every pull request, push to certain branches, and tag creation to verify that code changes don't break existing functionality.

## CI System Architecture

### CI Workflow Overview

```mermaid
flowchart TD
    subgraph "Triggers"
        push["Push to Branch (master, smoke/*, gh/*)"]
        pr["Pull Request"]
        tag["Tags (0.*.*)"]
    end

    subgraph "GitHub Actions Workflows"
        main["Main Workflow (main.yml)"]
        oda["ODA Compatibility (oda.yml)"]
        codeql["CodeQL Analysis (codeql-analysis.yml)"]
        cifuzz["Fuzzing Tests (cifuzz.yml)"]
    end

    subgraph "External CI Providers"
        appveyor["AppVeyor (Windows MSVC/Cygwin)"]
        cirrus["Cirrus CI (FreeBSD)"]
        drone["Drone CI (Msys2/Wine)"]
    end

    subgraph "Build Jobs"
        linux["Linux Builds (multiple configs)"]
        ppc64["PPC64 Big-Endian"]
        mips32["MIPS32 Big-Endian"]
        lnxcmake["Linux CMake Build"]
        macos["macOS Build"]
        mingw["MinGW Build"]
        vs2019["Visual Studio 2019"]
    end

    subgraph "Test Framework"
        alive["alive.test"]
        dxf["dxf.test"]
        json["json.test"]
        unit["Unit Tests (bits_test, etc.)"]
    end

    push --> main
    pr --> main
    tag --> main
    push --> oda
    push --> codeql
    push --> cifuzz
    
    main --> linux
    main --> ppc64
    main --> mips32
    main --> lnxcmake
    main --> macos
    main --> mingw
    main --> vs2019

    appveyor --> vs2019
    cirrus --> freebsd["FreeBSD 14.0"]
    drone --> msys2_wine["Msys2 on Wine"]

    linux --> alive
    linux --> dxf
    linux --> json
    linux --> unit
```

Sources: [.github/workflows/main.yml:1-147](), [.github/workflows/oda.yml:1-12](), [.github/workflows/codeql-analysis.yml:14-22](), [.github/workflows/cifuzz.yml:1-17](), [.appveyor.yml:28-32](), [.cirrus.yml:1-8](), [.drone.yml:1-6]()

### Test System Architecture

```mermaid
flowchart TD
    subgraph "CI Build Step"
        build["Build LibreDWG (Autotools/CMake)"]
    end

    subgraph "Binary Programs"
        dwgread["dwgread"]
        dwg2dxf["dwg2dxf"]
        dwg2SVG["dwg2SVG"]
        dwggrep["dwggrep"]
        dwglayers["dwglayers"]
        dwgbmp["dwgbmp"]
        dwgrewrite["dwgrewrite"]
        dwgwrite["dwgwrite"]
        dxf2dwg["dxf2dwg"]
    end

    subgraph "Test Suites"
        alive["alive.test (Success check)"]
        dxf["dxf.test (DXF Roundtrip)"]
        json["json.test (JSON/GeoJSON)"]
        svg["svg.test (SVG Validation)"]
        bits["bits_test (Bit-level)"]
    end

    build --> dwgread
    build --> dwg2dxf
    build --> dwg2SVG
    build --> dwggrep
    build --> dwglayers
    build --> dwgbmp
    build --> dwgrewrite
    build --> dwgwrite
    build --> dxf2dwg

    alive --> dwgread
    dxf --> dwg2dxf
    dxf --> dxf2dwg
    json --> dwgread
    json --> dwgwrite
    svg --> dwg2SVG
    bits --> build
```

Sources: [.github/workflows/main.yml:98-114](), [.github/workflows/oda.yml:55-55](), [.cirrus.yml:18-19](), [.drone.yml:20-21]()

## Primary CI Workflow (main.yml)

The main workflow is defined in `.github/workflows/main.yml`. It handles the majority of the matrix testing.

### Linux Matrix
The Linux job runs multiple configurations in a matrix, including:
- **ASAN**: Address Sanitizer `CFLAGS="-O1 -fsanitize=address"` [.github/workflows/main.yml:31-31]().
- **Clang**: `CC="clang"` [.github/workflows/main.yml:32-32]().
- **Release**: `--enable-release` with full documentation and binding generation [.github/workflows/main.yml:33-33](), [.github/workflows/main.yml:65-72]().
- **Coverage**: `--enable-gcov` for Codecov reporting [.github/workflows/main.yml:34-34]().
- **Architectures**: i686-linux-gnu (32-bit) [.github/workflows/main.yml:36-36]().
- **UBSAN**: Undefined Behavior Sanitizer [.github/workflows/main.yml:37-37]().

### Cross-Compilation
LibreDWG verifies portability through cross-compilation:
- **PPC64 Big-Endian**: Uses `powerpc64-linux-gnu-gcc` and `qemu-user` to run `make check-minimal` [.github/workflows/main.yml:127-144]().
- **MIPS32 Big-Endian**: Uses `mips-linux-gnu-gcc` [.github/workflows/main.yml:145-159]().

Sources: [.github/workflows/main.yml:24-159]()

## Windows CI (AppVeyor & Drone)

### AppVeyor (MSVC & Cygwin)
AppVeyor provides testing for Windows environments:
- **Matrix**: MINGW64 (x86_64), MINGW32 (i686), and Cygwin (x64) [.appveyor.yml:4-19]().
- **Environment**: Disables system hard error popups via registry keys to prevent build hangs [.appveyor.yml:39-48]().
- **Deployment**: Packages binaries, DLLs (including `libssp-0.dll` and `libpcre2`), and examples into a ZIP artifact for nightly and tagged releases [.appveyor.yml:83-97](), [build-aux/appveyor-deploy.bat:12-36]().

### Drone CI (Msys2/Wine)
Used for testing Msys2 environments on Wine, checking `make check` and `make distcheck` [.drone.yml:7-21]().

Sources: [.appveyor.yml:1-125](), [.drone.yml:1-27](), [build-aux/appveyor-deploy.bat:1-39]()

## Special Workflows

### ODA Compatibility (oda.yml)
This workflow ensures LibreDWG output is compatible with the industry-standard ODA (Open Design Alliance) tools.
- It downloads and installs `ODAFileConverter` [.github/workflows/oda.yml:32-41]().
- It converts test data to DXF using ODA and then runs LibreDWG tests against the resulting files [.github/workflows/oda.yml:42-55]().

### Security and Fuzzing
- **CodeQL**: Performs static analysis for C++ and Python on a weekly schedule [.github/workflows/codeql-analysis.yml:12-21]().
- **CIFuzz**: Integrates with Google's OSS-Fuzz. It builds fuzzers and runs them for 300 seconds on every push to detect crashes [.github/workflows/cifuzz.yml:18-35]().

Sources: [.github/workflows/oda.yml:1-58](), [.github/workflows/codeql-analysis.yml:1-81](), [.github/workflows/cifuzz.yml:1-42]()

## Testing Framework and Utilities

### Smoke Testing (smoke.sh)
The `build-aux/smoke.sh` script is a developer utility for local multi-compiler testing. It iterates through various versions of GCC (4.3 to 8) and Clang (3.0 to 7) on Linux and macOS [build-aux/smoke.sh:35-50](), [build-aux/smoke.sh:125-140]().

### FreeBSD (Cirrus CI)
LibreDWG is tested on FreeBSD 14.0. The configuration installs dependencies like `p5-Convert-Binary-C` and `pcre2` before running `make check` [.cirrus.yml:1-19]().

### Big-Endian Support
The CI explicitly excludes big-endian architectures like `sparc`, `ppc`, and `s390` from certain build specifications (like RPM) because big-endian write support is not yet implemented [libredwg.spec:31-32]().

## Cross-Compilation with Clang-CL
The repository includes `clang-cl-msvc.cmake` to facilitate cross-compiling from Linux to Windows MSVC using Clang.
- It handles the generation of a Virtual File System (VFS) overlay to deal with case-sensitivity issues in Windows SDK headers on Linux filesystems [clang-cl-msvc.cmake:23-52](), [clang-cl-msvc.cmake:174-180]().
- It maps host architectures (aarch64, x86_64, etc.) to Windows-specific triples [clang-cl-msvc.cmake:80-97]().

Sources: [build-aux/smoke.sh:1-217](), [.cirrus.yml:1-21](), [libredwg.spec:31-32](), [clang-cl-msvc.cmake:1-180]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dxf-check](dxf-check)
- [dxfb-check](dxfb-check)
- [examples/compare_dxfb.py](examples/compare_dxfb.py)
- [json-check](json-check)
- [oda](oda)
- [programs/alive.test.in](programs/alive.test.in)
- [programs/dxf.test.in](programs/dxf.test.in)
- [programs/json.test.in](programs/json.test.in)
- [programs/svg.test.in](programs/svg.test.in)
- [test/Makefile.am](test/Makefile.am)
- [test/unit-testing/add_test.c](test/unit-testing/add_test.c)
- [test/unit-testing/bits_test.c](test/unit-testing/bits_test.c)
- [test/unit-testing/decode_test.c](test/unit-testing/decode_test.c)
- [test/unit-testing/hash_test.c](test/unit-testing/hash_test.c)
- [test/unit-testing/tests_common.h](test/unit-testing/tests_common.h)
- [test/xmlsuite/Makefile.am](test/xmlsuite/Makefile.am)
- [test/xmlsuite/check.py](test/xmlsuite/check.py)
- [test/xmlsuite/common.c](test/xmlsuite/common.c)
- [test/xmlsuite/helper.py](test/xmlsuite/helper.py)
- [test/xmlsuite/newxml.py](test/xmlsuite/newxml.py)
- [test/xmlsuite/testsuite.c](test/xmlsuite/testsuite.c)
- [test/xmlsuite/txttoxml.py](test/xmlsuite/txttoxml.py)

</details>



This document describes the testing framework used in the LibreDWG project, providing an overview of the different testing approaches and how they ensure the codebase's quality and correctness. The testing framework in LibreDWG consists of unit tests, format roundtrip tests, and an XML-based entity test suite.

## Testing Architecture

The LibreDWG testing framework is organized into multiple layers, each focusing on different aspects of the library's functionality:

```mermaid
flowchart TD
    subgraph "Testing Framework"
        UnitTests["Unit Tests"] --> bits_test["bits_test.c"]
        UnitTests --> decode_test["decode_test.c"]
        UnitTests --> add_test["add_test.c"]
        
        IntegrationTests["Integration Tests"] --> alive_test["alive.test"]
        IntegrationTests --> json_test["json.test"]
        IntegrationTests --> dxf_test["dxf.test"]
        
        RoundtripTests["Roundtrip Tests"] --> json-check["json-check"]
        RoundtripTests --> dxf-check["dxf-check"]
        RoundtripTests --> dxfb-check["dxfb-check"]
        
        XMLSuite["XML Test Suite"] --> testsuite_c["testsuite.c"]
        XMLSuite --> check_py["check.py"]
    end
    
    UnitTests -.- TestUtils["Test Utilities"]
    TestUtils --> tests_common["tests_common.h"]
```

Sources: [test/unit-testing/bits_test.c:1-11](), [test/unit-testing/add_test.c:1-17](), [programs/alive.test.in:1-33](), [json-check:1-5](), [dxf-check:1-6](), [test/unit-testing/tests_common.h:1-16](), [test/xmlsuite/testsuite.c:1-19]()

## Unit Testing
Unit tests target low-level components like bitstream manipulation, specific decoding routines, and the programmatic addition of entities. These tests utilize a common infrastructure defined in `tests_common.h` to manage test state and reporting via functions like `pass()`, `fail()`, and `ok()`.

Key unit test files include:
*   `bits_test.c`: Verifies bit-level reading and writing (e.g., `bit_read_B`, `bit_write_BLL`).
*   `add_test.c`: Validates the `dwg_add` API by programmatically creating entities like `LINE`, `TEXT`, and `CIRCLE`.
*   `decode_test.c`: Focuses on the decoding pipeline.

For details, see [Unit Testing](#6.1).

Sources: [test/unit-testing/bits_test.c:12-254](), [test/unit-testing/add_test.c:137-225](), [test/unit-testing/tests_common.h:42-71]()

## Format Conversion and Roundtrip Testing
Format conversion testing ensures that data integrity is maintained when moving between DWG and other formats (DXF, JSON, DXFB). These tests often involve "roundtripping": converting a file to an intermediate format and then back to DWG to compare the results.

### Roundtrip Validation Lifecycle
The framework uses several shell scripts to automate this lifecycle:
*   `dxf-check`: Performs DWG → DXF → DWG roundtrips, often integrating the ODA FileConverter to validate LibreDWG's output against industry standards.
*   `json-check`: Performs DWG → JSON → DWG roundtrips, utilizing `jq` for structural validation of the intermediate JSON.
*   `dxfb-check`: Validates binary DXF (DXB) conversions.

For details, see [Format Conversion Testing](#6.2).

Sources: [dxf-check:73-138](), [json-check:71-113](), [dxfb-check:50-122]()

## Integration and "Alive" Testing
The `alive.test` suite serves as a high-level sanity check. It iterates through various command-line tools (e.g., `dwgread`, `dwgwrite`, `dwg2SVG`) and runs them against a large set of example DWGs across different versions (R1.4 through R2018). Its primary goal is to ensure that the programs do not crash and return a success exit code.

Sources: [programs/alive.test.in:33-43](), [programs/alive.test.in:50-159]()

## XML Test Suite
Located in `test/xmlsuite/`, this suite provides a high-level validation of entity attributes. It uses `testsuite.c` (linked with `libxml2`) to generate an XML representation of a DWG's entities and compares it against a baseline using `check.py`. This suite specifically targets AutoCAD interface compatibility (e.g., `IAcadLine`, `IAcadCircle`).

```mermaid
flowchart LR
    subgraph "XML Validation Suite"
        DWG["DWG File"] --> testsuite["testsuite.c (libxml2)"]
        testsuite --> ActualXML["Actual XML Output"]
        BaselineXML["Baseline XML"] -.-> check_py["check.py"]
        ActualXML -.-> check_py
        check_py --> Report["HTML Result Report"]
    end
```

Sources: [test/xmlsuite/testsuite.c:49-68](), [test/xmlsuite/check.py:35-82](), [test/xmlsuite/testsuite.c:174-192]()

## Test Data Organization
The project maintains an extensive collection of test files in `test/test-data/`, categorized by version (e.g., `2000`, `2004`, `r14`). These files include `.dwg` samples, `.dxf` baselines, and `.txt` metadata used by the various testing suites.

Sources: [test/Makefile.am:9-216]()

## Continuous Integration
The testing framework is designed to run within CI environments. Makefile targets in `test/` and `test/unit-testing/` drive the execution of these suites during the build process, supporting automated regression testing on every commit.

Sources: [test/Makefile.am:1-7](), [test/unit-testing/tests_common.h:165-175]()

---

# Page: Unit Testing

# Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/dynapi.texi](doc/dynapi.texi)
- [dynapi_test_all.sh.in](dynapi_test_all.sh.in)
- [include/dwg.h](include/dwg.h)
- [logs-all-parallel.sh.in](logs-all-parallel.sh.in)
- [logs-all-serial.sh.in](logs-all-serial.sh.in)
- [src/dwg.spec](src/dwg.spec)
- [src/dynapi.c](src/dynapi.c)
- [src/dynapi.h](src/dynapi.h)
- [src/gen-dynapi.pl](src/gen-dynapi.pl)
- [test/unit-testing/add_test.c](test/unit-testing/add_test.c)
- [test/unit-testing/bits_test.c](test/unit-testing/bits_test.c)
- [test/unit-testing/common_test.c](test/unit-testing/common_test.c)
- [test/unit-testing/decode_test.c](test/unit-testing/decode_test.c)
- [test/unit-testing/dxf_test.c](test/unit-testing/dxf_test.c)
- [test/unit-testing/dynapi_test.c](test/unit-testing/dynapi_test.c)
- [test/unit-testing/dynapi_test.c.in](test/unit-testing/dynapi_test.c.in)
- [test/unit-testing/encode_test.c](test/unit-testing/encode_test.c)
- [test/unit-testing/hash_test.c](test/unit-testing/hash_test.c)
- [test/unit-testing/renderentry.c](test/unit-testing/renderentry.c)
- [test/unit-testing/tests_common.h](test/unit-testing/tests_common.h)
- [unit_testing_all.sh.in](unit_testing_all.sh.in)

</details>



This document describes the unit testing framework and methodology used in LibreDWG. Unit tests verify that individual components of the codebase function correctly in isolation. For information about format conversion testing and roundtrip tests, see [Format Conversion Testing](6.2).

## Overview of Unit Testing Architecture

LibreDWG implements a lightweight custom testing framework optimized for testing low-level components such as binary data manipulation, data structures, and encoding/decoding functions. The unit tests are contained in the `test/unit-testing/` directory with individual test files focused on specific components.

The system includes specialized runners like `dynapi_test_all.sh` and `unit_testing_all.sh` to automate the execution of test suites across various DWG versions and entities.

### Code Entity Mapping: Test Infrastructure

The following diagram maps natural language testing concepts to the specific C files and functions that implement them.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        BitTests["Bit Manipulation Tests"]
        ApiTests["API & Entity Tests"]
        DynApiTests["Dynamic API Coverage"]
        Common["Test Infrastructure"]
    end

    subgraph "Code Entity Space"
        bits_test_c["bits_test.c"]
        add_test_c["add_test.c"]
        dynapi_test_c["dynapi_test.c"]
        tests_common_h["tests_common.h"]
        
        bit_read_B["bit_read_B()"]
        dwg_add_LINE["dwg_add_LINE()"]
        test_header["test_header()"]
        strtobt["strtobt()"]
    end

    BitTests -.-> bits_test_c
    bits_test_c --> bit_read_B
    
    ApiTests -.-> add_test_c
    add_test_c --> dwg_add_LINE
    
    DynApiTests -.-> dynapi_test_c
    dynapi_test_c --> test_header
    
    Common -.-> tests_common_h
    tests_common_h --> strtobt
```
Sources: [test/unit-testing/bits_test.c](), [test/unit-testing/add_test.c](), [test/unit-testing/dynapi_test.c](), [test/unit-testing/tests_common.h]()

## Test Framework Components

The unit testing framework is built around a set of common utilities defined in `tests_common.h` that provide assertion macros, result tracking, and helper functions for setting up test environments.

### Core Testing Utilities

The framework provides:

1.  **Assertion functions**:
    *   `pass()`: Increments the passed test counter [test/unit-testing/tests_common.h:54-59]().
    *   `fail(const char *fmt, ...)`: Records a test failure with a formatted message [test/unit-testing/tests_common.h:61-71]().
    *   `ok(const char *fmt, ...)`: Records a test success with a formatted message [test/unit-testing/tests_common.h:42-52]().
2.  **Result tracking**:
    *   `numpassed()` and `numfailed()`: Return the current counts of test results [test/unit-testing/tests_common.h:31-40]().
3.  **Bit manipulation utilities**:
    *   `bitprepare()`: Initializes a `Bit_Chain` structure for testing [test/unit-testing/tests_common.h:100-112]().
    *   `strtobt()`: Converts a string of binary digits (e.g., "1010") to a `Bit_Chain` for testing [test/unit-testing/tests_common.h:134-160]().

Sources: [test/unit-testing/tests_common.h:18-160]()

## Key Unit Test Suites

### Bit Manipulation Tests (`bits_test.c`)

This suite validates bit-level I/O operations defined in `bits.h`. It covers various bit-lengths and the specialized DWG bitcode types.

| Test Function | Target Bitcode | Logic |
| :--- | :--- | :--- |
| `bit_read_B_tests` | `BITCODE_B` | Reads 1-bit boolean [test/unit-testing/bits_test.c:24-33]() |
| `bit_write_BB_tests` | `BITCODE_BB` | Writes 2-bit unsigned [test/unit-testing/bits_test.c:61-72]() |
| `bit_write_4BITS_tests` | `BITCODE_4BITS` | Writes 4-bit nibble [test/unit-testing/bits_test.c:115-127]() |
| `bit_BLL_tests` | `BITCODE_BLL` | Tests variable-length 64-bit integers [test/unit-testing/bits_test.c:173-238]() |
| `bit_RS_tests` | `BITCODE_RS` | Tests 16-bit raw short [test/unit-testing/bits_test.c:265-276]() |

Sources: [test/unit-testing/bits_test.c:1-276]()

### Dynamic API Tests (`dynapi_test.c`)

The `dynapi_test.c` file is generated by `gen-dynapi.pl` [src/gen-dynapi.pl:4-10](). It provides exhaustive coverage by comparing direct struct access against dynamic access via the DynAPI.

*   **Header Variables**: `test_header()` iterates through all header variables (e.g., `ACADMAINTVER`, `ANGBASE`) and verifies that `dwg_dynapi_header_value` matches the struct value [test/unit-testing/dynapi_test.c:43-200]().
*   **Object/Entity Fields**: `test_object()` performs similar comparisons for every DWG object type, ensuring the `Dwg_DYNAPI_field` metadata tables in `dynapi.c` are accurate [test/unit-testing/dynapi_test.c:61-69]().
*   **Size Verification**: `test_sizes()` checks that the sum of field sizes matches the overall struct size [test/unit-testing/dynapi_test.c:72-81]().

Sources: [test/unit-testing/dynapi_test.c:43-112](), [src/gen-dynapi.pl:1-10]()

### Entity Creation Tests (`add_test.c`)

This suite tests the `dwg_add` API, ensuring that entities can be programmatically added to a document and serialized.

*   **Setup**: Uses `dwg_new_Document()` to initialize a memory-resident DWG [test/unit-testing/add_test.c:127-128]().
*   **Entity Logic**: Calls specialized add functions like `dwg_add_LINE()`, `dwg_add_TEXT()`, and `dwg_add_LWPOLYLINE()` [test/unit-testing/add_test.c:139-158]().
*   **Complex Entities**: Tests block insertions (`dwg_add_INSERT`) and attribute definitions (`dwg_add_ATTRIB`) [test/unit-testing/add_test.c:205-227]().

Sources: [test/unit-testing/add_test.c:68-227]()

## Data Flow: DynAPI Testing

The following diagram illustrates how the Dynamic API is tested using generated code to bridge the gap between static C structures and runtime field access.

```mermaid
flowchart LR
    subgraph "Generation Phase"
        Spec["dwg.spec"] --> GenScript["gen-dynapi.pl"]
        DwgH["dwg.h"] --> GenScript
        GenScript --> DynApiC["dynapi.c<br>(Metadata Tables)"]
        GenScript --> DynApiTestC["dynapi_test.c<br>(Comparison Logic)"]
    end

    subgraph "Execution Phase"
        DynApiTestC --> ReadDWG["dwg_read_file()"]
        ReadDWG --> Comp["Comparison Engine"]
        Comp -- "Direct Access" --> Struct["Dwg_Data.header_vars"]
        Comp -- "Dynamic Access" --> DynFunc["dwg_dynapi_header_value()"]
        DynFunc -- "Lookup" --> DynApiC
    end
```
Sources: [src/gen-dynapi.pl:1-110](), [test/unit-testing/dynapi_test.c:84-112](), [src/dynapi.c:38-140]()

## Test Runners and Automation

LibreDWG uses shell scripts to orchestrate complex test sequences:

*   **`dynapi_test_all.sh`**: Runs the `dynapi_test` executable against a battery of sample files (e.g., `example_2000.dwg`, `example_2018.dwg`) to ensure API stability across DWG versions [test/unit-testing/dynapi_test.c:124-145]().
*   **`unit_testing_all.sh`**: A master script that executes the full suite of unit tests, including `bits_test`, `decode_test`, `encode_test`, and `add_test`.
*   **`dxf_test.c`**: Specifically compares internal DWG values against expected DXF output using the `unknown_dxf` table populated from `alldxf_0.inc` and `alldxf_1.inc` [test/unit-testing/dxf_test.c:46-52]().

Sources: [test/unit-testing/dynapi_test.c:115-176](), [test/unit-testing/dxf_test.c:46-52]()

---

# Page: Format Conversion Testing

# Format Conversion Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dxf-check](dxf-check)
- [dxfb-check](dxfb-check)
- [examples/compare_dxfb.py](examples/compare_dxfb.py)
- [json-check](json-check)
- [oda](oda)
- [programs/alive.test.in](programs/alive.test.in)
- [programs/dxf.test.in](programs/dxf.test.in)
- [programs/json.test.in](programs/json.test.in)
- [programs/svg.test.in](programs/svg.test.in)
- [test/Makefile.am](test/Makefile.am)
- [test/test-data/2000/entities-2d.scr](test/test-data/2000/entities-2d.scr)
- [test/test-data/2000/entities-3d.scr](test/test-data/2000/entities-3d.scr)
- [test/test-data/example_2000.dwg](test/test-data/example_2000.dwg)
- [test/test-data/example_2000.dxf](test/test-data/example_2000.dxf)
- [test/test-data/example_2004.dwg](test/test-data/example_2004.dwg)
- [test/test-data/example_2004.dxf](test/test-data/example_2004.dxf)
- [test/test-data/example_2007.dwg](test/test-data/example_2007.dwg)
- [test/test-data/example_2007.dxf](test/test-data/example_2007.dxf)
- [test/test-data/example_2010.dwg](test/test-data/example_2010.dwg)
- [test/test-data/example_2010.dxf](test/test-data/example_2010.dxf)
- [test/test-data/example_2013.dwg](test/test-data/example_2013.dwg)
- [test/test-data/r10/entities.scr](test/test-data/r10/entities.scr)
- [test/test-data/r10/tmp_line.scr](test/test-data/r10/tmp_line.scr)
- [test/test-data/r11/entities-2d.scr](test/test-data/r11/entities-2d.scr)
- [test/test-data/r11/entities-3d.scr](test/test-data/r11/entities-3d.scr)
- [test/test-data/r2.10/block.scr](test/test-data/r2.10/block.scr)
- [test/test-data/r2.10/entities.scr](test/test-data/r2.10/entities.scr)
- [test/test-data/r2.6/dim.scr](test/test-data/r2.6/dim.scr)
- [test/test-data/r2.6/entities.scr](test/test-data/r2.6/entities.scr)
- [test/xmlsuite/Makefile.am](test/xmlsuite/Makefile.am)
- [test/xmlsuite/check.py](test/xmlsuite/check.py)
- [test/xmlsuite/common.c](test/xmlsuite/common.c)
- [test/xmlsuite/helper.py](test/xmlsuite/helper.py)
- [test/xmlsuite/newxml.py](test/xmlsuite/newxml.py)
- [test/xmlsuite/testsuite.c](test/xmlsuite/testsuite.c)
- [test/xmlsuite/txttoxml.py](test/xmlsuite/txttoxml.py)

</details>



This document describes the format conversion testing system in LibreDWG, which verifies the library's ability to accurately convert DWG files to other formats and back. These tests ensure that conversion preserves drawing data integrity across format transformations. For information about low-level unit testing, see [Unit Testing](6.1).

## Overview of Testing Approach

LibreDWG supports converting between DWG and various other formats, including DXF, JSON, and SVG. The format conversion testing system verifies these conversions through:

1.  **Roundtrip testing**: Converting from DWG to another format and back to DWG, then comparing the results.
2.  **External validation**: Using third-party tools (primarily ODA FileConverter) to verify conversion results.
3.  **Format-specific validation**: Testing specific characteristics of each supported format.
4.  **XML Validation Suite**: A specialized suite comparing LibreDWG output against AutoCAD-generated XML baselines.

The testing framework prioritizes complete data preservation during format conversion, with special emphasis on entity structure and geometric accuracy.

Sources: [json-check:1-6](), [dxf-check:1-6](), [dxfb-check:1-5](), [programs/alive.test.in:18-30](), [test/xmlsuite/testsuite.c:13-19]()

## Testing Architecture

The format conversion testing in LibreDWG is built around a series of shell scripts and specialized C/Python programs that automate the testing process. These tools leverage the command-line utilities to perform conversions and validate results.

```mermaid
flowchart TD
    subgraph "Test Scripts"
        json_check["json-check (DWG→JSON→DWG)"]
        dxf_check["dxf-check (DWG→DXF→DWG)"]
        dxfb_check["dxfb-check (DWG→DXFB→DWG)"]
        alive_test["alive.test (All programs)"]
        json_test["json.test (JSON support)"]
        dxf_test["dxf.test (DXF support)"]
        xml_suite["xmlsuite (check.py + testsuite)"]
    end

    subgraph "Test Input Data"
        sample_files["Sample DWG Files (test/test-data/)"]
        sample_files --> json_check
        sample_files --> dxf_check
        sample_files --> dxfb_check
        sample_files --> alive_test
        sample_files --> json_test
        sample_files --> dxf_test
        sample_files --> xml_suite
    end

    subgraph "LibreDWG Tools"
        dwgread["dwgread"]
        dwgwrite["dwgwrite"]
        dwg2dxf["dwg2dxf"]
        dxf2dwg["dxf2dwg"]
        testsuite_c["testsuite.c (libxml2 based)"]
    end

    json_check --> dwgread
    json_check --> dwgwrite
    dxf_check --> dwg2dxf
    dxf_check --> dxf2dwg
    xml_suite --> testsuite_c

    subgraph "External Validation"
        oda["ODAFileConverter / TeighaFileConverter"]
    end

    json_check --> oda
    dxf_check --> oda
    dxfb_check --> oda
    
    subgraph "Validation Methods"
        entity_count["Entity Count Comparison"]
        structural_comp["Structural Log Diffing"]
        xml_diff["XML Attribute Matching"]
    end

    json_check --> entity_count
    json_check --> structural_comp
    xml_suite --> xml_diff
```
*Figure: Format Conversion Testing Architecture*

Sources: [json-check:1-75](), [dxf-check:1-75](), [dxfb-check:1-75](), [programs/alive.test.in:33-159](), [test/xmlsuite/check.py:35-58](), [test/xmlsuite/testsuite.c:21-28]()

## Roundtrip Testing Process

Roundtrip testing is a key component of LibreDWG's conversion testing strategy. It verifies that a DWG file can be converted to another format and back to DWG without losing critical information.

```mermaid
sequenceDiagram
    participant Input as "Original DWG"
    participant Conv1 as "dwgread / dwg2dxf"
    participant Int as "Intermediate (JSON/DXF/DXFB)"
    participant Conv2 as "dwgwrite / dxf2dwg"
    participant Output as "Resultant DWG"
    participant Log as "log Utility"
    participant Validator as "Diff/Validation"
    
    Input->>Conv1: Convert
    Conv1->>Int: Generate
    Int->>Conv2: Convert Back
    Conv2->>Output: Generate
    
    Input->>Log: Extract Metadata (log1)
    Output->>Log: Extract Metadata (log2)
    
    Log->>Validator: diff -bu log1 log2
    Validator->>Validator: Filter unstable entities
```
*Figure: Roundtrip Testing Process Flow*

Sources: [json-check:69-114](), [dxf-check:73-139](), [dxfb-check:50-123]()

### JSON Roundtrip Testing

The JSON roundtrip testing (`json-check`) verifies DWG to JSON conversion and back. The script performs:

1.  Conversion of DWG to JSON using `./json` (dwgread wrapper) with `-m` (minjson) flag [json-check:72]().
2.  Conversion of the resulting `.min.json` back to DWG using `./dwg` (dwgwrite wrapper) [json-check:76]().
3.  Validation:
    *   Comparing entity counts extracted from log files via `grep -E '^Add entity'` [json-check:116-117]().
    *   Comparing object counts via `grep -E '^Add object'` [json-check:125-126]().
    *   Using `diff -bu0 -I'\[[0-9]\+\]'` to ignore handle differences [json-check:118]().

### DXF and DXFB Roundtrip Testing

The DXF (`dxf-check`) and DXFB (`dxfb-check`) scripts verify ASCII and Binary DXF conversions respectively.
*   **DXF**: Uses `dwg2dxf` and `dxf2dwg` [dxf-check:77-111]().
*   **DXFB**: Uses `dwg2dxf -b` for binary output [dxfb-check:54]().
*   **Structural Diffing**: The scripts use a sophisticated diffing approach that ignores volatile fields like `objref` or `found:` [dxf-check:138](). It also filters out entities known to be unstable or currently converted to other types (e.g., `WIPEOUT` converted to `POINT`) [dxf-check:148-150]().

## XML Test Suite

The XML suite (`test/xmlsuite/`) provides high-fidelity validation by comparing LibreDWG's internal representation against AutoCAD's COM/ActiveX properties.

### Component Interaction
*   **testsuite.c**: A C program using `libxml2` to traverse a `Dwg_Data` structure and emit XML nodes for entities like `IAcadLine`, `IAcadArc`, and `IAcadCircle` [test/xmlsuite/testsuite.c:32-68]().
*   **check.py**: Orchestrates the test by running `testsuite` on DWG files and comparing the output against baseline XML files in `test/test-data/` [test/xmlsuite/check.py:36-58]().
*   **helper.py**: Contains `xmlprocess()`, which calculates a matching percentage between "ideal" (AutoCAD) and "practical" (LibreDWG) XML attributes [test/xmlsuite/helper.py:71-166]().

```mermaid
flowchart LR
    dwg_file["DWG File"] --> testsuite_c["testsuite.c (LibreDWG)"]
    testsuite_c --> practical_xml["practical.xml"]
    
    baseline_txt["AutoCAD .txt Export"] --> txttoxml_py["txttoxml.py"]
    txttoxml_py --> ideal_xml["ideal.xml"]
    
    practical_xml --> helper_py["helper.py (xmlprocess)"]
    ideal_xml --> helper_py
    
    helper_py --> result["Match Percentage & Diff Report"]
```
*Figure: XML Suite Data Flow*

Sources: [test/xmlsuite/testsuite.c:14-28](), [test/xmlsuite/check.py:60-74](), [test/xmlsuite/helper.py:155-166]()

## Validation Methods

### Structural Comparison and Filtering
The testing system performs detailed diffs of log outputs but must account for non-deterministic or unstable data. Key filters include:
*   **Unstable Entities**: `ARC_DIMENSION`, `HELIX`, `SECTIONOBJECT`, and `WIPEOUT` are often excluded from strict diffs [dxf-check:150]().
*   **Handle Variance**: Handle values (e.g., `[1A2]`) are ignored using regex patterns in `diff` or `sed` [json-check:118](), [programs/json.test.in:62-63]().

### External Validation with ODA
LibreDWG uses `ODAFileConverter` (or the older `TeighaFileConverter`) to verify that the files it generates are actually readable by the industry-standard SDK.
*   **Logic**: If `ODAFileConverter` exists, the scripts attempt to convert the LibreDWG-generated file (e.g., a roundtripped DXF) into a DWG of a specific version (e.g., `ACAD2000`) [dxf-check:98-101]().
*   **Failure Detection**: The script checks for the existence of `.err` files generated by the ODA tool [dxf-check:102-106]().

Sources: [json-check:90-101](), [dxf-check:91-108](), [oda:84-95]()

## Test Data and Coverage

The suite utilizes a massive collection of test data organized by DWG version [test/Makefile.am:9-215]().

| Format Version | Sample Files | Key Features Tested |
| :--- | :--- | :--- |
| **R2.x - R11** | `r2.10/entities.dwg`, `r11/entities-3d.dwg` | Legacy bitstream, simple entities. |
| **R13 - R14** | `example_r13.dwg`, `example_r14.dwg` | R13-R2000 section layout, classes. |
| **2000 - 2018** | `2000/Arc.dwg`, `2018/example.dwg` | Modern object map, compression, complex entities. |

Sources: [test/Makefile.am:9-215](), [programs/json.test.in:22-26](), [programs/dxf.test.in:131-150]()

## Conclusion

The format conversion testing system provides a multi-layered validation strategy. By combining internal roundtrip checks with external ODA validation and high-fidelity XML comparisons, LibreDWG ensures that its conversion pipeline remains robust across the wide variety of DWG versions and entity types.

Sources: [json-check](), [dxf-check](), [test/xmlsuite/check.py]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/dynapi.texi](doc/dynapi.texi)
- [examples/ACAD_EVALUATION_GRAPH.pi](examples/ACAD_EVALUATION_GRAPH.pi)
- [examples/alldwg.inc](examples/alldwg.inc)
- [examples/alldxf_0.inc](examples/alldxf_0.inc)
- [examples/alldxf_1.inc](examples/alldxf_1.inc)
- [examples/alldxf_2.inc](examples/alldxf_2.inc)
- [examples/log_unknown.pl](examples/log_unknown.pl)
- [examples/log_unknown_dxf.pl](examples/log_unknown_dxf.pl)
- [examples/unknown.c](examples/unknown.c)
- [examples/unknown.pi](examples/unknown.pi)
- [include/dwg.h](include/dwg.h)
- [src/dwg.spec](src/dwg.spec)
- [src/dynapi.c](src/dynapi.c)
- [src/dynapi.h](src/dynapi.h)
- [src/gen-dynapi.pl](src/gen-dynapi.pl)
- [test/unit-testing/dynapi_test.c](test/unit-testing/dynapi_test.c)
- [test/unit-testing/dynapi_test.c.in](test/unit-testing/dynapi_test.c.in)

</details>



This page covers advanced technical aspects of the LibreDWG library, focusing on the methodologies used to handle the proprietary and undocumented nature of the DWG format. It serves as a high-level entry point for developers looking to understand the internal reverse engineering pipeline, complex entity structures, and security infrastructure.

## DWG Reverse Engineering

LibreDWG uses a sophisticated toolchain to decode undocumented portions of the DWG format. This process involves collecting binary data from "unknown" objects and matching them against known values from DXF exports.

*   **Bitstream Matching:** The `unknown.c` engine attempts to find the most likely bit-level representation for fields by comparing raw DWG streams with DXF values. [examples/unknown.c:13-28]()
*   **Data Collection:** Scripts like `log_unknown.pl` and `log_unknown_dxf.pl` gather binary data into include files (`alldwg.inc`, `alldxf_*.inc`) to build a corpus for analysis. [examples/log_unknown_dxf.pl:1-33]()
*   **Constraint Solving:** Picat models (`.pi` files) are used to mathematically solve the packing of fields within a bitstream, ensuring that the proposed structure fits the total bit count and matches known values. [examples/unknown.pi:1-30]()

For details, see [DWG Reverse Engineering](#7.1).

## DWG Entity Structure

Entities are the graphical building blocks of a DWG file. LibreDWG separates these into a multi-layered structure to handle version-specific data and common properties.

*   **Subclasses and Handles:** Entities are often composed of multiple subclasses (e.g., `AcDbText`). Handle data manages the relationships between objects via `FIELD_HANDLE` macros. [src/dwg.spec:29-45]()
*   **Class Dispatcher:** The library uses `classes.inc` to manage object types and their stability levels, ensuring that the decoder knows which structure to instantiate for a given object type.
*   **API Macros:** `dwg_api.c` provides macros for safe casting and retrieval of entity-specific fields, abstracting the underlying bit-level storage.

For details, see [DWG Entity Structure](#7.2).

## Header Variables

The DWG header contains global settings and variables that define the environment of the drawing (e.g., `ANGBASE`, `CLAYER`).

*   **Specification Files:** Header variables are defined in `.spec` files, including `header_variables.spec` and version-specific files like `header_variables_r11.spec`. [doc/dynapi.texi:5-10]()
*   **Dynamic Access:** The `Dwg_DYNAPI_field` tables allow these variables to be accessed by name at runtime, bridging the gap between the static C structs and dynamic tools. [src/dynapi.c:39-50]()

For details, see [Header Variables](#7.3).

## Fuzzing and Security

To ensure robustness against malformed or malicious files, LibreDWG integrates a comprehensive fuzzing infrastructure.

*   **Fuzzing Engines:** The library supports AFL++ via `dwgfuzz.c` (using a persistent loop for performance) and LLVM LibFuzzer via `llvmfuzz.c`.
*   **Safety Limits:** The codebase enforces strict limits (e.g., `MAX_NUM`, `MAX_SIZE_T`) to prevent Denial of Service (DoS) attacks caused by integer overflows or excessive memory allocation requests in corrupted files.
*   **CI Integration:** Continuous fuzzing is performed via OSS-Fuzz, with configurations maintained in `cifuzz.yml`.

For details, see [Fuzzing and Security](#7.4).

## Advanced Architecture Overview

The following diagram illustrates how the reverse engineering tools and dynamic API bridge the gap between the binary format and the code entities used by developers.

### From Binary Stream to Code Entities
```mermaid
flowchart TD
    subgraph "Natural Language / Format Space"
        A["DWG Binary Stream"]
        B["DXF Group Codes"]
    end

    subgraph "Analysis Space"
        C["unknown.c"]
        D["log_unknown_dxf.pl"]
        E["Picat Solver (.pi)"]
    end

    subgraph "Code Entity Space"
        F["dwg.spec (Field Definitions)"]
        G["dynapi.c (Metadata Tables)"]
        H["Dwg_Object (Runtime Struct)"]
    end

    A --> C
    B --> D
    D --> C
    C --> E
    E --> F
    F --> G
    G --> H
```
Sources: [examples/unknown.c:13-30](), [src/gen-dynapi.pl:1-20](), [src/dynapi.c:15-30]()

### Dynamic API Field Resolution
```mermaid
flowchart LR
    subgraph "API Request"
        direction LR
        Req["'ACADMAINTVER'"]
    end

    subgraph "Dwg_DYNAPI_field Lookup"
        Table["_dwg_header_variables_fields"]
        Match["{ name: 'ACADMAINTVER', offset: OFF(...), type: 'RC' }"]
    end

    subgraph "Memory Access"
        Struct["struct _dwg_header_variables"]
        Val["BITCODE_RC Value"]
    end

    Req --> Table
    Table --> Match
    Match --> Struct
    Struct --> Val
```
Sources: [src/dynapi.c:39-41](), [test/unit-testing/dynapi_test.c:110-115]()

## Advanced Data Types
LibreDWG uses a specialized type system (`BITCODE_*`) to handle the varying bit-widths found in DWG files.

| Type | Description | C Typedef |
| :--- | :--- | :--- |
| `BITCODE_BS` | BitShort (usually 16-bit) | `uint16_t` |
| `BITCODE_BL` | BitLong (usually 32-bit) | `uint32_t` |
| `BITCODE_BD` | BitDouble (64-bit compressed) | `double` |
| `BITCODE_RD` | Raw Double (64-bit IEEE) | `double` |
| `BITCODE_TV` | Text Value (null-terminated) | `char*` |
| `BITCODE_TU` | Text Unicode (UTF-16) | `dwg_wchar_t*` |

Sources: [include/dwg.h:120-150](), [include/dwg.h:176-210]()

---
**Sources:**
- [examples/unknown.c:13-50]()
- [examples/log_unknown_dxf.pl:1-50]()
- [src/dynapi.c:15-50]()
- [include/dwg.h:89-230]()
- [src/dwg.spec:25-60]()

---

# Page: DWG Reverse Engineering

# DWG Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ACAD_EVALUATION_GRAPH.pi](examples/ACAD_EVALUATION_GRAPH.pi)
- [examples/alldwg.inc](examples/alldwg.inc)
- [examples/alldxf_0.inc](examples/alldxf_0.inc)
- [examples/alldxf_1.inc](examples/alldxf_1.inc)
- [examples/alldxf_2.inc](examples/alldxf_2.inc)
- [examples/alldxf_ACAD_EVALUATION_GRAPH.inc](examples/alldxf_ACAD_EVALUATION_GRAPH.inc)
- [examples/alldxf_ACAD_TABLE.inc](examples/alldxf_ACAD_TABLE.inc)
- [examples/alldxf_ACDBDETAILVIEWSTYLE.inc](examples/alldxf_ACDBDETAILVIEWSTYLE.inc)
- [examples/alldxf_ACDBSECTIONVIEWSTYLE.inc](examples/alldxf_ACDBSECTIONVIEWSTYLE.inc)
- [examples/alldxf_ACDB_ALDIMOBJECTCONTEXTDATA_CLASS.inc](examples/alldxf_ACDB_ALDIMOBJECTCONTEXTDATA_CLASS.inc)
- [examples/alldxf_ACDB_BLKREFOBJECTCONTEXTDATA_CLASS.inc](examples/alldxf_ACDB_BLKREFOBJECTCONTEXTDATA_CLASS.inc)
- [examples/alldxf_ACDB_LEADEROBJECTCONTEXTDATA_CLASS.inc](examples/alldxf_ACDB_LEADEROBJECTCONTEXTDATA_CLASS.inc)
- [examples/alldxf_ACDB_MLEADEROBJECTCONTEXTDATA_CLASS.inc](examples/alldxf_ACDB_MLEADEROBJECTCONTEXTDATA_CLASS.inc)
- [examples/alldxf_ACDB_MTEXTATTRIBUTEOBJECTCONTEXTDATA_CLASS.inc](examples/alldxf_ACDB_MTEXTATTRIBUTEOBJECTCONTEXTDATA_CLASS.inc)
- [examples/alldxf_ACDB_MTEXTOBJECTCONTEXTDATA_CLASS.inc](examples/alldxf_ACDB_MTEXTOBJECTCONTEXTDATA_CLASS.inc)
- [examples/alldxf_ACDB_TEXTOBJECTCONTEXTDATA_CLASS.inc](examples/alldxf_ACDB_TEXTOBJECTCONTEXTDATA_CLASS.inc)
- [examples/alldxf_ARC_DIMENSION.inc](examples/alldxf_ARC_DIMENSION.inc)
- [examples/alldxf_ATTDEF.inc](examples/alldxf_ATTDEF.inc)
- [examples/alldxf_DATALINK.inc](examples/alldxf_DATALINK.inc)
- [examples/alldxf_EXTRUDEDSURFACE.inc](examples/alldxf_EXTRUDEDSURFACE.inc)
- [examples/alldxf_MATERIAL.inc](examples/alldxf_MATERIAL.inc)
- [examples/alldxf_MESH.inc](examples/alldxf_MESH.inc)
- [examples/alldxf_MULTILEADER.inc](examples/alldxf_MULTILEADER.inc)
- [examples/alldxf_PLANESURFACE.inc](examples/alldxf_PLANESURFACE.inc)
- [examples/alldxf_PLOTSETTINGS.inc](examples/alldxf_PLOTSETTINGS.inc)
- [examples/alldxf_RAPIDRTRENDERSETTINGS.inc](examples/alldxf_RAPIDRTRENDERSETTINGS.inc)
- [examples/alldxf_REVOLVEDSURFACE.inc](examples/alldxf_REVOLVEDSURFACE.inc)
- [examples/alldxf_SUN.inc](examples/alldxf_SUN.inc)
- [examples/alldxf_SWEPTSURFACE.inc](examples/alldxf_SWEPTSURFACE.inc)
- [examples/alldxf_TABLESTYLE.inc](examples/alldxf_TABLESTYLE.inc)
- [examples/alldxf_VISUALSTYLE.inc](examples/alldxf_VISUALSTYLE.inc)
- [examples/bd-unknown.inc](examples/bd-unknown.inc)
- [examples/log_unknown.pl](examples/log_unknown.pl)
- [examples/log_unknown_dxf.pl](examples/log_unknown_dxf.pl)
- [examples/unknown.c](examples/unknown.c)
- [examples/unknown.pi](examples/unknown.pi)
- [examples/unstable.pm](examples/unstable.pm)

</details>



This page explains the technical implementation of the reverse engineering pipeline in LibreDWG. The project uses a multi-stage process to decode proprietary DWG entities by matching binary bitstreams against DXF counterparts, solving constraints using Picat, and generating structural include files.

## Reverse Engineering Data Flow

The reverse engineering process bridges the gap between raw binary data (DWG) and human-readable field definitions (DXF). The pipeline uses scripts to collect data from logs, matches them against DXF values, and attempts to solve the bit-level layout.

```mermaid
graph TD
    subgraph "Data Collection"
        A["DWG Logs (Unhandled/Unstable)"] --> B["log_unknown.pl"]
        B --> C["alldwg.inc (Raw Binary)"]
        D["DXF Examples"] --> E["log_unknown_dxf.pl"]
        C --> E
        E --> F["alldxf_*.inc (Mapped Fields)"]
    end

    subgraph "Constraint Solving"
        F --> G["unknown.c (Matching Engine)"]
        F --> H["Picat Solver (*.pi)"]
        G --> I["Field Hypotheses"]
        H --> I
    end

    subgraph "Implementation"
        I --> J["dwg.spec / entities.spec"]
    end

    node_unknown_c["examples/unknown.c"]
    node_log_pl["examples/log_unknown.pl"]
    node_log_dxf_pl["examples/log_unknown_dxf.pl"]
    
    G -.-> node_unknown_c
    B -.-> node_log_pl
    E -.-> node_log_dxf_pl
```
**Diagram: Reverse Engineering Pipeline Architecture**
Sources: [examples/unknown.c:13-28](), [examples/log_unknown.pl:1-12](), [examples/log_unknown_dxf.pl:3-12]()

## Data Collection and Mapping

The process begins by running LibreDWG tools (like `dwgread`) with high logging levels. When the parser encounters an "Unhandled" or "Unstable" class, it logs the raw `UNKNOWN_BITS` [examples/log_unknown.pl:9-10]().

### log_unknown.pl
This script parses library logs to extract the binary `unknown_bits` or `unknown_rest` [examples/log_unknown.pl:49-50](). It identifies:
- **Object/Entity Name**: Extracted from warning logs [examples/log_unknown.pl:24-27]().
- **Handle**: The unique identifier in the DWG [examples/log_unknown.pl:42-44]().
- **Bitstream**: The actual hex data [examples/log_unknown.pl:49-56]().

### log_unknown_dxf.pl
This script correlates the binary data in `alldwg.inc` with equivalent fields in a DXF file [examples/log_unknown_dxf.pl:8-9](). It searches for the same object name and handle in the DXF and generates a structured list of likely fields [examples/log_unknown_dxf.pl:18-31]().

Sources: [examples/log_unknown.pl:20-58](), [examples/log_unknown_dxf.pl:3-33]()

## The unknown.c Bitstream Engine

The `unknown.c` program is a specialized tool for finding the most likely field types for unknown entities [examples/unknown.c:17-18](). It attempts to "bit-write" known values from DXF into a `Bit_Chain` using different `BITCODE` types to see which one matches the binary pattern found in the DWG [examples/unknown.c:21-22]().

### Key Decoding Functions
The engine tests various bit-encodings for a given DXF value:

| Function | Bitcode Type | Description |
| :--- | :--- | :--- |
| `bits_TV` | `BITS_TV` | Pre-R2007 Text Value [examples/unknown.c:107-112]() |
| `bits_TU` | `BITS_TU` | R2007+ Unicode Text [examples/unknown.c:114-122]() |
| `bits_BD` | `BITS_BD` | Bit Double (Compressed) [examples/unknown.c:184-212]() |
| `bits_BS` | `BITS_BS` | Bit Short (16-bit) [examples/unknown.c:233-238]() |
| `bits_BL` | `BITS_BL` | Bit Long (32-bit) [examples/unknown.c:240-246]() |
| `bits_H` | `BITS_H` | Handle Reference [examples/unknown.c:266-282]() |

### Implementation Logic
1. **Load Include Files**: It includes `alldxf_0.inc`, `alldxf_1.inc`, and `alldxf_2.inc` which contain the raw data and DXF field mappings [examples/unknown.c:52-59]().
2. **Value Matching**: It uses `bit_write_*` functions to serialize DXF values into a temporary buffer and compares the resulting bits against the DWG bitstream [examples/unknown.c:107-282]().
3. **Hardcoded BD Values**: Since `BD` (Bit Double) values can be difficult to match due to floating-point precision, the system uses a lookup table `bd-unknown.inc` for known problematic values [examples/unknown.c:101-105](), [examples/bd-unknown.inc:1-10]().

Sources: [examples/unknown.c:107-282](), [examples/bd-unknown.inc:1-50]()

## Constraint Solving with Picat

For complex entities where simple matching fails, LibreDWG uses the **Picat constraint solver**. This handles the "field packing problem"—finding a sequence of fields that perfectly fills the bitstream without overlaps or gaps [examples/unknown.pi:3-15]().

### Solver Logic (`unknown.pi`)
The solver models the bitstream as a string `S` and the possible fields as structs with associated bit patterns [examples/unknown.pi:31-40]().
- **Fixed Finds**: If a field's bit pattern appears only once in the stream, it is marked as `fixed` [examples/unknown.pi:42-44]().
- **Distribution**: If multiple identical values (e.g., several `0` bits) exist, the solver distributes them across available positions [examples/unknown.pi:49-61]().
- **Hole Detection**: The solver identifies "holes" (unassigned bits) and suggests probable types based on length (e.g., 64 bits likely indicates an `RD` double) [examples/unknown.pi:92-113](), [examples/unknown.pi:139-140]().

### Entity Examples
The file `ACAD_EVALUATION_GRAPH.pi` shows a concrete example of the solver being applied to a complex object, defining the bitstream `S` and the expected `Fields` (e.g., `H330`, `BL96`) [examples/ACAD_EVALUATION_GRAPH.pi:7-23]().

Sources: [examples/unknown.pi:1-141](), [examples/ACAD_EVALUATION_GRAPH.pi:1-47]()

## The Include File Strategy

The reverse engineering data is managed through a set of generated `.inc` files in the `examples/` directory.

- **`alldwg.inc`**: Contains the raw DWG data: Object Name, Log File, Handle, Hex Bits, and Bit Size [examples/alldwg.inc:1-5]().
- **`alldxf_0.inc`**: Provides the binary bytes as C strings for the `unknown.c` engine [examples/alldxf_0.inc:4-10]().
- **`alldxf_1.inc`**: Includes individual entity-specific files (e.g., `alldxf_ACAD_TABLE.inc`) [examples/alldxf_1.inc:4-10]().
- **`alldxf_2.inc`**: Maps the entries in the `unknown_dxf` array to their respective field structures [examples/alldxf_2.inc:4-15]().
- **`unstable.pm`**: A Perl module listing class names that are currently considered unstable, debugging-only, or unhandled, which triggers the logging of unknown bits during parsing [examples/unstable.pm:15-134]().

```mermaid
classDiagram
    class unknown_dxf {
        +char* name
        +char* dxf_file
        +unsigned int handle
        +char* bytes
        +int num_bits
        +unknown_field* fields
    }
    class unknown_field {
        +int code
        +char* value
        +char* bits
        +int type
        +char* name
    }
    unknown_dxf --* unknown_field : "contains"
```
**Diagram: C Structure Mapping for Unknown Data**
Sources: [examples/unknown.c:52-56](), [examples/alldxf_EXTRUDEDSURFACE.inc:4-6]()

## Summary of Key Files

| File Path | Role |
| :--- | :--- |
| `examples/unknown.c` | Main C engine for bitstream matching [examples/unknown.c:14-28]() |
| `examples/log_unknown.pl` | Extracts raw binary from logs into `alldwg.inc` [examples/log_unknown.pl:9-10]() |
| `examples/log_unknown_dxf.pl` | Maps DXF values to binary into `alldxf_*.inc` [examples/log_unknown_dxf.pl:8-9]() |
| `examples/unknown.pi` | Picat solver for bitstream packing [examples/unknown.pi:5-15]() |
| `examples/unstable.pm` | Registry of entities requiring reverse engineering [examples/unstable.pm:5-6]() |

Sources: [examples/unknown.c:1-28](), [examples/log_unknown.pl:1-15](), [examples/log_unknown_dxf.pl:1-33](), [examples/unknown.pi:1-20](), [examples/unstable.pm:1-10]()

---

# Page: DWG Entity Structure

# DWG Entity Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/dwg.i](bindings/dwg.i)
- [include/dwg_api.h](include/dwg_api.h)
- [src/classes.c](src/classes.c)
- [src/classes.h](src/classes.h)
- [src/classes.inc](src/classes.inc)
- [src/common_entity_data.spec](src/common_entity_data.spec)
- [src/common_entity_handle_data.spec](src/common_entity_handle_data.spec)
- [src/dwg_api.c](src/dwg_api.c)
- [src/dxfclasses.c](src/dxfclasses.c)
- [src/dxfclasses.in](src/dxfclasses.in)
- [src/objects.c](src/objects.c)
- [src/objects.in](src/objects.in)
- [src/objects.inc](src/objects.inc)
- [test/unit-testing/Makefile.am](test/unit-testing/Makefile.am)

</details>



This document details the structure of entities within DWG files as implemented in LibreDWG. It covers the distinction between entities and objects, common data fields, handle resolution, the class dispatcher system, and the API macros used for data retrieval.

## Entity Fundamentals

In the DWG format, an **Entity** is a graphical object that resides in a Space (Model Space or Paper Space). This is distinct from an **Object**, which is a non-graphical database element (e.g., a Layer, a Style, or a Dictionary).

### Entity vs. Object Hierarchy

In LibreDWG, both entities and objects are encapsulated within a `Dwg_Object` structure. The `supertype` field determines the classification.

```mermaid
graph TD
    subgraph "Code Entity Space"
        D_OBJ["Dwg_Object"]
        D_DATA["Dwg_Data"]
        D_OBJ_TIO["Dwg_Object_TIO tio"]
    end

    subgraph "Natural Language Space"
        DWG["DWG File"]
        DWG --> Elements["Drawing Elements"]
        Elements --> ENT["Entities (Graphical)"]
        Elements --> OBJ["Objects (Non-graphical)"]
    end

    D_DATA -- "contains array of" --> D_OBJ
    D_OBJ -- "supertype == DWG_SUPERTYPE_ENTITY" --> ENT
    D_OBJ -- "supertype == DWG_SUPERTYPE_OBJECT" --> OBJ
    D_OBJ -- "holds data in" --> D_OBJ_TIO
    D_OBJ_TIO -- "union member" --> ENT_STRUCT["tio.entity (Dwg_Object_Entity)"]
    D_OBJ_TIO -- "union member" --> OBJ_STRUCT["tio.object (Dwg_Object_Object)"]
```
Sources: [include/dwg.h:367-371](), [src/dwg_api.c:1113-1142]()

## Common Entity Data

Every entity shares a set of common fields defined by the DWG specification. LibreDWG separates these into non-handle data (geometry/attributes) and handle data (relationships).

### Common Non-Handle Fields
Defined in `common_entity_data.spec`, these fields include:
* **Layer**: Reference to the `LAYER` object.
* **Color**: Entity color (index or TrueColor).
* **Linetype**: Reference to the `LTYPE` object.
* **Entmode**: Determines if the entity is in Model Space (0), Paper Space (1), or a Block (2).

Sources: [src/common_entity_data.spec:22-118]()

### Common Handle Data
Defined in `common_entity_handle_data.spec`, these fields manage the object graph:
* **Owner**: The handle of the parent (usually a `BLOCK_RECORD`).
* **Reactors**: A list of handles to objects that are notified of changes.
* **XDictionary**: Handle to an extension dictionary for metadata.

Sources: [src/common_entity_handle_data.spec:22-56]()

## Class Dispatcher and Stability

Entities with type codes > 500 are handled by the dynamic class dispatcher. This system uses `classes.inc` to map DXF names to internal C structures and functions.

### Stability Levels
LibreDWG classifies entity support into four levels:
1. **STABLE**: Fully supported and tested.
2. **UNSTABLE**: Partially implemented; may lose data on roundtrip.
3. **DEBUGGING**: Experimental; used for reverse engineering.
4. **UNHANDLED**: Parsed as a `PROXY_ENTITY`.

```mermaid
graph LR
    DISP["classes.inc Dispatcher"]
    ACTION["ACTION (decode/encode/print)"]
    KLASS["Dwg_Class* klass"]
    
    DISP --> STABLE["STABLE_CLASS"]
    DISP --> UNSTABLE["UNSTABLE_CLASS"]
    DISP --> UNHANDLED["UNHANDLED_CLASS"]
    
    STABLE -- "Calls" --> FUNC["DWG_FUNC_N(action, name)"]
    UNSTABLE -- "Logs Warning & Calls" --> FUNC
    UNHANDLED -- "Returns" --> ERR["DWG_ERR_UNHANDLEDCLASS"]
```
Sources: [src/classes.inc:28-59](), [src/classes.inc:61-162](), [src/classes.c:119-140]()

## EED and XDATA

**Extended Entity Data (XDATA)** and **Enhanced Entity Data (EED)** allow applications to attach custom metadata to entities. 
* XDATA is organized by `APPID`.
* LibreDWG stores these in the `eed` field of the `Dwg_Object_Entity` or `Dwg_Object_Object` structures.

Sources: [include/dwg.h:375-498](), [src/dwg_api.c:1158-1160]()

## API Macros and Retrieval

LibreDWG provides a robust API in `dwg_api.c` for casting and retrieving entity-specific fields.

### Casting Macros
The API uses helper functions to safely cast a generic `Dwg_Object` to a specific entity type:
* `dwg_object_to_entity(obj)`: Returns the `Dwg_Object_Entity` pointer.
* `dwg_ent_to_object(ent)`: Reverse cast from the specific entity struct to the generic object container.

Sources: [src/dwg_api.c:1135-1142](), [include/dwg_api.h:135-143]()

### Dynamic API (DynAPI)
The DynAPI allows field access via string names, bypassing the need for compile-time type knowledge. It uses the `Dwg_DYNAPI_field` metadata tables.

| Function | Purpose |
| :--- | :--- |
| `dwg_dynapi_entity_value` | Retrieves a field value by string name. |
| `dwg_dynapi_entity_set_value` | Sets a field value by string name. |
| `dwg_dynapi_entity_utf8text` | Retrieves text fields converted to UTF-8. |

Sources: [include/dwg_api.h:128-132](), [src/dwg_api.c:146-183](), [bindings/dwg.i:89-97]()

### Entity Retrieval Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant API as dwg_api.c
    participant Dyn as dynapi.c
    participant Data as Dwg_Object

    App->>API: dwg_get_TEXT(obj, "height", &val)
    API->>Dyn: dwg_dynapi_entity_value(obj, "TEXT", "height", out, NULL)
    Dyn->>Data: offset lookup in Dwg_DYNAPI_field
    Data-->>App: return double height
```
Sources: [src/dwg_api.c:168-183](), [include/dwg_api.h:103-104]()

---

# Page: Header Variables

# Header Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/2ndheader.spec](src/2ndheader.spec)
- [src/appinfo.spec](src/appinfo.spec)
- [src/auxheader.spec](src/auxheader.spec)
- [src/header.spec](src/header.spec)
- [src/header_variables.spec](src/header_variables.spec)
- [src/header_variables_dxf.spec](src/header_variables_dxf.spec)
- [src/header_variables_r11.spec](src/header_variables_r11.spec)
- [src/objfreespace.spec](src/objfreespace.spec)
- [src/security.spec](src/security.spec)
- [src/summaryinfo.spec](src/summaryinfo.spec)
- [src/template.spec](src/template.spec)

</details>



Header variables store global drawing settings and default values for entities in a DWG file. In LibreDWG, these are represented by the `Dwg_Header_Variables` structure within `Dwg_Data`. The system is heavily spec-driven, using specialized files to define the binary and textual layout of these variables across different versions.

## Core Architecture and Data Flow

The processing of header variables is split across several specifications based on the file version and the target format (DWG vs DXF).

```mermaid
graph TD
    subgraph "Spec-Driven Pipeline"
        HS["header.spec<br/>(File Structure)"]
        HVS["header_variables.spec<br/>(R13+ Binary)"]
        HV11["header_variables_r11.spec<br/>(Pre-R13 Binary)"]
        HVDXF["header_variables_dxf.spec<br/>(DXF Format)"]
        AUX["auxheader.spec / 2ndheader.spec<br/>(Redundant Headers)"]
    end

    subgraph "Data Structures"
        DD["Dwg_Data"]
        DHV["Dwg_Header_Variables"]
    end

    DD --> DHV
    HS -.->|defines| DHV
    HVS -.->|decodes/encodes| DHV
    HV11 -.->|decodes/encodes| DHV
    HVDXF -.->|out_dxf| DHV
```

Sources: [src/header.spec:24-48](), [src/header_variables.spec:42-127](), [src/header_variables_r11.spec:23-52]()

## Header Specifications

### 1. File Header (`header.spec`)
This file defines the initial metadata at the start of the DWG bitstream. It includes the maintenance version, codepage, and section locators.
- **Pre-R13**: Focuses on `numentity_sections` and start/size offsets for entities, blocks, and extras [src/header.spec:24-48]().
- **R13-R2000**: Handles `thumbnail_address` and `codepage` [src/header.spec:49-62]().
- **R2004+**: Manages encrypted header addresses and security information [src/header.spec:72-99]().

### 2. Header Variables (R13+) (`header_variables.spec`)
This is the primary specification for modern DWG files. It maps variables to bitcodes and group codes.
- **Unit Ratios**: Handles conversion ratios for meters, inches, etc. [src/header_variables.spec:49-65]().
- **Flags**: Boolean flags like `ORTHOMODE`, `FILLMODE`, and `REGENMODE` [src/header_variables.spec:116-123]().
- **Handles**: References to tables like `VX_TABLE_RECORD` (current view) [src/header_variables.spec:101-105]().

### 3. Pre-R13 Variables (`header_variables_r11.spec`)
Older DWG versions (R10, R11) use a different fixed-length or partially variable structure.
- **View Settings**: Variables like `VIEWCTR`, `VIEWSIZE`, and `SNAPMODE` [src/header_variables_r11.spec:36-38]().
- **Legacy Color**: `CECOLOR` is often handled as a raw short (index) rather than a complex color object [src/header_variables_r11.spec:79-84]().
- **Layer Colors**: R1.1 specific vectors for layer colors [src/header_variables_r11.spec:85-92]().

### 4. DXF Header (`header_variables_dxf.spec`)
Defines how header variables are serialized into DXF group codes.
- **Mapping**: Associates `$LTSCALE` with code 40, `$CLAYER` with code 8, etc [src/header_variables_dxf.spec:99-113]().
- **Summary Info**: Maps properties like `TITLE`, `AUTHOR`, and `COMMENTS` from the `summaryinfo` struct into the DXF header [src/header_variables_dxf.spec:40-48]().

## Auxiliary and Secondary Headers

Modern DWG files (R13+) often contain redundant or auxiliary header information to ensure file integrity and support "SaveAs" functionality.

| Spec File | Purpose | Key Fields |
|-----------|---------|------------|
| `2ndheader.spec` | Redundant header for R13-R2000 | `num_sections`, `num_handles`, `HANDSEED` [src/2ndheader.spec:21-65]() |
| `auxheader.spec` | Auxiliary info for R2000+ | `numsaves`, `plot_stamp`, `TDCREATE` [src/auxheader.spec:43-60]() |
| `summaryinfo.spec` | Document metadata | `TITLE`, `AUTHOR`, `KEYWORDS`, `num_props` [src/summaryinfo.spec:41-55]() |
| `appinfo.spec` | Application-specific data | `appinfo_name`, `version_checksum`, `product_info` [src/appinfo.spec:21-54]() |
| `template.spec` | DWT Template data | `description`, `MEASUREMENT` [src/template.spec:21-22]() |

Sources: [src/2ndheader.spec:21-65](), [src/auxheader.spec:21-75](), [src/summaryinfo.spec:21-61](), [src/appinfo.spec:21-74]()

## Data Structure Association

The following diagram bridges the gap between the binary specification macros and the `Dwg_Data` C structure.

```mermaid
classDiagram
    class "Dwg_Data" {
        +Dwg_Header_Variables header_vars
        +Dwg_SummaryInfo summaryinfo
        +Dwg_Header header
    }
    class "Dwg_Header_Variables" {
        +BITCODE_BD LTSCALE
        +BITCODE_H CLAYER
        +BITCODE_3BD INSBASE
    }
    class "FIELD_BD" {
        <<macro>>
        name: LTSCALE
        dxf: 40
    }
    class "FIELD_HANDLE" {
        <<macro>>
        name: CLAYER
        dxf: 8
    }

    "Dwg_Data" *-- "Dwg_Header_Variables"
    "Dwg_Header_Variables" .. "FIELD_BD" : defined by
    "Dwg_Header_Variables" .. "FIELD_HANDLE" : defined by
```

Sources: [src/header_variables.spec:231-235](), [src/header_variables_r11.spec:74-75](), [src/header_variables_dxf.spec:109-113]()

## Special Handling Logic

### Timezone and Timer Adjustments
In `header_variables_r11.spec`, the decoder performs automatic timezone adjustments for `TDUCREATE` and `TDUUPDATE` if they are missing in the source file, calculating offsets using `tm_offset()` [src/header_variables_r11.spec:199-211]().

### Menu Extensions
The `MENU` variable can be split across `MENU` and `MENUEXT` fields. The decoder logic in `header_variables_r11.spec` concatenates these strings into a single buffer [src/header_variables_r11.spec:163-170]().

### Free Space Management
The `objfreespace.spec` manages the `AcDb:ObjFreeSpace` section, which tracks the number of handles and the `TDUPDATE` timestamp, ensuring that the file knows the "high water mark" for object creation [src/objfreespace.spec:21-30]().

Sources: [src/header_variables_r11.spec:163-211](), [src/objfreespace.spec:21-42]()

---

# Page: Fuzzing and Security

# Fuzzing and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cifuzz.yml](.github/workflows/cifuzz.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/oda.yml](.github/workflows/oda.yml)
- [clang-cl-msvc.cmake](clang-cl-msvc.cmake)
- [examples/dwgfuzz.c](examples/dwgfuzz.c)
- [examples/llvmfuzz.c](examples/llvmfuzz.c)
- [programs/dwg2SVG.c](programs/dwg2SVG.c)
- [programs/dwg2dxf.c](programs/dwg2dxf.c)
- [programs/dwg2ps.c](programs/dwg2ps.c)
- [programs/dwgbmp.c](programs/dwgbmp.c)
- [programs/dwglayers.c](programs/dwglayers.c)
- [programs/dwgread.c](programs/dwgread.c)
- [programs/dwgrewrite.c](programs/dwgrewrite.c)
- [programs/dwgwrite.c](programs/dwgwrite.c)
- [programs/dxf2dwg.c](programs/dxf2dwg.c)
- [programs/dxfwrite.c](programs/dxfwrite.c)
- [src/common.c](src/common.c)
- [src/common.h](src/common.h)

</details>



LibreDWG implements a multi-layered security and robustness strategy to handle potentially malformed or malicious DWG/DXF files. Given the complexity of the DWG format and its bit-stream nature, the codebase utilizes safety limits to prevent Denial of Service (DoS) attacks and maintains extensive fuzzing infrastructure to identify memory corruption vulnerabilities.

## Safety Limits and DoS Protection

The library enforces strict bounds on allocations and loop iterations to mitigate resource exhaustion attacks from "zip bombs" or malformed bit-streams that specify impossibly large counts for objects or strings.

### Key Constants
The following limits are defined in `src/common.h` and used throughout the decoding pipeline:

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `MAX_NUM` | `0xFFFE` | Limits the number of vector elements in bit-stream reads [src/common.h:60-60](). |
| `MAX_SIZE_T` | `0xFFFE` | General upper bound for size-related calculations [src/common.h:63-63](). |
| `MAX_SIZE_BUF` | `0x10000000000` (ASAN) | Maximum buffer size for memory allocations, adjusted when AddressSanitizer is active [src/common.h:69-71](). |

### Implementation
These constants are primarily used in the bit-reading macros and the `Bit_Chain` logic to ensure that a corrupted file cannot trigger a massive `malloc` or an infinite loop during entity decoding.

Sources: [src/common.h:58-73]()

---

## Fuzzing Infrastructure

LibreDWG integrates several fuzzing engines to exercise the decoding (`dwg_decode`, `dwg_read_dxf`, `dwg_read_json`) and encoding (`dwg_encode`) paths.

### AFL++ Persistent Loop (`dwgfuzz.c`)
The library provides dedicated support for AFL++ (American Fuzzy Lop) using its persistent mode for high-performance fuzzing. This avoids the overhead of `fork()` by running multiple test cases within a single process execution.

*   **Logic**: The fuzzer initializes the environment via `__AFL_INIT()` and enters a loop using `__AFL_LOOP(10000)` [programs/dwgrewrite.c:105-109]().
*   **Data Flow**: Test cases are read from shared memory via `__AFL_FUZZ_TESTCASE_BUF` [programs/dwgrewrite.c:112-113]().
*   **Round-trip Testing**: The fuzzer often performs a full cycle: `decode -> encode -> decode` to ensure structural integrity and catch regressions in both directions [programs/dwgrewrite.c:132-142]().

### LLVM LibFuzzer Integration (`llvmfuzz.c`)
The `llvmfuzz.c` utility provides an entry point for LLVM's LibFuzzer. It is designed to be format-agnostic, detecting the input type (DWG, DXF, or JSON) based on file headers [examples/llvmfuzz.c:86-120]().

*   **Format Detection**:
    *   **DWG**: Triggered if the buffer starts with "AC" [examples/llvmfuzz.c:86-87]().
    *   **JSON**: Triggered if the buffer starts with "{" [examples/llvmfuzz.c:95-96]().
    *   **DXF**: Default fallback [examples/llvmfuzz.c:110-113]().
*   **Safety**: The fuzzer uses `enforce_null_termination` to prevent buffer over-reads in string-parsing functions like `strtol` [examples/llvmfuzz.c:49-69]().

### OSS-Fuzz and CIFuzz
LibreDWG is integrated into Google's **OSS-Fuzz** project. This is automated via GitHub Actions using the `cifuzz.yml` workflow, which runs fuzz tests on every pull request to catch vulnerabilities before they are merged.

**Fuzzing Architecture Diagram**
The following diagram illustrates the relationship between the fuzzing entry points and the core library functions.

```mermaid
graph TD
    subgraph "Fuzzing Engines"
        AFL["AFL++ (__AFL_LOOP)"]
        LF["LibFuzzer (LLVMFuzzerTestOneInput)"]
    end

    subgraph "Code Entities (programs/dwgrewrite.c & examples/llvmfuzz.c)"
        AFL_INIT["__AFL_INIT()"]
        CASE_BUF["__AFL_FUZZ_TESTCASE_BUF"]
        NULL_TERM["enforce_null_termination()"]
    end

    subgraph "Core API (src/)"
        DECODE["dwg_decode() / dwg_read_dxf()"]
        ENCODE["dwg_encode()"]
        FREE["dwg_free()"]
    end

    AFL --> AFL_INIT
    AFL_INIT --> CASE_BUF
    CASE_BUF --> DECODE
    
    LF --> NULL_TERM
    NULL_TERM --> DECODE
    
    DECODE --> ENCODE
    ENCODE --> FREE
```
Sources: [programs/dwgrewrite.c:92-151](), [examples/llvmfuzz.c:44-221](), [programs/dwgwrite.c:118-176]()

---

## Security Data Flow: Malformed Input Handling

The system is designed to fail gracefully when encountering `DWG_ERR_CRITICAL` or higher. The following diagram maps the natural language "Security Validation" to the specific code entities that perform these checks.

```mermaid
graph LR
    subgraph "Input Stream"
        RAW["Raw Bytes (Bit_Chain)"]
    end

    subgraph "Validation Logic"
        BIT_R["bit_read_BS() / bit_read_BL()"]
        LIMITS["MAX_NUM / MAX_SIZE_T"]
        SAN["AddressSanitizer (HAVE_ASAN)"]
    end

    subgraph "Code Entities"
        BC["Bit_Chain (src/dwg.h)"]
        ERR["DWG_ERR_CRITICAL (src/dwg.h)"]
        DEC["dwg_decode (src/decode.c)"]
    end

    RAW --> BC
    BC --> BIT_R
    BIT_R -- "Check Bounds" --> LIMITS
    LIMITS -- "On Overflow" --> ERR
    DEC -- "Stop on" --> ERR
    SAN -- "Detects" --> ERR
```

### Sanitizers and CI Integration
The CI pipeline (`.github/workflows/main.yml`) explicitly enables several security-focused build configurations:
*   **AddressSanitizer (ASAN)**: Enabled via `CFLAGS="-fsanitize=address"` to detect use-after-free and buffer overflows [ .github/workflows/main.yml:31-31]().
*   **UndefinedBehaviorSanitizer (UBSAN)**: Enabled via `CFLAGS="-fsanitize=undefined"` to catch integer overflows and alignment issues [ .github/workflows/main.yml:37-37]().
*   **CodeQL**: Static analysis is performed to identify potential security vulnerabilities in the C source code [ .github/workflows/codeql-analysis.yml]().

Sources: [src/common.h:58-73](), [ .github/workflows/main.yml:24-38](), [examples/llvmfuzz.c:88-92]()

---

## Security Summary Table

| Feature | Code Entity / File | Description |
| :--- | :--- | :--- |
| **Fuzz Entry** | `LLVMFuzzerTestOneInput` | Entry point for LibFuzzer and OSS-Fuzz [examples/llvmfuzz.c:72](). |
| **Memory Safety** | `MAX_SIZE_BUF` | Prevents excessive allocations that bypass OS limits [src/common.h:69](). |
| **Loop Safety** | `MAX_NUM` | Prevents infinite loops in bit-stream vector decoding [src/common.h:60](). |
| **Leak Detection** | `__asan_default_options` | Configures ASAN to ignore known non-critical leaks during fuzzing [programs/dxf2dwg.c:108-114](). |
| **Traceability** | `LIBREDWG_TRACE` | Environment variable to enable verbose logging for debugging crashes [programs/dwgread.c:164-171](). |

Sources: [src/common.h:58-73](), [examples/llvmfuzz.c:72-221](), [programs/dxf2dwg.c:107-114](), [programs/dwgread.c:164-171]()

---

# Page: Examples and Usage

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dwgadd.c](examples/dwgadd.c)
- [examples/dwgadd.example](examples/dwgadd.example)
- [examples/dwgadd.example_r10](examples/dwgadd.example_r10)
- [examples/dwgadd.example_r11](examples/dwgadd.example_r11)
- [examples/dwgadd.example_r1_4](examples/dwgadd.example_r1_4)
- [examples/dwgadd.example_r2_10](examples/dwgadd.example_r2_10)
- [examples/dwgadd_test.sh.in](examples/dwgadd_test.sh.in)
- [examples/load_dwg.c](examples/load_dwg.c)
- [examples/load_dwg.py](examples/load_dwg.py)

</details>



This page documents how to use the LibreDWG library in applications, showing various examples of both API usage and the command-line utilities that come with the package. For a detailed reference of the LibreDWG API, see [DWG Entity Structure](#7.2).

## Library Integration

Before using LibreDWG in your applications, you need to include the appropriate headers and link against the library.

### Including Headers

To access LibreDWG interface elements, include its header file in your C code:

```c
#include <dwg.h>
```

For the simplified API, you can also include:

```c
#include <dwg_api.h>
```

### Linking

When linking your application, specify `-lredwg`:

```
$ gcc -o myapp myapp.c -lredwg
```

For autotools-based projects, you can add the following to your `Makefile.am`:

```
AM_LDFLAGS += -lredwg
```

Note that the shared object library is named `libredwg` (with a system-specific extension like `.so`), but the linking flag is `-lredwg` without the "lib" prefix.

Sources: [examples/load_dwg.c:38-39]()

## Core Workflow

The typical workflow when using LibreDWG follows these steps:

```mermaid
flowchart TD
    subgraph "Reading DWG Files"
        A["Initialize Dwg_Data"] --> B["Call dwg_read_file()"]
        B --> C["Access data via Dwg_Data structure"]
        C --> D["Iterate through objects/entities"]
        D --> E["Process specific data"]
    end
    
    subgraph "Writing DWG Files"
        F["Initialize or modify Dwg_Data"] --> G["Setup object structures"]
        G --> H["Call dwg_write_file()"]
    end
    
    subgraph "Format Conversion"
        I["Read input format"] --> J["Process data"]
        J --> K["Write output format"]
    end
```

Sources: [examples/load_dwg.c:159-201](), [examples/dwgadd.c:158-240]()

## Reading and Processing DWG Files

Reading DWG files involves decoding the binary format into a `Dwg_Data` structure, which you can then navigate to access various elements of the drawing. For more detailed information on entity iteration and field access, see [Reading and Processing DWG Data](#8.2).

### Basic DWG Reading

The following example shows the basic pattern for reading a DWG file:

```c
#include <dwg.h>

int main(int argc, char *argv[])
{
    Dwg_Data dwg;
    int error;
    
    // Initialize the Dwg_Data structure
    memset(&dwg, 0, sizeof(Dwg_Data));
    
    // Read the DWG file
    error = dwg_read_file(argv[1], &dwg);
    if (error >= DWG_ERR_CRITICAL) {
        fprintf(stderr, "Error reading DWG file: %s\n", argv[1]);
        return 1;
    }
    
    // Process the data...
    
    // Free allocated memory when done
    dwg_free(&dwg);
    return 0;
}
```

### Navigating the DWG Structure

After reading a DWG file, you can navigate its structure to access entities in model space, paper space, or blocks.

```mermaid
classDiagram
    class "Dwg_Data" {
        +header
        +num_objects
        +object[]
        +header_vars
    }
    
    class "Dwg_Object" {
        +fixedtype
        +tio
    }
    
    class "Dwg_Entity_TEXT" {
        +text_value
        +ins_pt
    }
    
    "Dwg_Data" -- "Dwg_Object" : object[i]
    "Dwg_Object" -- "Dwg_Entity_TEXT" : tio.entity->tio.TEXT
```

The `load_dwg.c` example demonstrates iterating through the object array to find and modify specific entities:

```c
for (i = 0; i < dwg.num_objects; i++)
  {
    if (dwg.object[i].fixedtype == DWG_TYPE_TEXT)
      {
        Dwg_Entity_TEXT *_obj = dwg.object[i].tio.entity->tio.TEXT;
        // Access fields like _obj->ins_pt or _obj->text_value
      }
  }
```

Sources: [examples/load_dwg.c:159-183](), [examples/load_dwg.py:33-37]()

## Creating and Modifying DWG Files

LibreDWG provides several ways to create or modify DWG files, including programmatic API calls and the `dwgadd` utility. For a deep dive into creating entities and the script format, see [Creating and Modifying DWG Files](#8.1).

### Creating/Modifying Using the API

To modify a file, you read it, use `dwg_add_ENTITY` functions or direct structure manipulation, and then call `dwg_write_file`.

```c
// Adding a fingerprint text entity to model space
Dwg_Object_BLOCK_HEADER *hdr = dwg_get_block_header (dwg, &error);
Dwg_Entity_TEXT *ent = dwg_add_TEXT (hdr, text, pt, height);
if (ent) {
    ent->horiz_alignment = HORIZ_ALIGNMENT_RIGHT;
}
```

### Using the dwgadd Utility

The `dwgadd` utility interprets a domain-specific language to add entities. It supports reading existing DWGs/DXFs and appending new data.

```
# Example dwgadd commands
point (2 0 0)
text "test" (0.0 1.0 0.0) 8
line (0 1 0) (1 1 0)
circle (0.0 1.0 0.0) 0.5
```

Usage:
```bash
$ dwgadd -o output.dwg input.txt
```

Sources: [examples/load_dwg.c:74-103](), [examples/dwgadd.c:13-16](), [examples/dwgadd.example:1-26]()

## Python Usage

LibreDWG provides Python bindings via SWIG, allowing high-level access to the library's functionality.

```python
from libredwg import Dwg_Data, dwg_read_file, Dwg_Object_Array_getitem

a = Dwg_Data()
error = dwg_read_file("example.dwg", a)

for i in range(0, a.num_objects):
    obj = Dwg_Object_Array_getitem(a.object, i)
    print(f"Type: {obj.type}")
```

Sources: [examples/load_dwg.py:3-37]()

## Command-line Tools Overview

LibreDWG includes several command-line tools for conversion and inspection:

| Tool | Purpose | Primary Files |
|------|---------|---------------|
| `dwgadd` | Programmatic creation via script | [examples/dwgadd.c]() |
| `dwgread` | Reads and converts DWG to other formats | [programs/dwgread.c]() |
| `dwgwrite` | Writes DWG from other formats | [programs/dwgwrite.c]() |
| `dwg2dxf` | Specialized DWG to DXF converter | [programs/dwg2dxf.c]() |

### Version Support in Tools
The `dwgadd` tool allows targeting specific DWG versions using the `--as` or `-a` flag.

```mermaid
flowchart LR
    Script["dwgadd script"] --> Tool["dwgadd -a version"]
    Tool --> R2000["AC1015 (R2000)"]
    Tool --> R14["AC1014 (R14)"]
    Tool --> R11["AC1009 (R11)"]
    Tool --> R2_10["AC2.10 (R2.10)"]
```

Sources: [examples/dwgadd.c:127-145](), [examples/dwgadd_test.sh.in:112-132]()

## Summary of Child Pages

For more specific implementation details, please refer to the following child pages:

*   **[Creating and Modifying DWG Files](#8.1)**: Detailed guide on the `dwg_add_*` API, `dwg_write_file`, and the `dwgadd` script syntax.
*   **[Reading and Processing DWG Data](#8.2)**: Comprehensive coverage of `dwg_read_file`, entity iteration techniques, the Dynamic API (DynAPI), and Python binding usage.

Sources: [examples/dwgadd.c:1-50](), [examples/load_dwg.c:1-40]()

---

# Page: Creating and Modifying DWG Files

# Creating and Modifying DWG Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [README](README)
- [TODO](TODO)
- [doc/LibreDWG.texi](doc/LibreDWG.texi)
- [examples/dwgadd.1](examples/dwgadd.1)
- [examples/dwgadd.5](examples/dwgadd.5)
- [examples/dwgadd.c](examples/dwgadd.c)
- [examples/dwgadd.example](examples/dwgadd.example)
- [examples/dwgadd.example_r10](examples/dwgadd.example_r10)
- [examples/dwgadd.example_r11](examples/dwgadd.example_r11)
- [examples/dwgadd.example_r1_4](examples/dwgadd.example_r1_4)
- [examples/dwgadd.example_r2_10](examples/dwgadd.example_r2_10)
- [examples/dwgadd_test.sh.in](examples/dwgadd_test.sh.in)

</details>



This document explains how to programmatically create new DWG files and modify existing ones using LibreDWG. It covers the C API, the Dynamic API for field access, and the `dwgadd` command-line tool.

## Overview of DWG Creation and Modification

LibreDWG provides three primary methods for creating and modifying DWG files:

1.  **Direct C API**: Low-level functions for creating entities and manipulating properties directly in the `Dwg_Data` structure.
2.  **Dynamic API (DynAPI)**: A version-independent field access system that allows setting properties by string name at runtime.
3.  **Command language interface (`dwgadd`)**: A text-based scripting tool that interprets instructions to build or edit drawings.

```mermaid
flowchart TD
    subgraph "DWG Creation Approaches"
        direction TB
        C_API["C API: dwg_add_LINE, dwg_add_Document"] --> dwg["Dwg_Data"]
        DynAPI["DynAPI: dwg_dynapi_entity_set_value"] --> dwg
        CmdLang["dwgadd: parse script"] --> dwg
    end
    
    subgraph "Core Data Flow"
        dwg --> header["Set Header Variables (HEADER.VIEWSIZE, etc.)"]
        header --> entities["Add Entities (LINE, TEXT, ARC)"]
        entities --> modify["Resolve Handles (dwg_find_tablehandle)"]
        modify --> write["dwg_write_file"]
    end
```
Sources: [examples/dwgadd.c:13-17](), [src/dwg_api.c:1-50](), [include/dwg_api.h:1-50]()

## Initializing a New DWG File

To create a new DWG file, you must initialize a `Dwg_Data` structure. This structure acts as the container for all drawing data, including header variables, table records, and entities.

### C API Initialization
The function `dwg_add_Document` initializes a `Dwg_Data` object with the required internal structures (like `BLOCK_CONTROL` and `LAYER_CONTROL`) for a specific version.

```c
Dwg_Data dwg;
dwg_add_Document(&dwg, R_2000); // Initialize as R2000
```

### Script Initialization
In a `dwgadd` script, the version is set using the `version` keyword. If not specified, it defaults to R2000.

```text
version 2000
HEADER.VIEWSIZE = 1.2345
```

Sources: [examples/dwgadd.c:163-164](), [examples/dwgadd.5:95-100](), [src/dwg_api.c:110-150]()

## Adding Entities and Objects

Entities (graphical) and Objects (non-graphical) are added to the drawing using version-specific `Add` API functions.

### Graphical Entities
Entities must be added to a `BLOCK_HEADER`, usually the "Model Space".

| Entity Type | Command Language | C API Function |
| :--- | :--- | :--- |
| **Line** | `line (0 0 0) (1 1 0)` | `dwg_add_LINE(dwg, block)` |
| **Circle** | `circle (0 0 0) 5.0` | `dwg_add_CIRCLE(dwg, block)` |
| **Text** | `text "Hello" (0 0 0) 2.5` | `dwg_add_TEXT(dwg, block)` |
| **Arc** | `arc (0 0 0) 5.0 0 3.14` | `dwg_add_ARC(dwg, block)` |

### Block and Attribute Workflow
Creating a block involves starting a `block` definition, adding entities, and ending with `endblk`. This creates a `BLOCK_HEADER` and associated `BLOCK`/`ENDBLK` entities.

```text
block "MY_BLOCK"
  line (0 0 0) (10 10 0)
  attdef 8 0 "Prompt" (0 0 0) "TAG" "Default"
endblk
insert (5 5 0) "MY_BLOCK" 1 1 1 0
```

Sources: [examples/dwgadd.example:14-19](), [examples/dwgadd.5:137-148](), [src/dwg_api.c:200-350]()

## The Dynamic API (DynAPI)

The Dynamic API allows developers to set fields without knowing the exact structure offset at compile time. This is critical for version-agnostic code.

```mermaid
flowchart LR
    subgraph "DynAPI Resolution"
        Input["Field Name: 'rotation'"] --> Search["Gperf Hash Lookup"]
        Search --> Field["Dwg_DYNAPI_field"]
        Field --> Access["Apply Offset to Struct Pointer"]
    end
```

### Field Modification Examples
In `dwgadd`, fields are resolved via `dwg_find_tablehandle` if a string name is provided for a handle field.

```c
// C API example for setting rotation on a TEXT entity
BITCODE_BD rotation = 1.57; // Radians
dwg_dynapi_entity_set_value(ent, "TEXT", "rotation", &rotation, 0);
```

```text
# dwgadd example: Setting properties by name
line.layer = "FOO"
text.height = 10.0
```

Sources: [NEWS:14-17](), [examples/dwgadd.c:41-45](), [src/dwg_api.c:400-450]()

## Modifying Existing DWG Files

LibreDWG supports reading a file, modifying it, and writing it back.

1.  **Read**: Use `dwg_read_file`.
2.  **Modify**: Use DynAPI or direct struct access.
3.  **Write**: Use `dwg_write_file`.

### Handling Handle References
When modifying or adding entities that reference other objects (like Layers or Linetypes), handles must be resolved. The `dwgadd` tool uses `dwg_find_tablehandle` to resolve names like `"FOO"` to the correct handle for the `layer` field.

```mermaid
sequenceDiagram
    participant App as Application
    participant API as dwg_api.c
    participant Data as Dwg_Data
    
    App->>API: dwg_add_LINE(dwg, model_space)
    API->>Data: Allocate Dwg_Object
    App->>API: dwg_find_tablehandle(dwg, "LAYER_NAME", "LAYER")
    API-->>App: Return BITCODE_H (Handle)
    App->>Data: Set line->layer = handle
```

Sources: [NEWS:14-17](), [examples/dwgadd.c:51-58](), [src/dwg_api.c:450-500]()

## Version Support and Limitations

| Format | Write Support | Notes |
| :--- | :--- | :--- |
| **R2004 (AC1018)** | **Supported** | Now produces compressed, encrypted section headers and LZ77 object data. |
| **R2000 (AC1015)** | **Supported** | Stable for both API and `dwgadd`. |
| **R2007 (AC1021)** | **WIP** | Writing R2007 is currently not implemented; defaults to R2004 or older. |
| **R2010-R2018** | **Limited** | Writing may still lead to CRC errors in some cases. |

Sources: [NEWS:8-10](), [README:13-18](), [doc/LibreDWG.texi:132-135]()

## Command-Line Usage: `dwgadd`

The `dwgadd` tool is used to create DWG/DXF files from a script.

**Usage:**
`dwgadd [-v[0-9]] [--as rNNNN] [-o outfile] addfile`

**Common Options:**
*   `--as rNNNN`: Save as a specific version (e.g., `r2000`, `r2004`).
*   `--dxf`: Write ASCII DXF instead of DWG.
*   `--json`: Write JSON representation.

Sources: [examples/dwgadd.c:88-92](), [examples/dwgadd.c:127-130](), [examples/dwgadd.1:23-32]()

---

# Page: Reading and Processing DWG Data

# Reading and Processing DWG Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/Makefile.am](bindings/Makefile.am)
- [bindings/dwg.i](bindings/dwg.i)
- [bindings/perl/.gitignore](bindings/perl/.gitignore)
- [bindings/perl/MANIFEST](bindings/perl/MANIFEST)
- [bindings/perl/t/0_basic.t](bindings/perl/t/0_basic.t)
- [bindings/python/Makefile.am](bindings/python/Makefile.am)
- [build-aux/swig_python.patch](build-aux/swig_python.patch)
- [examples/load_dwg.c](examples/load_dwg.c)
- [examples/load_dwg.py](examples/load_dwg.py)
- [include/dwg_api.h](include/dwg_api.h)
- [m4/ax_pkg_swig.m4](m4/ax_pkg_swig.m4)
- [m4/ax_python_devel.m4](m4/ax_python_devel.m4)
- [m4/ax_swig_python.m4](m4/ax_swig_python.m4)
- [src/classes.c](src/classes.c)
- [src/classes.inc](src/classes.inc)
- [src/dwg_api.c](src/dwg_api.c)
- [src/objects.inc](src/objects.inc)
- [test/unit-testing/Makefile.am](test/unit-testing/Makefile.am)

</details>



This page describes how to read and navigate through DWG data using the LibreDWG library, focusing on the practical aspects of extracting and working with information contained in DWG files. For information about creating or modifying DWG files, see [Creating and Modifying DWG Files](#8.1).

## Overview of DWG Reading Process

The LibreDWG library provides a straightforward workflow for reading and processing DWG files. The main entry point for reading is `dwg_read_file`, which parses the bitstream and populates the `Dwg_Data` structure.

```mermaid
flowchart TD
    DWG["DWG File"] --> |"dwg_read_file()"| DwgData["Dwg_Data struct"]
    DwgData --> |"dwg_get_block_header()"| MSpace["Model Space Header"]
    DwgData --> |"Iterate dwg.object[]"| AllObjs["All Objects/Entities"]
    
    MSpace --> |"get_first_owned_entity()"| Ent1["First Entity"]
    Ent1 --> |"get_next_owned_entity()"| EntN["Next Entities"]
    
    AllObjs --> |"obj->fixedtype"| TypeCheck["Check DWG_TYPE_..."]
    TypeCheck --> |"DWG_TYPE_TEXT"| TextProc["Process TEXT Entity"]
```

Sources:
- [src/dwg_api.c:161-161]()
- [examples/load_dwg.c:161-161]()

## Opening and Reading DWG Files

The `dwg_read_file` function is the primary API for loading DWG data. It handles the multi-stage decoding pipeline, including version-specific section layouts and object map resolution.

### Basic File Reading

```c
Dwg_Data dwg;
memset (&dwg, 0, sizeof (Dwg_Data));
int error = dwg_read_file("example.dwg", &dwg);
if (error > DWG_ERR_CRITICAL) {
    // Handle error
}
```

### Version and API Info
The API provides several functions to query library versioning, which can be used to ensure compatibility with the loaded data.

| Function | Purpose |
|----------|---------|
| `dwg_api_version()` | Returns the `LIBREDWG_VERSION` integer [src/dwg_api.c:102-106]() |
| `dwg_api_version_string()` | Returns `PACKAGE_VERSION` [src/dwg_api.c:97-101]() |
| `is_dwg_entity(name)` | Checks if a string name represents a valid entity [src/dwg_api.c:107-107]() |

Sources:
- [src/dwg_api.c:97-116]()
- [include/dwg_api.h:107-111]()

## Navigating and Iterating Through DWG Content

### Entity Iteration Methods

There are two common ways to process entities: iterating through the global object array or following the ownership tree from a Block Header (like Model Space).

#### 1. Global Iteration
You can loop through `dwg.object[]` and filter by `fixedtype`.

```c
for (BITCODE_BL i = 0; i < dwg.num_objects; i++) {
  if (dwg.object[i].fixedtype == DWG_TYPE_TEXT) {
    Dwg_Entity_TEXT *_obj = dwg.object[i].tio.entity->tio.TEXT;
    // Process text
  }
}
```

#### 2. Ownership Iteration
To process entities in a specific block (e.g., Model Space), use the ownership API.

```c
int error = 0;
Dwg_Object_BLOCK_HEADER *hdr = dwg_get_block_header (dwg, &error);
Dwg_Object* obj = get_first_owned_entity (hdr->parent);
while (obj) {
    // Process obj
    obj = get_next_owned_entity (hdr->parent, obj);
}
```

Sources:
- [examples/load_dwg.c:169-183]()
- [src/dwg_api.c:81-81]()

## Working with the Dynamic API (DynAPI)

The Dynamic API allows access to fields by string name at runtime. This is powered by `Dwg_DYNAPI_field` metadata tables generated from `dwg.h`.

### Key DynAPI Functions

| Function | Description |
|----------|-------------|
| `dwg_dynapi_entity_value` | Retrieves a field value from an entity by name [src/dwg_api.c:128-132]() |
| `dwg_dynapi_header_value` | Retrieves a field from the DWG header [src/dwg_api.c:117-121]() |
| `dwg_dynapi_entity_utf8text` | Gets a text field and converts it to UTF-8 [src/dwg_api.c:172-177]() |

### DynAPI Field Structure
The `Dwg_DYNAPI_field` struct provides metadata about specific fields.

```c
typedef struct dwg_field_name_type_offset {
  const char *const name;    /* field name */
  const char *const type;    /* e.g "RS" for BITCODE_RS */
  const unsigned short size; /* size in bytes */
  const unsigned short offset;
  const unsigned short is_indirect : 1;
  const unsigned short is_malloc : 1;
  const unsigned short is_string : 1;
  const short dxf;
} Dwg_DYNAPI_field;
```

Sources:
- [include/dwg_api.h:90-103]()
- [src/dwg_api.c:128-142]()

## Python Bindings via SWIG

LibreDWG provides Python bindings using SWIG. This allows for high-level scripting of DWG data processing.

### Data Flow: C to Python Space

```mermaid
flowchart LR
    C_API["dwg_api.h / dwg.h"] --> |"SWIG (dwg.i)"| SwgWrap["swig_python.c"]
    SwgWrap --> |"Build"| PyMod["_LibreDWG.so / LibreDWG.py"]
    PyMod --> |"import"| PyScript["User Script"]
    
    subgraph "Python Object Access"
        PyScript --> |"entity.text_value"| DynAccess["Dynamic Attribute Access"]
    end
```

### Usage Example (Python)
The Python module exposes the same structures and constants as the C API.

```python
import LibreDWG

dwg = LibreDWG.Dwg_Data()
LibreDWG.dwg_read_file("test.dwg", dwg)

for i in range(dwg.num_objects):
    obj = dwg.object[i]
    if obj.fixedtype == LibreDWG.DWG_TYPE_TEXT:
        text_ent = obj.tio.entity.tio.TEXT
        print(text_ent.text_value)
```

Sources:
- [bindings/dwg.i:21-34]()
- [bindings/python/Makefile.am:40-45]()

## Type Dispatching and `classes.inc`

When processing entities with types > 500 (custom classes), LibreDWG uses a dynamic class dispatcher defined in `classes.inc`. This system maps DXF names or C++ class names to internal decode/encode functions.

### Dispatcher Macros
The dispatcher uses macros like `STABLE_CLASS` and `UNSTABLE_CLASS` to handle different levels of support for complex objects.

```c
STABLE_CLASS (ACTION, LWPOLYLINE)
STABLE_CLASS (ACTION, HATCH)
UNSTABLE_CLASS (ACTION, MESH)
```

Sources:
- [src/classes.inc:61-105]()
- [src/classes.c:119-140]()

## Common Processing Tasks

### Handling Text Encodings
DWG versions prior to R2007 use codepages, while R2007+ uses UTF-16. The `load_dwg.c` example demonstrates manual handling:

```c
if (dwg->header.version < R_2007) {
    // Standard strcpy for BITCODE_TV
    strcpy (_obj->text_value, text);
} else {
    // Use bit_utf8_to_TU for BITCODE_TU
    _obj->text_value = (BITCODE_TV)bit_utf8_to_TU (text, 0);
}
```

### Identifying Entities vs Objects
The library distinguishes between graphical `entities` and non-graphical `objects`. This is reflected in the `_dwg_type_names_fixed` array.

Sources:
- [examples/load_dwg.c:120-134]()
- [src/classes.c:28-112]()
- [src/objects.inc:20-116]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [README](README)
- [TODO](TODO)
- [bindings/dwg.i](bindings/dwg.i)
- [doc/LibreDWG.texi](doc/LibreDWG.texi)
- [doc/dynapi.texi](doc/dynapi.texi)
- [include/dwg.h](include/dwg.h)
- [include/dwg_api.h](include/dwg_api.h)
- [src/bits.c](src/bits.c)
- [src/bits.h](src/bits.h)
- [src/classes.c](src/classes.c)
- [src/classes.inc](src/classes.inc)
- [src/common.c](src/common.c)
- [src/common.h](src/common.h)
- [src/dec_macros.h](src/dec_macros.h)
- [src/decode.c](src/decode.c)
- [src/decode_r2007.c](src/decode_r2007.c)
- [src/dwg.c](src/dwg.c)
- [src/dwg.spec](src/dwg.spec)
- [src/dwg_api.c](src/dwg_api.c)
- [src/dynapi.c](src/dynapi.c)
- [src/dynapi.h](src/dynapi.h)
- [src/encode.c](src/encode.c)
- [src/free.c](src/free.c)
- [src/gen-dynapi.pl](src/gen-dynapi.pl)
- [src/in_dxf.c](src/in_dxf.c)
- [src/in_dxf.h](src/in_dxf.h)
- [src/in_json.c](src/in_json.c)
- [src/objects.inc](src/objects.inc)
- [src/out_dxf.c](src/out_dxf.c)
- [src/out_dxfb.c](src/out_dxfb.c)
- [src/out_json.c](src/out_json.c)
- [src/print.c](src/print.c)
- [src/spec.h](src/spec.h)
- [test/unit-testing/Makefile.am](test/unit-testing/Makefile.am)
- [test/unit-testing/dynapi_test.c](test/unit-testing/dynapi_test.c)
- [test/unit-testing/dynapi_test.c.in](test/unit-testing/dynapi_test.c.in)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the LibreDWG project. It is intended to help onboarding engineers navigate the complex relationship between the DWG binary format and the internal C implementation.

## Core Data Structures

### Bit_Chain
The fundamental structure used for bit-stream I/O. Unlike standard byte-oriented streams, DWG files are bit-packed. `Bit_Chain` maintains a pointer to the raw buffer and tracks the current bit offset (0-7).

*   **Implementation:** Defined in `include/bits.h`.
*   **Key Fields:**
    *   `chain`: Pointer to the raw memory buffer [src/bits.h:46-46]().
    *   `size`: Total size of the buffer in bytes [src/bits.h:47-47]().
    *   `byte`: Current byte index [src/bits.h:48-48]().
    *   `bit`: Current bit offset within the byte [src/bits.h:49-49]().
*   **Key Functions:** `bit_read_B` (read 1 bit), `bit_write_B` (write 1 bit) [src/bits.c:163-190]().

### Dwg_Data
The top-level container for a decoded DWG file. It holds the header variables, object map, and the array of all objects/entities.

*   **Implementation:** Defined in `include/dwg.h`.
*   **Data Flow:** Passed as the primary state container to `dwg_decode` [src/decode.c:111-112]() and `dwg_encode` [src/encode.c:63-64]().
*   **Key Fields:**
    *   `header_vars`: The `_dwg_header_variables` struct containing global settings like `CLAYER` or `INSBASE` [src/dwg.h:2654-2654]().
    *   `object`: Array of `Dwg_Object` pointers [src/dwg.h:2659-2659]().
    *   `object_map`: A hash table for fast handle-to-object resolution [src/decode.c:127-137]().

### Dwg_Object
A generic wrapper for any DWG entity (geometry) or object (non-graphical data). It contains common metadata like handles and owner relationships.

*   **Implementation:** `struct _dwg_object` in `include/dwg.h`.
*   **Type System:** Uses `fixedtype` to identify the specific entity/object type (e.g., `DWG_TYPE_LINE`) [src/dwg.h:2580-2580]().
*   **Union `tio`:** Contains the actual data pointers, differentiated by `supertype` (Entity vs Object) [src/dwg.h:2604-2608]().

## BITCODE Type System

LibreDWG uses a custom type system to represent the various bit-packed formats found in DWG files. These are defined as `BITCODE_*` typedefs in `include/dwg.h`.

| Type | Description | C Equivalent |
| :--- | :--- | :--- |
| `BS` | Bit Short (2 bytes, little-endian) | `uint16_t` |
| `BL` | Bit Long (4 bytes, little-endian) | `uint32_t` |
| `BD` | Bit Double (8 bytes) | `double` |
| `B`  | Single Bit | `unsigned char` |
| `RC` | Raw Character (1 byte) | `unsigned char` |
| `MC` | Modular Char (Variable length integer) | `int32_t` |
| `UMC`| Unsigned Modular Char | `uint64_t` |
| `H`  | Handle Reference (Pointer to another object) | `Dwg_Object_Ref*` |
| `TV` | Text Value (String) | `char*` |

**Sources:** [include/dwg.h:92-230]()

## Architecture & Logic

### Spec-Driven Pipeline
The majority of the decoding and encoding logic is generated from `.spec` files (e.g., `src/dwg.spec`). These files use macros like `FIELD_BD` or `FIELD_HANDLE` to define the binary layout.

*   **Macro Processing:** During compilation, `dec_macros.h` or `enc_macros.h` are included to turn the spec definitions into actual C code for `decode.c` and `encode.c` [src/decode.c:70-70](), [src/encode.c:123-123]().

### Dynamic API (DynAPI)
The DynAPI allows runtime access to object fields by string name, which is essential for JSON and DXF I/O where field names are dynamic.

*   **Code Generation:** `src/gen-dynapi.pl` parses `include/dwg.h` to generate `src/dynapi.c` [src/dynapi.c:16-19]().
*   **Metadata:** Fields are described in `Dwg_DYNAPI_field` tables, including offsets and types [src/dynapi.c:39-41]().
*   **Key Function:** `dwg_dynapi_entity_set_value` and `dwg_dynapi_entity_value` [src/dwg_api.c:152-182]().

### Natural Language to Code Mapping: Object Access

The following diagram bridges the gap between high-level concepts (Reading a Line) and the internal code entities.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["Read a LINE entity"]
    end

    subgraph "Code Entity Space"
        B["dwg_read_file()"]
        C["Dwg_Data"]
        D["Dwg_Object"]
        E["Dwg_Entity_LINE"]
        F["dwg.spec: DWG_ENTITY(LINE)"]
    end

    A --> B
    B --> C
    C -- "contains" --> D
    D -- "tio.entity->tio.LINE" --> E
    E -- "layout defined by" --> F
```
**Sources:** [src/decode.c:111-112](), [include/dwg.h:2604-2608](), [src/dwg.spec:29-29]()

## Domain Jargon

### Handle
A unique identifier for an object within a DWG file. Unlike memory pointers, handles are persistent across file saves.
*   **Internal Ref:** `BITCODE_H` represents a handle reference [include/dwg.h:236-236]().
*   **Resolution:** Handles are resolved into pointers via `dwg_resolve_handle` or the `object_map` hash [src/decode.c:127-127]().

### Sentinel
A 16-byte fixed binary pattern used to mark the beginning or end of sections (e.g., the Header or Object Map) in the DWG bitstream.
*   **Usage:** Used by the decoder to verify it is at the correct bit position [src/decode.c:198-198]().

### Data Flow: DXF Import

The process of converting an ASCII DXF into the internal `Dwg_Data` structure involves the DynAPI to map group codes to struct members.

```mermaid
graph LR
    subgraph "External Input"
        DXF["ASCII DXF File"]
    end

    subgraph "Processing Logic (in_dxf.c)"
        P["dxf_read_pair()"]
        M["EXPECT_DXF Macro"]
        D["dwg_dynapi_entity_set_value()"]
    end

    subgraph "Memory Model"
        DATA["Dwg_Data"]
    end

    DXF --> P
    P --> M
    M --> D
    D --> DATA
```
**Sources:** [src/in_dxf.c:91-104](), [src/in_dxf.c:125-135](), [src/dwg.c:65-65]()

### Summary Table of Key Files

| File Path | Role |
| :--- | :--- |
| `include/dwg.h` | Primary public API and data structure definitions. |
| `src/bits.c` | Low-level bitstream manipulation. |
| `src/dwg.spec` | The "source of truth" for DWG entity binary layouts. |
| `src/decode.c` | Main decoding entry points for different DWG versions. |
| `src/dynapi.c` | Generated metadata for dynamic field access. |
| `src/dwg_api.c` | High-level C API for application developers. |

**Sources:** [src/decode.c:1-22](), [src/encode.c:1-23](), [src/bits.c:1-20](), [src/dwg_api.c:1-18]()