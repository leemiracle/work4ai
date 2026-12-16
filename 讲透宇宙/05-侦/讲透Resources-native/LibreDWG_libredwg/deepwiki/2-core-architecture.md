<!-- source: DeepWiki mcp.deepwiki.com · repo LibreDWG/libredwg · page 2 Core Architecture · fetched 2026-11-16 -->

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

