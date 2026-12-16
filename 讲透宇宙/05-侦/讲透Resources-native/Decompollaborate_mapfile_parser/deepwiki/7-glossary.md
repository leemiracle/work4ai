<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/mapfile_parser · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [pyproject.toml](pyproject.toml)
- [src/mapfile_parser/__init__.py](src/mapfile_parser/__init__.py)
- [src/mapfile_parser/frontends/objdiff_report.py](src/mapfile_parser/frontends/objdiff_report.py)
- [src/mapfile_parser/mapfile.py](src/mapfile_parser/mapfile.py)
- [src/mapfile_parser/mapfile_parser.pyi](src/mapfile_parser/mapfile_parser.pyi)
- [src/mapfile_parser/progress_stats.py](src/mapfile_parser/progress_stats.py)
- [src/mapfile_parser/utils.py](src/mapfile_parser/utils.py)
- [src/rs/found_symbol_info.rs](src/rs/found_symbol_info.rs)
- [src/rs/mapfile.rs](src/rs/mapfile.rs)
- [src/rs/maps_comparison_info.rs](src/rs/maps_comparison_info.rs)
- [src/rs/parser.rs](src/rs/parser.rs)
- [src/rs/progress_stats.rs](src/rs/progress_stats.rs)
- [src/rs/section.rs](src/rs/section.rs)
- [src/rs/segment.rs](src/rs/segment.rs)
- [src/rs/symbol.rs](src/rs/symbol.rs)
- [src/rs/symbol_comparison_info.rs](src/rs/symbol_comparison_info.rs)
- [src/rs/symbol_decomp_state.rs](src/rs/symbol_decomp_state.rs)
- [tests/check_progress_nonmatchings.py](tests/check_progress_nonmatchings.py)
- [tests/update_outputs.py](tests/update_outputs.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the `mapfile_parser` library. It bridges the gap between general link-map terminology and the specific implementations in Rust and Python.

## Core Concepts and Architecture

The library is a hybrid Rust/Python project. The core logic resides in Rust (under `src/rs`) for performance, while the Python layer provides a high-level API and CLI frontends.

### System Entities Mapping
The following diagram maps high-level concepts to their specific code entities in both Rust and Python.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Python Space (mapfile_parser)"
        PY_MF["MapFile (mapfile.py)"]
        PY_SEG["Segment (mapfile.py)"]
        PY_SEC["Section (mapfile.py)"]
        PY_SYM["Symbol (mapfile.py)"]
    end

    subgraph "Rust Space (mapfile_parser crate)"
        RS_MF["MapFile (src/rs/mapfile.rs)"]
        RS_SEG["Segment (src/rs/segment.rs)"]
        RS_SEC["Section (src/rs/section.rs)"]
        RS_SYM["Symbol (src/rs/symbol.rs)"]
    end

    PY_MF <==> RS_MF
    PY_SEG <==> RS_SEG
    PY_SEC <==> RS_SEC
    PY_SYM <==> RS_SYM

    RS_MF -- "contains" --> RS_SEG
    RS_SEG -- "contains" --> RS_SEC
    RS_SEC -- "contains" --> RS_SYM
```
**Sources:** [src/mapfile_parser/mapfile.py:17-21](), [src/rs/lib.rs:1-30]()

---

## Definitions

### Address Spaces (VRAM vs. VROM)
*   **VRAM (Virtual RAM Address):** The memory address where a symbol or section resides during execution. In map files, this is often the primary address listed.
*   **VROM (Virtual ROM Address):** The offset within the physical binary (ROM) where the data is stored. Many map files (like GNU ld) do not explicitly list this, requiring the parser to infer it during post-processing.
*   **LMA (Load Memory Address):** Often synonymous with VROM in this context; the address from which a section is loaded.
*   **VMA (Virtual Memory Address):** Synonymous with VRAM; the address at which a section is run.

**Sources:** [src/mapfile_parser/mapfile.py:120-122](), [src/rs/parser.rs:179-181]()

### Data Hierarchy
| Term | Definition | Implementation |
| :--- | :--- | :--- |
| **MapFile** | The root object representing an entire linker map output. | `MapFile` [[src/rs/mapfile.rs:28]]() |
| **Segment** | A top-level grouping of sections, typically representing a large block like `boot` or `main`. | `Segment` [[src/rs/segment.rs:23]]() |
| **Section** | A specific unit of code or data (e.g., `.text`, `.data`, `.bss`) originating from a specific object file. | `Section` [[src/rs/section.rs:18]]() |
| **Symbol** | The leaf node; a named function, variable, or label within a section. | `Symbol` [[src/rs/symbol.rs:17]]() |

### Special Symbol Types
*   **NON_MATCHING Symbol:** A marker symbol used in decompilation projects to indicate that a function's code is present but does not yet bit-match the original binary. The parser looks for a `.NON_MATCHING` suffix to set the `is_nonmatching` flag [[src/rs/symbol.rs:35-38]]().
*   **Inferred Static Symbol:** Symbols not explicitly listed in the map file but detected by the parser due to gaps in address/size within a section. These are prefixed with `$_static_symbol_` [[CHANGELOG.md:88-94]]().
*   **Fill:** Represented by the `isFill` flag in a `Section`. These are padding bytes inserted by the linker to satisfy alignment requirements, often marked as `*fill*` in map files [[src/mapfile_parser/mapfile.py:29-31](), [src/rs/section.rs:35]]().

### Comparison and Lookup Types
*   **FoundSymbolInfo:** A wrapper returned when a symbol is successfully located, containing the symbol itself, the parent section, and the offset if the search was by address [[src/rs/found_symbol_info.rs:11]]().
*   **MaybeFoundSymbolInfo:** Used when an address points into a section but no specific symbol is found at that exact location. It identifies the section and the offset from the start [[src/mapfile_parser/mapfile.py:59-64]]().
*   **SymbolComparisonInfo:** Stores the result of comparing a symbol between two different map files (e.g., a "base" map and a "current" build), including the address diff [[src/rs/symbol_comparison_info.rs:12]]().

---

## Domain Logic & Data Flow

### The Parsing Pipeline
The parser converts raw text into the structured hierarchy. It supports three major formats: **GNU ld**, **LLD**, and **MWLD**.

**Parsing Data Flow**
```mermaid
graph LR
    RAW["Raw Map Text"] --> GUESS["MapFile::new_from_map_str"]
    GUESS -->|Regex Match| P_GNU["parse_map_contents_gnu"]
    GUESS -->|Regex Match| P_LLD["parse_map_contents_lld"]
    GUESS -->|Regex Match| P_MW["parse_map_contents_mw"]
    
    P_GNU --> POST["post_process_segments_gnu"]
    POST --> STATIC["fill_static_symbols"]
    STATIC --> MF_OBJ["MapFile Object"]
```
**Sources:** [src/rs/parser.rs:139-155](), [src/rs/parser.rs:555-560]()

### Partially Linked Files (PLF)
In some build systems, object files are partially linked into larger objects before the final link. The map file may only show the path to the intermediate `.o` file.
*   **PLF Resolution:** The process of expanding these intermediate objects by reading their own map files.
*   **plfResolver:** A callback provided by the user to map a partial object path to its corresponding map file path [[src/mapfile_parser/mapfile.py:46-48](), [src/rs/mapfile.rs:434]]().

### Progress Tracking
*   **ProgressStats:** A container for `decompedSize` and `undecompedSize`. It calculates percentages used for reporting project completion [[src/rs/progress_stats.rs:14-17]]().
*   **Frogress:** A specific JSON format used by the `frogress` API to track decompilation progress over time [[src/mapfile_parser/frontends/upload_frogress.py:1-20]]().

**Sources:** [src/rs/progress_stats.rs:11-30](), [src/mapfile_parser/progress_stats.py:10-25]()