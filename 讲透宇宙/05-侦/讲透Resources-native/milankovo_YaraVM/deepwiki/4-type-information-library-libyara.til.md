<!-- source: DeepWiki mcp.deepwiki.com · repo milankovo/YaraVM · page 4 Type Information Library (libyara.til) · fetched 2026-11-16 -->

# Type Information Library (libyara.til)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libyara.til](src/libyara.til)

</details>



The Type Information Library (`libyara.til`) is a compiled IDA Pro Type Library that provides the essential C structure definitions and function prototypes required to interpret compiled YARA binaries. In the YaraVM ecosystem, this file acts as the bridge between raw bytes in an IDA database and the high-level domain objects used by the YARA engine (rules, strings, namespaces, and the virtual machine state).

## Purpose and Scope

When IDA Pro loads a file, it lacks intrinsic knowledge of the YARA-specific data layouts used in the "Arena" memory management system. The `libyara.til` file allows the [IDA Pro Loader (yara_loader.py)](#2) to automatically apply complex structures to the segments it creates.

The TIL serves two primary roles:
1.  **Data Structure Definition**: It defines the memory layout of YARA's internal objects, such as `YR_RULES`, `YR_RULE`, and `YR_STRING`, allowing the user to see formatted data instead of raw hex.
2.  **API Surface Mapping**: It contains the function signatures for the public libyara C API. This is critical for the processor module to identify and label external calls if the binary being analyzed interacts with the YARA library itself.

### Integration within YaraVM

The following diagram illustrates how the `libyara.til` file is consumed by the YaraVM components to transform an IDA database from raw segments into a typed workspace.

**Type Enrichment Workflow**
```mermaid
graph TD
    subgraph "Input Space"
        BIN[".yar.bin File"]
        TIL["libyara.til"]
    end

    subgraph "YaraVM Loader (yara_loader.py)"
        L_START["accept_file()"] --> L_LOAD["load_file()"]
        L_LOAD --> SEG["Create Segments"]
        SEG --> AT["apply_type_in_segment()"]
    end

    subgraph "IDA Database (IDB)"
        S1["YR_RULES_TABLE Segment"]
        S2["YR_CODE_SECTION Segment"]
    end

    TIL -- "Provides Definitions" --> AT
    AT -- "Apply YR_RULES" --> S1
    AT -- "Apply Bytecode Types" --> S2
```
**Sources:** [src/libyara.til:1-30](), [yara_loader.py:228-255]()

---

## Core YARA Data Structures

The TIL defines the complete hierarchy of structures used by YARA to manage rules at rest and during execution. These structures are applied to specific segments by the loader using the `arena_data_type_mapping` table.

Key structures included in the TIL:
*   **`YR_RULES`**: The root structure representing a set of compiled rules.
*   **`YR_RULE`**: Metadata for a single rule (flags, identifier, namespace).
*   **`YR_STRING`**: Represents a string pattern within a rule, linking to its bytecode or literal data.
*   **`YR_ARENA_FILE_HEADER`**: The file-level header used to validate compiled YARA binaries.

For a detailed breakdown of these structures and how they map to the YARA Arena, see [Core YARA Data Structures](#4.1).

**Sources:** [src/libyara.til:1-10](), [yara_loader.py:34-45]()

---

## libyara C API Reference

Beyond data structures, the `libyara.til` file exports the function signatures for the standard YARA C library. This allows YaraVM to provide context when the YARA engine is embedded within other applications.

The TIL captures the following functional areas:
*   **Lifecycle Management**: `yr_initialize`, `yr_finalize`.
*   **Compilation**: `yr_compiler_add_string`, `yr_compiler_get_rules`.
*   **Scanning**: `yr_rules_scan_mem`, `yr_rules_scan_file`.

For the full list of supported functions and their parameter types as defined in the TIL, see [libyara C API Reference](#4.2).

**Sources:** [src/libyara.til:11-25]()

---

## Technical Mapping: TIL to Code Entities

The TIL enables the association of "Natural Language" concepts (like a YARA Rule) with "Code Entities" (specific offsets and structures in the IDB).

**Entity Association Diagram**
```mermaid
graph LR
    subgraph "Logical Concept"
        Rule["YARA Rule Definition"]
        Namespace["Namespace Grouping"]
        Header["Arena Header"]
    end

    subgraph "Code Entity (libyara.til)"
        YR_RULE["struct YR_RULE"]
        YR_NS["struct YR_NAMESPACE"]
        YR_HDR["struct YR_ARENA_FILE_HEADER"]
    end

    subgraph "IDA Implementation"
        Apply["apply_type()"]
        Map["arena_data_type_mapping"]
    end

    Rule --> YR_RULE
    Namespace --> YR_NS
    Header --> YR_HDR

    YR_RULE --> Map
    YR_NS --> Map
    YR_HDR --> Apply
```

**Sources:** [yara_loader.py:34-50](), [src/libyara.til:1-5]()

## Usage and Placement

To use the Type Library, the `libyara.til` file must be placed in the IDA Pro user directory or the global `til` directory:
*   **Windows**: `%AppData%\Hex-Rays\IDA Pro\til\pc\`
*   **Linux/macOS**: `~/.idapro/til/pc/`

The loader specifically looks for this library by name to perform its type application logic during the `load_file` process.

**Sources:** [yara_loader.py:228-235]()

---

