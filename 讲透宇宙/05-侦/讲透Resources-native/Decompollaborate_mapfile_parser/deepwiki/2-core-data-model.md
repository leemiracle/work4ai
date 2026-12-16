<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/mapfile_parser · page 2 Core Data Model · fetched 2026-11-16 -->

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mapfile_parser/mapfile.py](src/mapfile_parser/mapfile.py)
- [src/mapfile_parser/mapfile_parser.pyi](src/mapfile_parser/mapfile_parser.pyi)
- [src/mapfile_parser/progress_stats.py](src/mapfile_parser/progress_stats.py)
- [src/mapfile_parser/utils.py](src/mapfile_parser/utils.py)
- [src/rs/mapfile.rs](src/rs/mapfile.rs)
- [src/rs/section.rs](src/rs/section.rs)
- [src/rs/segment.rs](src/rs/segment.rs)
- [src/rs/symbol.rs](src/rs/symbol.rs)

</details>



The `mapfile_parser` library uses a hierarchical data model to represent the structure of a compiled binary as described by a linker map file. This model bridges the gap between raw text addresses and meaningful programming constructs like segments, object files (sections), and individual functions or variables (symbols).

## Data Hierarchy

The codebase organizes information into four primary levels. Each level is represented by a specific class in both the Rust core and the Python bindings.

### Structural Overview

| Level | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Root** | `MapFile` | The top-level container representing a full map file. |
| **Container** | `Segment` | A large grouping of data, typically representing a hardware-level segment (e.g., a ROM segment or a RAM overlay). |
| **Leaf-Node Container** | `Section` | Historically referred to as "File", this represents an individual object file (`.o`) and its specific contribution to a segment (e.g., `.text` or `.data`). |
| **Leaf** | `Symbol` | The smallest unit, representing a specific function, variable, or linker-generated label. |

### Entity Relationship Diagram

This diagram shows how the code entities map to the logical structure of a binary.

```mermaid
graph TD
    subgraph "Code Entity Space"
        MapFile["MapFile (rs/mapfile.rs)"]
        Segment["Segment (rs/segment.rs)"]
        Section["Section (rs/section.rs)"]
        Symbol["Symbol (rs/symbol.rs)"]
    end

    subgraph "Natural Language / Linker Space"
        LinkerMap["Full Map File (.map)"]
        BinarySegment["Binary Segment / Overlay"]
        ObjectFile["Object File (.o contribution)"]
        FunctionVar["Function or Variable"]
    end

    MapFile --- LinkerMap
    Segment --- BinarySegment
    Section --- ObjectFile
    Symbol --- FunctionVar

    MapFile "1" *-- "n" Segment : "segments_list"
    Segment "1" *-- "n" Section : "sections_list"
    Section "1" *-- "n" Symbol : "symbols"
```

**Sources:**
- `MapFile` definition: [src/rs/mapfile.rs:28-34]()
- `Segment` definition: [src/rs/segment.rs:23-35]()
- `Section` definition: [src/rs/section.rs:22-38]()
- `Symbol` definition: [src/rs/symbol.rs:17-45]()

---

## Address Spaces: VRAM vs VROM

A core feature of the data model is the tracking of dual address spaces, which is critical for reverse engineering embedded systems where code is often copied from ROM to RAM at runtime.

*   **VRAM (Virtual RAM):** The address where the symbol resides during execution.
*   **VROM (Virtual ROM):** The address where the symbol resides in the physical storage/binary file.

Most entities (`Segment`, `Section`, `Symbol`) maintain both values, allowing for lookups regardless of which address space is being analyzed.

For details on how these addresses are handled during parsing, see [MapFile, Segment, and Section](#2.1).

---

## Core Components

### MapFile, Segment, and Section
The top three layers of the hierarchy handle the broad organization of the map file. `MapFile` acts as the entry point, providing factory methods to parse different linker formats (GNU, LLD, Metrowerks). `Segment` and `Section` provide bounds-checking (`contains_vram`, `contains_vrom`) and filtering capabilities.

For details, see [MapFile, Segment, and Section](#2.1).

**Sources:**
- `contains_vram` (Segment): [src/rs/segment.rs:49-51]()
- `contains_vram` (Section): [src/rs/section.rs:77-79]()

### Symbol
The `Symbol` class is the leaf node of the hierarchy. It stores the name, size, and address of a specific entity. It also tracks metadata such as whether the symbol was "inferred" (added by the parser to fill gaps) or if it represents a "non-matching" placeholder used in decompilation projects.

For details, see [Symbol](#2.2).

**Sources:**
- `inferred_static`: [src/rs/symbol.rs:44-44]()
- `is_nonmatching`: [src/rs/symbol.rs:38-38]()

### Lookup and Comparison Types
To facilitate binary diffing and symbol searching, the library provides specialized result types. `FoundSymbolInfo` encapsulates a symbol along with its parent section and an offset, while `SymbolComparisonInfo` is used to track shifts between two different map files.

For details, see [Lookup and Comparison Types](#2.3).

**Sources:**
- `FoundSymbolInfo`: [src/mapfile_parser/mapfile.py:38-41]()
- `SymbolComparisonInfo`: [src/mapfile_parser/mapfile.py:81-86]()

### Progress Tracking
The data model includes a subsystem for measuring decompilation progress. `ProgressStats` aggregates sizes of "decomped" vs "undecomped" sections, allowing developers to generate percentage-based reports and export data for tools like `frogress`.

For details, see [ProgressStats and SymbolDecompState](#2.4).

**Sources:**
- `ProgressStats` (Python): [src/mapfile_parser/progress_stats.py:12-18]()
- `getAsFrogressEntry`: [src/mapfile_parser/progress_stats.py:32-36]()

---

## Data Flow: Parsing to Model

The following diagram illustrates how raw text from various linker formats is ingested into the unified `MapFile` hierarchy.

```mermaid
graph LR
    subgraph "Input Formats"
        GNULD["GNU ld Map"]
        LLD["Clang lld Map"]
        MWLD["Metrowerks Map"]
    end

    subgraph "Parsing Logic"
        Parse["MapFile::newFromMapStr"]
        Regex["Regex Engines"]
    end

    subgraph "Core Model"
        MF["MapFile"]
        SG["Segment"]
        SC["Section"]
        SY["Symbol"]
    end

    GNULD --> Parse
    LLD --> Parse
    MWLD --> Parse
    Parse --> Regex
    Regex --> MF
    MF --> SG
    SG --> SC
    SC --> SY
```

**Sources:**
- `regex_segmentEntry`: [src/mapfile_parser/mapfile.py:32-34]()
- `regex_functionEntry`: [src/mapfile_parser/mapfile.py:26-26]()
- `MapFileRs` integration: [src/mapfile_parser/mapfile.py:17-21]()

---

