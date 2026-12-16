<!-- source: DeepWiki mcp.deepwiki.com · repo LibreDWG/libredwg · page 9 Glossary · fetched 2026-11-16 -->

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