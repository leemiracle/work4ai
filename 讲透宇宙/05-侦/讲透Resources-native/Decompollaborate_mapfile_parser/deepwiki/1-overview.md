<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/mapfile_parser · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/mapfile_parser/__init__.py](src/mapfile_parser/__init__.py)

</details>



`mapfile_parser` is a high-performance library and toolset designed to parse and analyze linker map files, specifically targeting decompilation projects [README.md:10-12](). It provides a unified interface for extracting symbol information, section layouts, and progress statistics from various linker formats.

The project is a hybrid Rust/Python library [README.md:12](). The core parsing logic is implemented in Rust for speed and safety, while Python bindings allow for easy integration into existing decompilation toolchains and CLI utilities [README.md:14-16]().

### Key Capabilities

- **Multi-Format Support**: Native parsing for `GNU ld`, `Clang lld`, and `Metrowerks ld` map files [README.md:17-20]().
- **Address Space Awareness**: Handles both VRAM (Virtual RAM) and VROM (Virtual ROM) address spaces, including support for partially linked files (`.plf`) [CHANGELOG.md:103-112]().
- **Progress Tracking**: Built-in utilities to calculate decompilation progress based on `.NON_MATCHING` markers or file presence [CHANGELOG.md:79-84]().
- **Analysis Tools**: CLI frontends for symbol lookup, binary diffing, and exporting data to JSON or CSV formats [README.md:92-120]().
- **Integration**: Native support for `decomp.yaml` configuration files to simplify CLI usage across different projects [README.md:122-127]().

### Architecture Overview

The library follows a hierarchical data model where a `MapFile` contains `Segments`, which contain `Sections`, which finally contain `Symbols` [src/mapfile_parser/__init__.py:14-21]().

#### Hybrid Architecture Bridge
The following diagram illustrates how the Rust core (`mapfile_parser` crate) interacts with the Python layer (`mapfile_parser` package) via `pyo3`.

**System Bridge: Rust Core to Python Bindings**
```mermaid
graph TD
    subgraph "Python Space (mapfile_parser package)"
        PY_CLI["__main__.py (CLI Dispatcher)"]
        PY_MAP["mapfile.py (Python Interface)"]
        PY_RS["mapfile_rs.py (Native Shim)"]
        PY_FRONT["frontends/ (Utilities)"]
    end

    subgraph "Rust Space (mapfile_parser crate)"
        RS_LIB["src/rs/lib.rs (PyO3 Bindings)"]
        RS_MAP["src/rs/mapfile.rs (MapFile Struct)"]
        RS_PARSE["src/rs/parser/ (Parsing Logic)"]
    end

    PY_CLI --> PY_FRONT
    PY_FRONT --> PY_MAP
    PY_MAP --> PY_RS
    PY_RS -- "calls" --> RS_LIB
    RS_LIB -- "wraps" --> RS_MAP
    RS_MAP -- "uses" --> RS_PARSE
```
**Sources:** [pyproject.toml:32-35](), [src/mapfile_parser/__init__.py:12-25](), [CHANGELOG.md:171-186]()

### Core Data Entities

The library maps linker concepts to specific code entities. Users typically interact with the `MapFile` class to initiate parsing.

**Code Entity Mapping: Map File Hierarchy**
```mermaid
graph LR
    subgraph "Code Entity Space"
        MF["MapFile Class"]
        SEG["Segment Class"]
        SEC["Section Class"]
        SYM["Symbol Class"]
    end

    subgraph "Linker Map Concept"
        L_MAP["Linker Map Output"]
        L_SEG["Memory Segment / Region"]
        L_SEC["Input Section (e.g., .text, .data)"]
        L_SYM["Function or Variable Label"]
    end

    MF <--> L_MAP
    SEG <--> L_SEG
    SEC <--> L_SEC
    SYM <--> L_SYM

    MF -- "contains" --> SEG
    SEG -- "contains" --> SEC
    SEC -- "contains" --> SYM
```
**Sources:** [src/mapfile_parser/__init__.py:14-21](), [CHANGELOG.md:14-23](), [CHANGELOG.md:88-94]()

### Child Pages

For detailed technical documentation, refer to the following sub-pages:

*   **[Getting Started](#1.1)**: Instructions for installing via `pip` or `cargo`, basic usage examples, and setting up `decomp.yaml` for CLI automation.
*   **[Changelog and Version History](#1.2)**: A detailed history of the project, including the v2.2.0 Rust migration, the v2.8.0 `File` to `Section` rename, and recent additions like `objdiff` reporting.

---
**Sources:**
- Purpose and Scope: [README.md:1-12]()
- Hybrid Architecture: [pyproject.toml:32-35](), [CHANGELOG.md:179-186]()
- Key Capabilities: [README.md:14-21](), [CHANGELOG.md:107-118]()
- Data Model: [src/mapfile_parser/__init__.py:14-29]()

---

