<!-- source: DeepWiki mcp.deepwiki.com · repo milankovo/YaraVM · page 2 IDA Pro Loader (yara_loader.py) · fetched 2026-11-16 -->

# IDA Pro Loader (yara_loader.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yara_loader.py](src/yara_loader.py)

</details>



The `yara_loader.py` file implements the ingestion layer of the YaraVM plugin suite. Its primary responsibility is to identify compiled YARA binaries, parse the YARA arena structure, and map these components into a structured IDA Pro database (IDB). By translating the flat binary into named segments and applying type information, it prepares the environment for the [IDA Pro Processor Module (yara_proc.py)](#3).

## Functional Overview

The loader follows a standard IDA Pro loader lifecycle, beginning with file identification and proceeding to memory mapping and metadata application.

1.  **Identification**: The `accept_file()` function checks for the `YARA` magic header [src/yara_loader.py:57-61]().
2.  **Arena Mapping**: The `load_file()` function parses the `YR_ARENA_FILE_HEADER` to identify the count and location of memory "arenas" [src/yara_loader.py:151-172]().
3.  **Segment Creation**: Each arena is converted into a dedicated IDA segment with appropriate permissions (e.g., `YR_CODE_SECTION` as `CODE`, others as `DATA`) [src/yara_loader.py:191-209]().
4.  **Type Application**: The loader uses the `libyara.til` type library to apply C structures to the newly created segments, making the data human-readable [src/yara_loader.py:217-234]().

### Loader Component Interaction

The following diagram illustrates how the loader's internal functions interact to transform a raw file into a structured database.

**Loader Execution Flow**
```mermaid
graph TD
    subgraph "File Identification"
        A["accept_file()"] --> B{"Magic == 'YARA'?"}
        B -- "Yes" --> C["Return 'yaravm' processor"]
    end

    subgraph "Loading Logic (load_file)"
        D["load_file()"] --> E["Parse Header & Arena Count"]
        E --> F["addSegment() for each Arena"]
        F --> G["file2base() Mapping"]
        G --> H["relocate() loop"]
        H --> I["apply_type_in_segment()"]
    end

    C --> D
```
Sources: [src/yara_loader.py:57-61](), [src/yara_loader.py:151-234]()

## Core Data Structures and Mapping

The loader uses the `ARENAS` enumeration to manage the various sections of a compiled YARA file. These arenas contain everything from the Aho-Corasick transition tables to the actual VM bytecode.

| Arena Constant | Segment Name | Purpose |
| :--- | :--- | :--- |
| `ARENAS.YR_RULES_TABLE` | `YR_RULES_TABLE` | Array of `YR_RULE` structures defining rule metadata. |
| `ARENAS.YR_CODE_SECTION` | `YR_CODE_SECTION` | The primary YARA VM bytecode for rule evaluation. |
| `ARENAS.YR_RE_CODE_SECTION` | `YR_RE_CODE_SECTION` | Specialized bytecode for the YARA RegEx engine. |
| `ARENAS.YR_STRINGS_TABLE` | `YR_STRINGS_TABLE` | Table of `YR_STRING` structures used in pattern matching. |

**Code-to-Entity Mapping: Arena Management**
```mermaid
graph LR
    subgraph "src/yara_loader.py"
        MAP["arena_data_type_mapping"] -- "Maps ID to" --> TYPE["Type String"]
        ARENA_ENUM["ARENAS (IntEnum)"] -- "Defines" --> ID["Arena ID"]
        ARENAS_DICT["arenas {}"] -- "Stores" --> EA["Effective Address (EA)"]
    end

    subgraph "IDA Database (IDB)"
        SEG["idaapi.segment_t"] -- "Represents" --> ID
        ID --> MAP
    end
```
Sources: [src/yara_loader.py:29-54](), [src/yara_loader.py:7-9]()

## Sub-System Summaries

### File Format & Segment Mapping
The YARA format is "arena-based," meaning it consists of multiple contiguous buffers described by a header. The loader parses the `YR_ARENA_FILE_BUFFER` descriptors to determine the size and offset of each section. If an arena is empty in the file, the loader allocates a default scratch space (10,485 bytes) to maintain compatibility with YARA's internal logic.

For details, see [File Format & Segment Mapping](#2.1).

### Relocation System & Type Application
Compiled YARA rules use a relative relocation system. The loader must iterate through the `Relocations` segment and use the `relocate()` function to convert these into absolute 64-bit pointers that IDA can understand. Once addresses are resolved, the loader applies C-style structures (like `YR_NAMESPACE` or `YR_AC_TRANSITION`) from the `libyara` TIL to the memory segments.

For details, see [Relocation System & Type Application](#2.2).

Sources: [src/yara_loader.py:105-115](), [src/yara_loader.py:144-148](), [src/yara_loader.py:201-203]()

---

