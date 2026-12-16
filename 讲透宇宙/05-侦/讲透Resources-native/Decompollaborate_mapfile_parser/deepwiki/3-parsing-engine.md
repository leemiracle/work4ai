<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/mapfile_parser · page 3 Parsing Engine · fetched 2026-11-16 -->

# Parsing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [src/rs/parser.rs](src/rs/parser.rs)
- [src/rs/symbol_decomp_state.rs](src/rs/symbol_decomp_state.rs)
- [tests/check_progress_nonmatchings.py](tests/check_progress_nonmatchings.py)
- [tests/update_outputs.py](tests/update_outputs.py)

</details>



The **Parsing Engine** is the core subsystem of `mapfile_parser` responsible for transforming raw linker map text into a structured `MapFile` object model. This engine handles the nuances of different linker behaviors, coordinate space mappings (VRAM vs. VROM), and the recovery of symbol sizes and static visibility.

## High-Level Architecture

The engine operates as a pipeline that begins with format detection and ends with address rebasing and size calculations. Because different linkers provide varying levels of detail, the engine employs format-specific regex sets to extract segments, sections, and symbols.

### Natural Language to Code Entity Mapping

This diagram illustrates how concepts found in raw map files are mapped to specific Rust structures and parsing functions within the engine.

```mermaid
graph TD
    subgraph "Natural Language Space (Map File)"
        "RawText"["Raw Map Text"]
        "LinkerFmt"["Linker Format (ld, lld, mwld)"]
        "AddressInfo"["VRAM / VMA / LMA"]
    end

    subgraph "Code Entity Space (src/rs/parser.rs)"
        "NewFromMap"["MapFile::new_from_map_str"]
        "GuessFmt"["MapFile::parse_map_contents"]
        "RegexP"["Regex Pattern Matching"]
        "PostProc"["post_process_segments_gnu"]
    end

    subgraph "Data Model (src/rs/mapfile.rs)"
        "MFObj"["MapFile struct"]
        "SegObj"["Segment struct"]
    end

    "RawText" --> "NewFromMap"
    "LinkerFmt" --> "GuessFmt"
    "GuessFmt" --> "RegexP"
    "RegexP" --> "SegObj"
    "SegObj" --> "PostProc"
    "PostProc" --> "MFObj"
```
**Sources:** [src/rs/parser.rs:24-88](), [src/rs/parser.rs:139-155]().

---

## Supported Linker Formats

The engine supports three primary linker formats commonly used in decompilation projects. When using generic entry points like `new_from_map_str`, the engine uses a heuristic "guessing" logic to determine the correct parser to apply.

*   **GNU ld**: The default fallback. Identified by its characteristic section and symbol indentation patterns [src/rs/parser.rs:151-154]().
*   **Clang ld.lld**: Detected via the presence of a specific header string: `VMA LMA Size Align Out In Symbol` [src/rs/parser.rs:140-145]().
*   **Metrowerks mwld**: Identified by headers like `Link map of` or `section layout` [src/rs/parser.rs:146-149]().

For details on the specific regex patterns and structure of each format, see **[Supported Linker Formats (#3.1)](#)**.

---

## Parsing Pipeline

The transformation from text to objects follows a structured lifecycle. While the specific regex matches differ by format, the general flow is shared:

1.  **Preprocessing**: Cleaning the map text (e.g., handling line wraps in GNU ld maps).
2.  **Extraction**: Iterating through lines using regex to identify `Segment`, `Section`, and `Symbol` boundaries.
3.  **Post-Processing**: 
    *   **Size Calculation**: Most map files do not explicitly list symbol sizes; the engine calculates them by subtracting the current symbol's VRAM from the subsequent symbol's VRAM.
    *   **VROM Mapping**: Mapping virtual addresses to physical offsets in the resulting binary.
    *   **Static Symbol Injection**: Identifying and marking symbols that were not exported in the map but are known to exist.

For a step-by-step walkthrough of these internal stages, see **[Parsing Pipeline and Post-Processing (#3.2)](#)**.

**Sources:** [src/rs/parser.rs:168-206]().

---

## Partially Linked Files (PLF) Resolution

In many complex builds, individual object files are merged into "partially linked files" (often `.o` or `.plf`) before the final link. Standard map files often lack the internal symbol details for these intermediate files. 

The Parsing Engine provides a resolution mechanism where a `plfResolver` callback can be provided. If the engine encounters a segment that looks like an intermediate link, it can recursively parse the map file for that specific `.plf` and rebase its addresses into the main `MapFile` coordinate space.

For details on rebasing logic and the callback pattern, see **[Partially Linked Files (PLF) Resolution (#3.3)](#)**.

**Sources:** [tests/update_outputs.py:37-42](), [tests/update_outputs.py:52-56]().

---

## Parsing Logic Overview

The following diagram shows the internal logic flow when a map file is loaded.

```mermaid
flowchart TD
    A["MapFile::new_from_map_file"] --> B["utils::read_file_contents"]
    B --> C["MapFile::parse_map_contents (Guessing)"]
    C -- "Matches lld header" --> D["parse_map_contents_lld"]
    C -- "Matches mwld header" --> E["parse_map_contents_mw"]
    C -- "Fallback" --> F["parse_map_contents_gnu"]
    
    F --> G["preprocess_map_data_gnu"]
    G --> H["Regex Extraction Loop"]
    H --> I["post_process_segments_gnu"]
    I --> J["MapFile Object Ready"]
```
**Sources:** [src/rs/parser.rs:119-155](), [src/rs/parser.rs:183-206]().

---

