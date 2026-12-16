# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/mapfile_parser/__init__.py](src/mapfile_parser/__init__.py)
- [uv.lock](uv.lock)

</details>



This page provides detailed instructions for installing and getting started with the `mapfile_parser` library, covering both its Python and Rust usage. It explains how to install using pip and cargo, basic usage examples including command-line interface (CLI) invocation, integration with the `decomp.yaml` project configuration, and configuration aspects related to `pyproject.toml` and `Cargo.toml` files.

---

## 1. Installation

### 1.1 Python Installation (via pip)

The recommended way to install `mapfile_parser` for Python projects is using pip from the official PyPI repository. The library requires Python 3.8 or higher.

```bash
python3 -m pip install -U mapfile_parser
```

If you maintain a `requirements.txt` in your project, add this line to lock to compatible versions:

```txt
mapfile_parser>=2.12,<3.0.0
```

For development or bleeding-edge use, you may install a development version by cloning the repo or directly via Git:

```bash
python3 -m pip install -e .
```

Or without cloning:

```bash
python3 -m pip uninstall mapfile_parser
python3 -m pip install git+https://github.com/Decompollaborate/mapfile_parser.git@2.x
```

> **Note:** Installing dev versions is not recommended unless you know what you are doing.

---

### 1.2 Rust Installation (via cargo)

For Rust projects, add `mapfile_parser` as a dependency using Cargo. You can add it via the command line:

```bash
cargo add mapfile_parser
```

Or manually in your `Cargo.toml`:

```toml
[dependencies]
mapfile_parser = "2.13"
```

This pulls the latest stable version from crates.io.

---

## 2. Configuration Files

### 2.1 pyproject.toml

The Python project is configured in `pyproject.toml`, which is standard for modern Python packaging. Key elements:

```toml
[project]
name = "mapfile_parser"
version = "2.13.0"
description = "Map file parser library focusing decompilation projects"
requires-python = ">=3.8"
dependencies = [
    "requests",
    "decomp-settings==0.0.10",
]

[project.scripts]
mapfile_parser = "mapfile_parser.__main__:mapfileParserMain"

[build-system]
requires = ["maturin>=1.2,<2.0"]
build-backend = "maturin"

[tool.maturin]
features = ["pyo3/extension-module", "python_bindings"]
python-source = "src"
```

- The `mapfile_parser` CLI entry point is exposed via the `[project.scripts]` entry.
- `maturin` is the build backend, handling builds for the mixed Rust/Python project.
- `python_bindings` and `pyo3/extension-module` features enable Python Rust bindings.

### 2.2 Cargo.toml

The Rust crate `Cargo.toml` defines the package metadata, dependencies, and features like this:

```toml
[package]
name = "mapfile_parser"
version = "2.13.0"
edition = "2021"
rust-version = "1.74.0"
authors = ["Anghelo Carvajal <angheloalf95@gmail.com>"]
description = "Map file parser library focusing decompilation projects"
license = "MIT"

[lib]
name = "mapfile_parser"
path = "src/rs/lib.rs"
crate-type = ["cdylib", "staticlib", "rlib"]

[features]
default = []
serde = ["dep:serde"]
objdiff_report = ["dep:objdiff-core"]
python_bindings = [
    "dep:pyo3",
    "objdiff_report",
    "serde",
    "dep:serde_json",
]

[dependencies]
regex = "1.10.2"
lazy_static = "1.4.0"
serde = { version = "1", features = ["derive"], optional = true }
objdiff-core = { version = "2.3.3", default-features = false, features = ["bindings"], optional = true }
serde_json = { version = "1", optional = true }
pyo3 = { version = "0.26", optional = true, features = ["extension-module", "abi3"]}
```

- The Rust core library is compiled as a dynamic/static and Rust lib for integration.
- Features allow toggling e.g. `serde` support or Python bindings via the `python_bindings` feature.
- The `pyo3` crate enables Rust-Python interoperability.

---

## 3. Using `mapfile_parser` in Python

Once installed, the Python package exposes key types and functions for parsing and processing map files:

- `MapFile`: Core class representing a parsed map file.
- `Symbol`, `Section`, `Segment`: Core data model entities.
- `frontends`: Various CLI and utility functions for different processing commands.
- `ProgressStats`, `FoundSymbolInfo`, and diffing-related classes.

These are imported from the main `mapfile_parser` Python module and exposed with stable interfaces.

Example Python usage snippet:

```python
import mapfile_parser

# Parse a map file from a string
with open("your_project.map") as f:
    map_str = f.read()

mapfile = mapfile_parser.MapFile.newFromMapStr(map_str)

# Access segments, sections, symbols
for segment in mapfile.segments:
    print(f"Segment: {segment.name}")
    for section in segment.sections:
        print(f" Section: {section.name}, size: {section.size}")
        for symbol in section.symbols:
            print(f"  Symbol: {symbol.name}, vram: {symbol.vram}")
```

(The method newFromMapStr will detect and parse formats like GNU ld, clang lld, or Metrowerks ld.)

---

## 4. CLI Invocation

The package comes with a powerful CLI frontend, accessible through the installed `mapfile_parser` script or Python module entry point:

```bash
mapfile_parser --help
```

or

```bash
python3 -m mapfile_parser --help
```

Subcommands correspond to various utilities shipped in the `frontends` submodule, for example:

- `bss_check`: Validate BSS section symbol ordering.
- `first_diff`: Find first byte differences between ROM builds.
- `jsonify`: Export map file as JSON.
- `pj64_syms`: Export Project64 symbol file.
- `objdiff_report`: Compute matched function progress.
- `progress`: Track matched functions progress.
- `sym_info`: Lookup symbol info by address or name.
- `symbol_sizes_csv`: Generate CSV size summaries.
- `upload_frogress`: Upload progress to frogress service.

Typical usage example:

```bash
mapfile_parser progress --decomp-yaml ./decomp.yaml
```

---

## 5. Integration with `decomp.yaml`

To ease configuration, many CLI tools automatically scan and use a `decomp.yaml` file (from the `decomp-settings` project). This file provides project-specific settings such as:

- Path to map files.
- Section filtering rules.
- Folder structure for matched/undetected symbols.
- Other decompilation-related configuration.

Using `decomp.yaml` ensures minimal CLI argument clutter and consistent project setups.

If a `decomp.yaml` is placed in a parent directory or current working directory, the CLI utilities will load it automatically.

---

## 6. Overall Data Flow and Architecture

`mapfile_parser` is a hybrid Python/Rust package:

- The **Rust core** implements fast parsing of map files into a rich data model. It supports multiple linker formats (GNU ld, clang lld, Metrowerks ld).
- The Rust crate exposes high-level APIs, feature flag toggles (`serde` for serialization, `python_bindings` for bindings).
- The **Python layer** wraps the Rust types using pyo3 bindings, allowing Python programs and CLI frontends to interact easily with the map files and utilities.
- The CLI is built on top of the Python layer, organizing subcommands corresponding to common deformation and analysis tasks.

The core parsing data model revolves around:

- `MapFile`: Top-level container.
- `Segment`: Logical memory regions.
- `Section`: Subdivisions within segments.
- `Symbol`: The smallest unit representing named addresses.

![High-Level Architecture](https://mermaid.live/edit#pako:eNp9kcEOhDAMhu_9Krh4LhUkTTbad3UoJYpFeWQo82_iCe4TjssrajtB_cP0O599zCdZ3fHrRzdUdPclCo1LyQ10vVF_D3hlmQxgRJMPOinst7kcWV-jP4RYQAn67Cl58jZHuqEyngnLpI-JjZoIPANu6B7wTGSf7bNZe0yhDlz2rp-TFMLHDZd4qAxqDbHVwnlON3mXGWJyDmN8fSrB_PF7xkiRO6Tm0Ry_hfWQ)
```mermaid
flowchart TD
  NL["Natural Language/UI"] --> PY["Python Layer (mapfile_parser/__init__.py)"]
  PY --> RS["Rust Core (src/rs/lib.rs)"]
  RS --> DB["MapFile Data Model\n(MapFile, Segment, Section, Symbol)"]
  PY --> CLI["CLI Frontends (src/mapfile_parser/frontends)"]
  CLI --> DECOMP["decomp.yaml Integration (decomp_settings)"]
  subgraph Install
    PIP["pip install mapfile_parser"] --> PY
    CARGO["cargo add mapfile_parser"] --> RS
  end
```

---

## 7. Summary of Key Classes and Functions

| Name                  | Role                                                          | Location                                   |
|-----------------------|---------------------------------------------------------------|--------------------------------------------|
| `MapFile`             | Root parsed map file object                                    | `src/mapfile_parser/mapfile.py:14-70`     |
| `Segment`             | Memory region in the map file                                  | `src/mapfile_parser/mapfile.py:95-130`    |
| `Section`             | Subdivision inside segments                                    | `src/mapfile_parser/mapfile.py:75-95`     |
| `Symbol`              | Named symbol with addresses and size                           | `src/mapfile_parser/mapfile.py:131-180`   |
| `frontends`           | Collection of CLI command implementations                      | `src/mapfile_parser/frontends/*`           |
| `mapfileParserMain()` | CLI main entry point exposed via `pyproject.toml` and CLI     | `src/mapfile_parser/__main__.py:18-75`    |

---

By following these instructions and understanding the architecture and data flow, users can install, configure, and utilize `mapfile_parser` effectively in both standalone and integrated decompilation workflows.

---

### Sources:

- `src/mapfile_parser/__init__.py:1-31`  
- `pyproject.toml:1-40`  
- `Cargo.toml:1-55`  
- `README.md:1-128`

---

# Page: Changelog and Version History

# Changelog and Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This page documents the evolution of `mapfile_parser`, highlighting major architectural shifts, breaking changes, and the expansion of supported linker formats. The project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) and maintains a comprehensive history of features and fixes.

## Major Milestones

### Python-to-Rust Migration (v2.2.0)
A pivotal change in the project's history was the migration of the core parsing logic and data structures from pure Python to Rust. This was done to improve performance and provide a robust core that could be used in other Rust-based tools (like `objdiff`).

*   **Implementation**: The core logic resides in the `src/rs` directory. The Python interface is provided via `pyo3` bindings.
*   **Data Flow**: When a user calls a method on a Python `MapFile` object, the call is dispatched to the Rust backend. Data is transferred back to Python using the `_transferContentsFromNativeMapFile` bridge [mapfile_parser/mapfile.py:168-185]().
*   **Compatibility**: A pure Python fallback is maintained in `mapfile_parser/mapfile.py` to ensure the library remains functional in environments where the compiled Rust extension cannot be loaded.

### File to Section Rename (v2.8.0)
To better align with standard linker terminology, the concept previously referred to as a "File" was renamed to "Section".

*   **Reasoning**: In linker scripts, segments contain sections, which in turn contain symbols. The previous naming convention was confusing for developers familiar with ELF structures.
*   **Deprecation**: The `File` class was deprecated in favor of the `Section` class. API methods like `newFromFile` were replaced with `newFromSection` or similar variants.

### Supported Linker Formats
The parser has evolved to support a variety of linker outputs used in legacy and modern game development:

| Format | Linker | Typical Platform | Milestone Added |
| :--- | :--- | :--- | :--- |
| **GNU ld** | `ld` | N64, PS1, PS2 | Initial Release |
| **Clang lld** | `ld.lld` | Modern Toolchains | v2.0.0 |
| **Metrowerks** | `mwld` | GameCube, Wii | v2.9.0 [CHANGELOG.md:192-192]() |

## Architectural Evolution Diagram

The following diagram illustrates how the system evolved from a monolithic Python script to a multi-layered hybrid architecture.

**System Architecture Evolution**
```mermaid
graph TD
    subgraph "Legacy (v1.x)"
        A["Python Core"] --> B["CLI Tools"]
    end

    subgraph "Modern (v2.x)"
        direction TB
        subgraph "Rust Core (src/rs)"
            C["MapFile Struct"]
            D["Parser Engines (GNU/LLD/MW)"]
            E["Analysis Logic"]
        end
        
        subgraph "Python Bindings (pyo3)"
            F["mapfile_rs.py shim"]
            G["mapfile.py (Wrapper)"]
        end
        
        subgraph "Frontends"
            H["__main__.py (CLI)"]
            I["objdiff_report"]
        end

        D --> C
        E --> C
        C <--> F
        F <--> G
        G --> H
        G --> I
    end
```
**Sources:** [mapfile_parser/mapfile.py:1-20](), [src/rs/lib.rs:1-50](), [mapfile_parser/__main__.py:1-30]()

## Version History Details

### v2.13.0: Iteration Enhancements
Introduced methods to allow for non-unique lookups. Instead of stopping at the first match, the API now supports finding all possible symbols matching a criteria.
*   **Key Functions**: `findPossibleSymbolsByVram`, `findPossibleSymbolsByVrom`, and `findPossibleSymbolsByName` [CHANGELOG.md:14-16]().
*   **Logic**: Updates to `sym_info` to iterate over every possible address across all segments [CHANGELOG.md:27-28]().

### v2.10.0: Partially Linked Files (PLF)
Added support for resolving symbols in projects using partially linked objects, common in large SDKs.
*   **Implementation**: A callback mechanism allows the parser to resolve an object path to a specific `.map` file [CHANGELOG.md:107-111]().
*   **Code Entity**: `MapFile::resolve_partially_linked_files()` in Rust and `MapFile::resolvePartiallyLinkedFiles()` in Python [CHANGELOG.md:110-111]().

### v2.9.0: Objdiff and Metrowerks Support
*   **Objdiff**: Added `get_objdiff_report` to generate JSON reports compatible with the `objdiff` tool, utilizing `.NON_MATCHING` markers [CHANGELOG.md:173-182]().
*   **MWLD**: Added support for Metrowerks ld mapfiles, including alignment column parsing and `*fill*` handling [CHANGELOG.md:192-192](), [CHANGELOG.md:161-161]().

## Deprecation Schedule and Breaking Changes

| Version | Feature | Status | Replacement |
| :--- | :--- | :--- | :--- |
| **v2.8.0** | `File` class | **Deprecated** | `Section` class |
| **v2.8.0** | `MapFile.filesList` | **Deprecated** | `MapFile.sectionsList` |
| **v2.0.0** | Pure Python Parser | **Secondary** | Rust Parser (via `pyo3`) |

**Sources:** [CHANGELOG.md:230-245](), [mapfile_parser/mapfile.py:200-220]()

## Data Mapping: Code to Logic

This diagram bridges the natural language concepts of the changelog to the specific code entities that implement them.

**Feature Implementation Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["'Find multiple symbols'"]
        N2["'Partially Linked Files'"]
        N3["'Metrowerks Support'"]
        N4["'Objdiff Integration'"]
    end

    subgraph "Code Entity Space"
        C1["MapFile::findPossibleSymbolsByVram"]
        C2["MapFile::resolve_partially_linked_files"]
        C3["ParserMwld::parse_map_str"]
        C4["MapFile::get_objdiff_report"]
    end

    N1 --- C1
    N2 --- C2
    N3 --- C3
    N4 --- C4
```
**Sources:** [CHANGELOG.md:14-20](), [CHANGELOG.md:107-112](), [CHANGELOG.md:179-182](), [src/rs/mapfile.rs:1-100]()

## Implementation of Versioned Features

### Static Symbol Inference (v2.11.0)
The parser now attempts to infer static symbols by detecting gaps between the section size and the sum of its explicit symbols.
*   **Logic**: If a mismatch is found, a symbol prefixed with `$_static_symbol_` is injected [CHANGELOG.md:88-92]().
*   **Check**: Use `Symbol::inferred_static` to identify these symbols programmatically [CHANGELOG.md:93-94]().

### Progress Reporting (v2.11.0)
Progress tracking was expanded to include data symbols, provided `.NON_MATCHING` markers are present in the map file.
*   **Configuration**: Enabled via `report_data: True` in `decomp.yaml` [CHANGELOG.md:83-84]().

**Sources:** [CHANGELOG.md:79-97](), [mapfile_parser/frontends/objdiff_report.py:1-50]()

---

# Page: Core Data Model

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

# Page: MapFile, Segment, and Section

# MapFile, Segment, and Section

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mapfile_parser/mapfile.py](src/mapfile_parser/mapfile.py)
- [src/mapfile_parser/mapfile_parser.pyi](src/mapfile_parser/mapfile_parser.pyi)
- [src/mapfile_parser/mapfile_rs.py](src/mapfile_parser/mapfile_rs.py)
- [src/mapfile_parser/progress_stats.py](src/mapfile_parser/progress_stats.py)
- [src/mapfile_parser/progress_stats_rs.py](src/mapfile_parser/progress_stats_rs.py)
- [src/mapfile_parser/utils.py](src/mapfile_parser/utils.py)
- [src/rs/mapfile.rs](src/rs/mapfile.rs)
- [src/rs/section.rs](src/rs/section.rs)
- [src/rs/segment.rs](src/rs/segment.rs)
- [src/rs/symbol.rs](src/rs/symbol.rs)

</details>



This page provides a detailed technical reference for the primary hierarchy used in `mapfile_parser` to represent a compiled program's memory layout. The hierarchy follows a three-tier structure: **MapFile** (the root container), **Segment** (major memory blocks), and **Section** (individual object files or logical divisions).

## Data Hierarchy Overview

The object model is implemented in Rust for performance, with Python bindings provided via `pyo3`. The structure represents the logical organization of a linker map file.

### Hierarchy Diagram: Natural Language to Code Entities

This diagram bridges the conceptual map file structure to the specific classes implemented in the `mapfile_parser` core.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Linker Map File"]
        B["Memory Segment / Overlay"]
        C["Object File / Input Section"]
        D["Function / Variable"]
    end

    subgraph "Code Entity Space (Rust/Python)"
        A1["MapFile Class"]
        B1["Segment Class"]
        C1["Section Class"]
        D1["Symbol Class"]
    end

    A -- "represented by" --> A1
    B -- "represented by" --> B1
    C -- "represented by" --> C1
    D -- "represented by" --> D1

    A1 -->|"contains segments_list"| B1
    B1 -->|"contains sections_list"| C1
    C1 -->|"contains symbols"| D1
```

**Sources:**
- `src/rs/mapfile.rs:28-30`
- `src/rs/segment.rs:23-35`
- `src/rs/section.rs:22-38`
- `src/mapfile_parser/mapfile_parser.pyi:67-200`

---

## MapFile

The `MapFile` class acts as the top-level container for a parsed map file. It is primarily responsible for managing a list of `Segment` objects and providing high-level lookup and factory methods.

### Factory Methods
While the core logic resides in Rust, the library provides several entry points for creating a `MapFile` from different linker formats:

| Method | Description |
| :--- | :--- |
| `newFromMapFile` | Reads a map file from a `Path` and automatically detects the format. |
| `newFromGnuMapStr` | Parses a string specifically formatted by the GNU linker (`ld`). |
| `newFromLldMapStr` | Parses a string specifically formatted by the LLVM linker (`ld.lld`). |
| `newFromMwMapStr` | Parses a string specifically formatted by the Metrowerks linker (`mwld`). |

**Sources:**
- `src/mapfile_parser/mapfile_parser.pyi:204-210`
- `src/rs/mapfile.rs:28-34`

### Address Lookup
`MapFile` implements efficient lookup methods that delegate down the hierarchy to find symbols by address:
- `find_symbol_by_vram(address)`: Searches for a symbol at a specific Virtual RAM address `[src/rs/mapfile.rs:104-122]()`.
- `find_symbol_by_vrom(address)`: Searches for a symbol at a specific Virtual ROM address `[src/rs/mapfile.rs:124-142]()`.

---

## Segment

A `Segment` represents a large contiguous block of memory, often corresponding to a linker segment or an overlay.

### Bounds Checking
Segments provide methods to verify if a specific address falls within their range, calculated using the `vram` (or `vrom`) and `size` properties.

```mermaid
graph LR
    subgraph "Segment Bounds Logic"
        V["vram"]
        S["size"]
        A["Input Address"]
        Check{"address >= vram AND address < (vram + size)"}
    end

    A --> Check
    V --> Check
    S --> Check
    Check -- "True" --> R["contains_vram() -> bool"]
```

- `contains_vram(address)`: Returns `true` if the address is within `[self.vram, self.vram + self.size)` `[src/rs/segment.rs:49-51]()`.
- `contains_vrom(address)`: Similar to VRAM, but checks against the `vrom` base if available `[src/rs/segment.rs:53-56]()`.

### Folder Transformation (`mix_folders`)
The `mix_folders` method is a transformation used to group sections based on their directory structure. It iterates through the `sections_list` and combines sections that share a common parent directory into a single logical unit. This is particularly useful for progress reporting by directory `[src/rs/segment.rs:208-224]()`.

**Sources:**
- `src/rs/segment.rs:23-35`
- `src/rs/segment.rs:49-56`
- `src/rs/segment.rs:208-224`

---

## Section

A `Section` (formerly referred to as `File` in older versions) represents an individual unit within a segment, typically corresponding to an object file (`.o`).

### Key Properties
- `sectionType`: A string representing the linker section (e.g., `.text`, `.data`, `.bss`, `.rodata`) `[src/rs/section.rs:29]()`.
- `isFill`: A boolean flag indicating if the section represents a "fill" (alignment padding) inserted by the linker `[src/rs/section.rs:35]()`.
- `isNoloadSection`: A derived property that returns `true` if the `sectionType` is one that does not occupy space in the final binary (like `.bss`) `[src/rs/section.rs:73-75]()`.

### VROM and VRAM Logic
Each section tracks its own address space. The `vrom` property is often `None` initially and is calculated during post-processing based on the segment's base ROM address and the section's offset within that segment.

| Property | Type | Purpose |
| :--- | :--- | :--- |
| `filepath` | `PathBuf` | The path to the source object file. |
| `vram` | `u64` | The Virtual RAM address where the section is loaded. |
| `size` | `u64` | Size of the section in bytes. |
| `symbols` | `Vec<Symbol>` | List of symbols contained within this section. |

**Sources:**
- `src/rs/section.rs:22-38`
- `src/rs/section.rs:73-75`
- `src/mapfile_parser/mapfile_rs.py:21-22`

---

## Serialization and Bindings

The Python layer (`mapfile_rs.py`) monkey-patches the Rust-backed classes to provide convenient JSON serialization.

- `toJson(humanReadable=True)`: Converts the object (and its children) into a dictionary. If `humanReadable` is true, integers like `vram` are formatted as hex strings (e.g., `"0x80001000"`) `[src/mapfile_parser/mapfile_rs.py:44-58]()`.
- `serializeVram`, `serializeSize`, `serializeVrom`: Helper methods that handle the hex formatting logic consistently across all three levels of the hierarchy `[src/mapfile_parser/mapfile_rs.py:24-42]()`.

**Sources:**
- `src/mapfile_parser/mapfile_rs.py:24-64`
- `src/mapfile_parser/mapfile_rs.py:67-113`
- `src/mapfile_parser/mapfile_rs.py:128-139`

---

# Page: Symbol

# Symbol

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



The `Symbol` class represents the leaf node in the `MapFile` hierarchy. It corresponds to a specific code or data identifier (function, global variable, etc.) extracted from the linker map file. It stores information regarding the symbol's memory addresses (VRAM/VROM), size, and metadata flags used for decompilation tracking and static symbol inference.

### Data Flow and Architecture

Symbols are typically instantiated during the parsing phase (see `Parsing Engine`) and stored within a `Section` object. In the Rust core, `Symbol` implements `Serialize` and `Deserialize` via `serde` [src/rs/symbol.rs:16](), and is exposed to Python using `pyo3` bindings [src/rs/symbol.rs:15]().

#### Mapping Logic
The following diagram illustrates how the `Symbol` entity bridges the gap between raw linker output and the internal object model.

**Symbol Entity Mapping**
```mermaid
graph TD
    subgraph "Linker Map Space"
        A["0x80000400 0x000050 func_name"]
    end

    subgraph "Code Entity Space (Symbol Class)"
        B["Symbol.name"]
        C["Symbol.vram"]
        D["Symbol.size"]
        E["Symbol.is_nonmatching"]
        F["Symbol.inferred_static"]
    end

    A -- "Regex Match" --> B
    A -- "Hex Parse" --> C
    A -- "Diff/Length" --> D
    B -- "Suffix Check (.NON_MATCHING)" --> E
    D -- "Size Mismatch Injection" --> F
```
**Sources:** [src/mapfile_parser/mapfile.py:26-28](), [src/rs/symbol.rs:17-45](), [src/rs/symbol.rs:72-73]()

---

### Key Attributes and Flags

The `Symbol` struct/dataclass contains several critical fields for address space management and progress tracking:

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | The identifier name (e.g., `main`, `D_80123456`). [src/rs/symbol.rs:18]() |
| `vram` | `u64` | Virtual RAM address. [src/rs/symbol.rs:20]() |
| `size` | `u64` | Size of the symbol in bytes. Defaults to 0 for marker symbols. [src/rs/symbol.rs:22]() |
| `vrom` | `Option<u64>` | Virtual ROM address (if applicable). [src/rs/symbol.rs:24]() |
| `align` | `Option<u64>` | Alignment requirement. [src/rs/symbol.rs:26]() |
| `isNonmatching` | `bool` | `true` if the symbol name ends with `.NON_MATCHING`. [src/rs/symbol.rs:38]() |
| `nonmatchingSymExists` | `bool` | `true` if a matching symbol exists but a `.NON_MATCHING` version is also present in the section. [src/rs/symbol.rs:33]() |
| `inferredStatic` | `bool` | `true` if the symbol was injected by the parser to fill gaps in a section (usually static functions). [src/rs/symbol.rs:44]() |

**Sources:** [src/rs/symbol.rs:17-45](), [src/mapfile_parser/mapfile.py:118-138]()

---

### Core Methods and Helpers

#### Static Symbol Creation
The `new_static` method is used by the parsing engine when a gap is detected between two global symbols in a section. It marks the symbol as `inferredStatic = true`.
*   **Rust:** `Symbol::new_static(name, vram, size, vrom)` [src/rs/symbol.rs:81-83]()

#### Serialization Helpers
The library provides helpers to convert raw addresses and sizes into human-readable hex strings or machine-friendly integers, controlled by the `humanReadable` flag.

*   **`serializeVram(humanReadable)`**: Returns `0x` prefixed hex string if true, otherwise `int`. [src/mapfile_parser/mapfile.py:153-156]()
*   **`serializeSize(humanReadable)`**: Handles `None` values and formats size. [src/mapfile_parser/mapfile.py:158-163]()
*   **`serializeVrom(humanReadable)`**: Formats ROM address as a 6-digit hex string. [src/mapfile_parser/mapfile.py:165-170]()
*   **`toJson(humanReadable)`**: Aggregates the above into a dictionary. [src/mapfile_parser/mapfile.py:186-194]()

#### Data Export
*   **`to_csv()`**: Returns a comma-separated string: `name,VRAM,size`. [src/rs/symbol.rs:111-113]()
*   **`to_csv_header()`**: Returns the standard header `Symbol name,VRAM,Size in bytes`. [src/rs/symbol.rs:107-109]()

**Sources:** [src/rs/symbol.rs:85-122](), [src/mapfile_parser/mapfile.py:140-194]()

---

### Address Space Interaction

Symbols are frequently looked up by address. The `Section` and `Segment` classes provide the logic to determine if an address falls within a `Symbol`'s bounds.

**Symbol Lookup Logic**
```mermaid
flowchart TD
    Start["find_symbol_by_vram(address)"] --> Iter["Iterate symbols in Section"]
    Iter --> Exact{"sym.vram == address?"}
    Exact -- Yes --> NonMatch{"sym.is_nonmatching?"}
    NonMatch -- No --> ReturnExact["Return (sym, 0)"]
    NonMatch -- Yes --> SaveNonMatch["Save as fallback"] --> Iter
    
    Exact -- No --> Range{"vram < address < vram + size?"}
    Range -- Yes --> ReturnOffset["Return (sym, address - vram)"]
    Range -- No --> Iter
    
    Iter -- "End of list" --> Fallback{"Fallback exists?"}
    Fallback -- Yes --> ReturnFallback["Return (non_matching_sym, offset)"]
    Fallback -- No --> ReturnNone["Return None"]
```
**Sources:** [src/rs/section.rs:172-213](), [src/rs/segment.rs:123-145]()

### Implementation Details (Rust Core)

In the Rust implementation, `Symbol` implements `Hash` and `Eq` based on the combination of `name` and `vram` [src/rs/symbol.rs:125-138](). This ensures that symbols with the same name but different addresses (or vice versa) are treated as distinct entities in sets or hash maps.

The Python bindings (via `pyo3`) wrap these fields into properties, allowing the Python layer to access Rust fields like `nonmatching_sym_exists` as `nonmatchingSymExists` to maintain camelCase conventions [src/rs/symbol.rs:235-243]().

**Sources:** [src/rs/symbol.rs:124-250]()

---

# Page: Lookup and Comparison Types

# Lookup and Comparison Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mapfile_parser/mapfile.py](src/mapfile_parser/mapfile.py)
- [src/mapfile_parser/mapfile_parser.pyi](src/mapfile_parser/mapfile_parser.pyi)
- [src/mapfile_parser/progress_stats.py](src/mapfile_parser/progress_stats.py)
- [src/mapfile_parser/utils.py](src/mapfile_parser/utils.py)
- [src/rs/found_symbol_info.rs](src/rs/found_symbol_info.rs)
- [src/rs/maps_comparison_info.rs](src/rs/maps_comparison_info.rs)
- [src/rs/maybe_found_symbol_info.rs](src/rs/maybe_found_symbol_info.rs)
- [src/rs/progress_stats.rs](src/rs/progress_stats.rs)
- [src/rs/symbol_comparison_info.rs](src/rs/symbol_comparison_info.rs)

</details>



This page details the specialized data structures used for symbol lookup results and binary/map comparison operations. These types provide rich metadata beyond the core `MapFile` hierarchy, facilitating human-readable reporting and automated diffing logic.

## Symbol Lookup Information

When searching for a symbol within a `MapFile` or `Segment`, the library returns structures that encapsulate not just the symbol itself, but its context (parent section/segment) and any relative offset if the search was performed by address.

### FoundSymbolInfo
`FoundSymbolInfo` represents a symbol that has been definitively located within a specific section.

*   **Fields**:
    *   `section`: A reference to the `Section` containing the symbol [src/rs/found_symbol_info.rs:10-10]().
    *   `symbol`: A reference to the `Symbol` object [src/rs/found_symbol_info.rs:12-12]().
    *   `offset`: An integer representing the distance from the symbol's start address to the requested address [src/rs/found_symbol_info.rs:14-14]().

*   **Key Methods**:
    *   `getAsStr()`: Returns a formatted string containing the symbol name, VRAM, VROM, size, and filepath [src/rs/found_symbol_info.rs:34-36]().
    *   `getAsStrPlusOffset()`: If the offset is non-zero, it produces a string describing the location relative to the symbol (e.g., "0x800010 is at 0x10 bytes inside...") [src/rs/found_symbol_info.rs:48-50]().

### MaybeFoundSymbolInfo
`MaybeFoundSymbolInfo` is used when a lookup address falls within a `Section` but does not exactly match a known global symbol's boundaries, or when providing a hint about a symbol that might not be globally visible [src/rs/maybe_found_symbol_info.rs:9-14]().

*   **Fields**:
    *   `segment`: The parent `Segment` [src/rs/maybe_found_symbol_info.rs:10-10]().
    *   `section`: The parent `Section` [src/rs/maybe_found_symbol_info.rs:11-11]().
    *   `symbol`: An optional `Symbol`. If `None`, the address is in the section but no specific symbol was matched [src/rs/maybe_found_symbol_info.rs:12-12]().
    *   `offset`: The offset into the section or symbol [src/rs/maybe_found_symbol_info.rs:13-13]().

### Mapping Code Entities to Lookup Concepts
The following diagram illustrates how the lookup classes bridge the gap between a raw address query and the `MapFile` object model.

**Symbol Lookup Data Flow**
```mermaid
graph TD
    Query["Address Query (VRAM/VROM)"] --> Find["Segment.findSymbolByVram()"]
    Find --> Match{"Symbol Found?"}
    
    Match -- "Yes" --> FSI["FoundSymbolInfo"]
    Match -- "In Section, but no Sym" --> MFSI["MaybeFoundSymbolInfo"]
    
    subgraph "Code Entity Space"
        FSI
        MFSI
        Sect["Section (context)"]
        Sym["Symbol (target)"]
    end
    
    FSI --> Sect
    FSI --> Sym
    MFSI --> Sect
    MFSI -.-> Sym
```
Sources: [src/rs/found_symbol_info.rs:8-15](), [src/rs/maybe_found_symbol_info.rs:8-14](), [src/mapfile_parser/mapfile.py:38-79]()

---

## Comparison and Diffing Types

These types are primarily used by the `bss_check` and `first_diff` frontends to track differences between two map files (typically an "expected" base map and a "build" map generated during development).

### SymbolComparisonInfo
This class stores the state of a single symbol across two different map files.

*   **Fields**:
    *   `symbol`: The symbol being compared [src/rs/symbol_comparison_info.rs:8-8]().
    *   `buildAddress`: The VRAM address in the current build [src/rs/symbol_comparison_info.rs:10-10]().
    *   `buildFile`: The `Section` containing the symbol in the build [src/rs/symbol_comparison_info.rs:12-12]().
    *   `expectedAddress`: The VRAM address in the reference map [src/rs/symbol_comparison_info.rs:14-14]().
    *   `expectedFile`: The `Section` containing the symbol in the reference map [src/rs/symbol_comparison_info.rs:16-16]().

#### Address Normalization Logic
The `diff()` method calculates the shift between the build and expected addresses [src/rs/symbol_comparison_info.rs:36-61](). 

To minimize "noise" caused by an early section shifting all subsequent symbols, the logic implements **Section-Relative Normalization**:
1.  If `buildFile` and `expectedFile` exist and have the same `filepath` [src/rs/symbol_comparison_info.rs:51-53]().
2.  Subtract the section's VRAM from the symbol's VRAM for both build and expected [src/rs/symbol_comparison_info.rs:54-55]().
3.  Calculate the difference based on these relative offsets [src/rs/symbol_comparison_info.rs:60-60]().

This ensures that if a file stays the same size but is moved to a different address because a *previous* file grew, the `diff()` will report `0` for symbols within that file.

### MapsComparisonInfo
A container for the results of a full map comparison [src/rs/maps_comparison_info.rs:9-15]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `badFiles` / `bad_sections` | `HashSet<Section>` | Sections that exist in both maps but differ in size or content. |
| `missingFiles` / `missing_sections` | `HashSet<Section>` | Sections present in the expected map but missing from the build. |
| `comparedList` | `Vec<SymbolComparisonInfo>` | A list of individual symbol comparisons. |

Sources: [src/rs/symbol_comparison_info.rs:6-62](), [src/rs/maps_comparison_info.rs:8-25](), [src/mapfile_parser/mapfile.py:81-115]()

---

## Python Bindings (PyO3)

The Rust implementation provides Python-compatible versions of these classes using `pyo3`. These are prefixed with `Py` in Rust but exposed to Python under their natural names.

**Comparison of Type Implementations**

| Rust Core Type | Python Binding Class | Python Module |
| :--- | :--- | :--- |
| `FoundSymbolInfo` | `PyFoundSymbolInfo` | `mapfile_parser.FoundSymbolInfo` |
| `SymbolComparisonInfo` | `PySymbolComparisonInfo` | `mapfile_parser.SymbolComparisonInfo` |
| `MapsComparisonInfo` | `PyMapsComparisonInfo` | `mapfile_parser.MapsComparisonInfo` |

### Python Binding Logic
The Python bindings (e.g., `PyFoundSymbolInfo`) act as wrappers that clone data when passing between the two languages. For example, `PyFoundSymbolInfo` implements `From` traits to convert to and from the internal Rust `FoundSymbolInfo` [src/rs/found_symbol_info.rs:155-165]().

**Binding Translation Diagram**
```mermaid
graph LR
    subgraph "Rust Core (src/rs/)"
        R_FSI["FoundSymbolInfo<'a>"]
        R_SCI["SymbolComparisonInfo<'a>"]
    end

    subgraph "Python Bindings (PyO3)"
        Py_FSI["PyFoundSymbolInfo"]
        Py_SCI["PySymbolComparisonInfo"]
    end

    subgraph "Python Environment"
        P_FSI["mapfile_parser.FoundSymbolInfo"]
        P_SCI["mapfile_parser.SymbolComparisonInfo"]
    end

    R_FSI <-->|Clone/Convert| Py_FSI
    R_SCI <-->|Clone/Convert| Py_SCI
    Py_FSI --- P_FSI
    Py_SCI --- P_SCI
```
Sources: [src/rs/found_symbol_info.rs:77-166](), [src/rs/symbol_comparison_info.rs:66-188](), [src/rs/maps_comparison_info.rs:35-132]()

---

# Page: ProgressStats and SymbolDecompState

# ProgressStats and SymbolDecompState

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mapfile_parser/mapfile_parser.pyi](src/mapfile_parser/mapfile_parser.pyi)
- [src/mapfile_parser/progress_stats.py](src/mapfile_parser/progress_stats.py)
- [src/mapfile_parser/utils.py](src/mapfile_parser/utils.py)
- [src/rs/found_symbol_info.rs](src/rs/found_symbol_info.rs)
- [src/rs/maps_comparison_info.rs](src/rs/maps_comparison_info.rs)
- [src/rs/parser.rs](src/rs/parser.rs)
- [src/rs/progress_stats.rs](src/rs/progress_stats.rs)
- [src/rs/symbol_comparison_info.rs](src/rs/symbol_comparison_info.rs)
- [src/rs/symbol_decomp_state.rs](src/rs/symbol_decomp_state.rs)
- [tests/check_progress_nonmatchings.py](tests/check_progress_nonmatchings.py)
- [tests/update_outputs.py](tests/update_outputs.py)

</details>



This page details the progress-tracking mechanisms within the `mapfile_parser` codebase. It covers the `ProgressStats` class, which aggregates decompilation progress, its percentage calculations, and its integration with the frogress export format. Additionally, it explains the `SymbolDecompState` enum, which categorizes symbols as decompiled or undecompiled, and the `SymbolDecompStateIter` pipeline used to determine this state.

## ProgressStats

The `ProgressStats` class [src/mapfile_parser/progress_stats.py:11-14]() is a core component for tracking the decompilation progress of a project. It maintains two primary fields: `undecompedSize` and `decompedSize`. These fields store the total size in bytes of symbols that are yet to be decompiled and those that have already been decompiled, respectively.

```python
@dataclasses.dataclass
class ProgressStats:
    undecompedSize: int = 0
    decompedSize: int = 0
```
Sources: [src/mapfile_parser/progress_stats.py:11-14]()

### Fields

*   `undecompedSize`: An integer representing the cumulative size (in bytes) of all symbols identified as undecompiled. [src/mapfile_parser/progress_stats.py:12]()
*   `decompedSize`: An integer representing the cumulative size (in bytes) of all symbols identified as decompiled. [src/mapfile_parser/progress_stats.py:13]()

### Percentage Calculations

`ProgressStats` provides several methods for calculating percentages based on the `undecompedSize` and `decompedSize`:

*   `total()`: Returns the sum of `undecompedSize` and `decompedSize`, representing the total size of all tracked symbols. [src/mapfile_parser/progress_stats.py:16-18]()
*   `undecompedPercentage()`: Calculates the percentage of undecompiled code relative to the total size within the current `ProgressStats` instance. [src/mapfile_parser/progress_stats.py:20-22]()
*   `decompedPercentage()`: Calculates the percentage of decompiled code relative to the total size within the current `ProgressStats` instance. [src/mapfile_parser/progress_stats.py:24-26]()
*   `undecompedPercentageTotal(totalStats: ProgressStats)`: Calculates the percentage of undecompiled code relative to the total size of a *different* `ProgressStats` instance (e.g., the overall project total). [src/mapfile_parser/progress_stats.py:28-30]()
*   `decompedPercentageTotal(totalStats: ProgressStats)`: Calculates the percentage of decompiled code relative to the total size of a *different* `ProgressStats` instance. [src/mapfile_parser/progress_stats.py:32-34]()

These methods are crucial for displaying progress in a human-readable format, often used in CLI outputs or reports.

### Frogress Export Format

The `getAsFrogressEntry(self, name: str)` method [src/mapfile_parser/progress_stats.py:36-40]() prepares the progress data for integration with the frogress tracking system. It returns a dictionary formatted as expected by frogress, containing the decompiled size and the total size under specific keys.

```python
    def getAsFrogressEntry(self, name: str) -> dict[str, int]:
        categories: dict[str, int] = {}
        categories[name] = self.decompedSize
        categories[f"{name}/total"] = self.total
        return categories
```
Sources: [src/mapfile_parser/progress_stats.py:36-40]()

This method is used by the `upload_frogress` frontend to send progress updates to a frogress server. [src/mapfile_parser/utils.py:55-61]()

### Example Usage

The `tests/check_progress_nonmatchings.py` script demonstrates how `ProgressStats` is used to calculate and verify decompilation progress. It iterates through map file segments and sections, determining the decompilation state of each symbol and accumulating sizes.

```python
def getProgressFromMapFile(
    mapFile: mapfile_parser.MapFile,
    aliases: dict[str, str] = dict(),
    pathIndex: int = 2,
) -> tuple[mapfile_parser.ProgressStats, dict[str, mapfile_parser.ProgressStats]]:
    totalStats = mapfile_parser.ProgressStats()
    progressPerFolder: dict[str, mapfile_parser.ProgressStats] = dict()

    for segment in mapFile:
        for file in segment:
            if len(file) == 0:
                continue

            folder = file.filepath.parts[pathIndex]
            if folder in aliases:
                folder = aliases[folder]

            if folder not in progressPerFolder:
                progressPerFolder[folder] = mapfile_parser.ProgressStats()

            for func in file:
                if func.name.endswith(".NON_MATCHING"):
                    continue

                funcNonMatching = f"{func.name}.NON_MATCHING"

                funcSize = func.size
                assert funcSize is not None

                if mapFile.findSymbolByName(funcNonMatching) is not None:
                    totalStats.undecompedSize += funcSize
                    progressPerFolder[folder].undecompedSize += funcSize
                else:
                    totalStats.decompedSize += funcSize
                    progressPerFolder[folder].decompedSize += funcSize

    return totalStats, progressPerFolder
```
Sources: [tests/check_progress_nonmatchings.py:15-51]()

This function calculates `totalStats` for the entire map file and `progressPerFolder` for individual folders, demonstrating how progress can be tracked at different granularities.

## SymbolDecompState

The `SymbolDecompState` enum [src/rs/symbol_decomp_state.rs:8-14]() is a Rust enum that categorizes the decompilation status of a `Symbol`. It has two variants:

*   `Decomped(&'sect symbol::Symbol)`: Indicates that the symbol has been decompiled. This typically means it's handled by a compiler rather than being an automatically disassembled artifact. [src/rs/symbol_decomp_state.rs:10-11]()
*   `Undecomped(&'sect symbol::Symbol)`: Indicates that the symbol has not yet been decompiled. This usually implies it was generated from an automatic disassembly. [src/rs/symbol_decomp_state.rs:13-14]()

Sources: [src/rs/symbol_decomp_state.rs:8-14]()

### SymbolDecompStateIter Pipeline

The `SymbolDecompStateIter` struct [src/rs/symbol_decomp_state.rs:17-23]() and its `Iterator` implementation [src/rs/symbol_decomp_state.rs:40-72]() provide a pipeline for iterating through the symbols within a `Section` and determining their `SymbolDecompState`.

**Diagram: SymbolDecompStateIter Pipeline**
```mermaid
graph TD
    A[Start Iteration] --> B{Get Next Symbol `sym`};
    B --> C{Is `sym.is_nonmatching`?};
    C -- Yes --> B;
    C -- No --> D{Is `sym.inferred_static`?};
    D -- Yes --> E[Return Decomped(`sym`)];
    D -- No --> F{Is `whole_file_is_undecomped` OR `sym.nonmatching_sym_exists`?};
    F -- Yes --> G[Return Undecomped(`sym`)];
    F -- No --> H{Is `functions_path` available?};
    H -- Yes --> I{Does `functions_path/sym.name.s` exist?};
    I -- Yes --> G;
    I -- No --> E;
    H -- No --> E;
    E --> J[Continue Iteration];
    G --> J;
    J --> K{More Symbols?};
    K -- Yes --> B;
    K -- No --> L[End Iteration];
```
Sources: [src/rs/symbol_decomp_state.rs:40-72]()

The iterator's logic for determining the state of a symbol `sym` is as follows:

1.  **Skip `.NON_MATCHING` symbols**: The iterator first skips any symbols whose `is_nonmatching` flag is true. These are typically placeholder symbols and not relevant for decompilation progress. [src/rs/symbol_decomp_state.rs:45-52]()
2.  **Inferred Static**: If `sym.inferred_static` is true, the symbol is considered `Decomped`. Inferred static symbols are those whose decompilation status can be deduced from other information, often implying they are part of the decompiled codebase. [src/rs/symbol_decomp_state.rs:60-61]()
3.  **Whole File Undecompiled or Non-Matching Symbol Exists**: If the `whole_file_is_undecomped` flag is set for the current section, or if `sym.nonmatching_sym_exists` is true, the symbol is considered `Undecomped`. The `whole_file_is_undecomped` flag indicates that the entire source file corresponding to the section is not yet decompiled. `nonmatching_sym_exists` means there's a `.NON_MATCHING` counterpart for this symbol, explicitly marking it as undecompiled. [src/rs/symbol_decomp_state.rs:62-63]()
4.  **Check for Assembly File**: If a `functions_path` is provided, the iterator checks if an assembly file (`sym.name.s`) exists at that path. If it does, the symbol is considered `Undecomped`, implying it's still being assembled from source. [src/rs/symbol_decomp_state.rs:64-67]()
5.  **Default to Decomped**: If none of the above conditions are met, the symbol is considered `Decomped` by default. [src/rs/symbol_decomp_state.rs:70]()

This pipeline allows for a flexible and robust way to categorize symbols, which then feeds into the `ProgressStats` calculations.

**Diagram: Progress Tracking Data Flow**
```mermaid
graph TD
    A[MapFile] --> B{Iterate Segments};
    B --> C{Iterate Sections};
    C --> D{Iterate Symbols via SymbolDecompStateIter};
    D -- Symbol `sym` --> E{Determine SymbolDecompState};
    E -- Decomped --> F[Add `sym.size` to ProgressStats.decompedSize];
    E -- Undecomped --> G[Add `sym.size` to ProgressStats.undecompedSize];
    F --> H[Aggregate ProgressStats];
    G --> H;
    H --> I[Calculate Percentages];
    I --> J[Generate Frogress Entry];
    J --> K[CLI Output / Report];

    subgraph SymbolDecompState Logic
        E -- `sym.inferred_static` --> E_Decomped[Decomped];
        E -- `whole_file_is_undecomped` OR `sym.nonmatching_sym_exists` --> E_Undecomped[Undecomped];
        E -- `functions_path` AND `sym.name.s` exists --> E_Undecomped;
        E -- Else --> E_Decomped;
    end
```
Sources:
[src/mapfile_parser/progress_stats.py:11-14]()
[src/rs/symbol_decomp_state.rs:8-14]()
[src/rs/symbol_decomp_state.rs:40-72]()
[tests/check_progress_nonmatchings.py:15-51]()

---

# Page: Parsing Engine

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

# Page: Supported Linker Formats

# Supported Linker Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/rs/parser.rs](src/rs/parser.rs)
- [src/rs/symbol_decomp_state.rs](src/rs/symbol_decomp_state.rs)
- [tests/check_progress_nonmatchings.py](tests/check_progress_nonmatchings.py)
- [tests/update_outputs.py](tests/update_outputs.py)

</details>



The `mapfile_parser` library is designed to be a versatile tool for decompilation projects, supporting various linker map outputs common in retro-engineering (e.g., Nintendo 64, GameCube, Wii). The engine identifies structural patterns in the map text to normalize data into a unified `MapFile` object model [README.md:10-20]().

## Format Identification Engine

The primary entry point for parsing is `new_from_map_str` (or `new_from_map_file`), which utilizes a guessing engine to determine the linker format [src/rs/parser.rs:51-56]().

### Guessing Logic in `parse_map_contents`
The parser applies a sequence of checks to the raw string to route it to the appropriate specialized parser:
1.  **Clang lld**: Checks for the presence of the specific header string: `VMA LMA Size Align Out In Symbol` [src/rs/parser.rs:140-145]().
2.  **Metrowerks mwld**: Checks if the file starts with `"Link map of "` or contains the string `" section layout"` [src/rs/parser.rs:146-149]().
3.  **GNU ld**: If no other format matches, the engine defaults to the GNU ld parser [src/rs/parser.rs:150-154]().

### Format Guessing Data Flow
The following diagram illustrates how raw map text is associated with specific code entities during the guessing phase.

**Linker Detection Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputStr["Raw Map String"]
        GnuPattern["Default Fallback"]
        LldPattern["'VMA LMA Size...'"]
        MwPattern["'Link map of...'"]
    end

    subgraph "Code Entity Space"
        Entry["MapFile::new_from_map_str"]
        Guesser["MapFile::parse_map_contents"]
        GnuParser["MapFile::parse_map_contents_gnu"]
        LldParser["MapFile::parse_map_contents_lld"]
        MwParser["MapFile::parse_map_contents_mw"]
    end

    InputStr --> Entry
    Entry --> Guesser
    Guesser -- "regex_lld_header.is_match" --> LldParser
    Guesser -- "starts_with('Link map of')" --> MwParser
    Guesser -- "Else" --> GnuParser
```
Sources: [src/rs/parser.rs:51-56](), [src/rs/parser.rs:139-155]()

---

## 1. GNU ld
The GNU linker format is the most common in N64 decompilation. It is characterized by a hierarchical layout of segments, sections, and symbols, often spanning multiple lines.

### Key Regex Patterns
The GNU parser relies on several complex regex patterns to handle line breaks and metadata [src/rs/parser.rs:170-181]():
*   **Segment Entry**: `(?P<name>([^\s]+)?)\s+(?P<vram>0x[^\s]+)\s+(?P<size>0x[^\s]+)\s+(?P<loadaddress>(load address)?)\s+(?P<vrom>0x[^\s]+)`
*   **Section Alone**: Used when a section name is on its own line: `^\s+(?P<section>[^*][^\s]+)\s*$`
*   **Symbol Entry**: `^\s+(?P<vram>0x[^\s]+)\s+(?P<name>[^\s]+)$`

### Implementation Details
*   **Preprocessing**: GNU maps often split entries across lines. The `preprocess_map_data_gnu` function joins these lines to ensure the regex can capture the full context [src/rs/parser.rs:183]().
*   **Fill Handling**: Recognizes `*fill*` patterns to account for alignment padding [src/rs/parser.rs:176-178]().

Sources: [src/rs/parser.rs:168-181](), [src/rs/parser.rs:183-190]()

---

## 2. Clang lld
Modern LLVM-based toolchains produce a tabular map format. Unlike GNU ld, `ld.lld` typically provides VMA (Virtual Memory Address) and LMA (Load Memory Address) explicitly in columns.

### Structural Differences
| Feature | GNU ld | Clang lld |
| :--- | :--- | :--- |
| **Header** | None (usually) | `VMA LMA Size Align Out In Symbol` |
| **Hierarchy** | Indentation based | Columnar / Tabular |
| **Symbols** | Nested under files | Listed alongside VMA/LMA |

### Implementation
The `parse_map_contents_lld` function processes these columns. It is specifically designed to handle the `Align` and `LMA` fields which facilitate easier VROM calculation compared to GNU maps [src/rs/parser.rs:73-78](), [src/rs/parser.rs:140-145]().

Sources: [src/rs/parser.rs:73-78](), [src/rs/parser.rs:140-145](), [README.md:19]()

---

## 3. Metrowerks mwld
Used primarily for GameCube and Wii projects (e.g., *The Legend of Zelda: The Wind Waker*). This format is significantly different, often including a "section layout" table and a "Memory map" summary.

### Version Support
*   **mwld 2.7+**: Support for newer Metrowerks linkers was added in version 2.9.4 [CHANGELOG.md:123-124]().
*   **Alignment**: The parser extracts the alignment column to ensure symbol boundaries are respected [CHANGELOG.md:161-162]().

### Structural Logic
The Metrowerks parser identifies sections via the "section layout" block. It handles specific `*fill*` markers differently than GNU, as Metrowerks uses them to denote padding between objects [CHANGELOG.md:125]().

**Metrowerks Parsing Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        MapHeader["'Link map of'"]
        LayoutTable["'section layout'"]
        FillEntry["'*fill*' padding"]
    end

    subgraph "Code Entity Space"
        MwParser["MapFile::parse_map_contents_mw"]
        FillHandler["Section::isFill"]
        AlignParser["mwld alignment column logic"]
    end

    MapHeader --> MwParser
    LayoutTable --> MwParser
    MwParser --> FillHandler
    MwParser --> AlignParser
```
Sources: [src/rs/parser.rs:84-88](), [CHANGELOG.md:123-126](), [CHANGELOG.md:161-162]()

---

## Comparison of Supported Formats

| Format | Identifier | VROM Calculation | Common Use Case |
| :--- | :--- | :--- | :--- |
| **GNU ld** | Default | Inferred or `load address` | N64 (IDO/GCC) |
| **Clang lld** | `VMA LMA Size...` | Explicit `LMA` column | Modern N64/Cross-platform |
| **Metrowerks** | `Link map of` | Section layout table | GameCube / Wii |

Sources: [src/rs/parser.rs:139-155](), [README.md:17-20](), [CHANGELOG.md:192-194]()

---

# Page: Parsing Pipeline and Post-Processing

# Parsing Pipeline and Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mapfile_parser/mapfile.py](src/mapfile_parser/mapfile.py)
- [src/rs/parser.rs](src/rs/parser.rs)
- [src/rs/symbol_decomp_state.rs](src/rs/symbol_decomp_state.rs)
- [tests/check_progress_nonmatchings.py](tests/check_progress_nonmatchings.py)
- [tests/update_outputs.py](tests/update_outputs.py)

</details>



This page describes the end-to-end lifecycle of transforming a raw linker map file into a structured `MapFile` object. The process involves initial string cleanup, regex-based data extraction, and a series of post-processing fixups to ensure data integrity, especially regarding symbol sizes and VROM addresses.

## The Parsing Lifecycle

The parsing pipeline is initiated via factory methods like `MapFile::new_from_map_str` [[src/rs/parser.rs:51-56]](). The engine automatically detects the linker format (GNU ld, LLVM lld, or Metrowerks mwld) and routes the data to the appropriate parser [[src/rs/parser.rs:139-155]]().

### 1. Preprocessing
Before extraction, the raw map text undergoes format-specific cleaning. For GNU ld, `preprocess_map_data_gnu` handles common artifacts like line breaks inserted by the linker when a section name is too long [[src/rs/parser.rs:183]]().

### 2. Regex-Based Extraction
The core extraction uses a set of compiled regular expressions to identify segments, sections, and symbols.
*   **Segments**: Identified by name, VRAM, size, and VROM [[src/rs/parser.rs:179-181]]().
*   **Sections**: Identified by their path and memory bounds [[src/rs/parser.rs:171]]().
*   **Symbols**: Extracted from the lines following a section, filtering out banned names like `gcc2_compiled.` [[src/rs/parser.rs:15-20]]().

### 3. Post-Processing and Fixups
Once the initial object tree is built, several passes are performed to fill in missing data and correct linker-specific quirks.

#### Size Calculation (`post_process_segments_gnu`)
GNU map files often do not explicitly state the size of every symbol. The parser calculates symbol sizes by taking the difference between the VRAM of a symbol and the VRAM of the subsequent symbol in the same section [[src/rs/parser.rs:252-258]]().

#### NON_MATCHING Fixups
In decompilation projects, `.NON_MATCHING` markers are used to denote functions that are functionally equivalent but not byte-identical.
*   `fixup_non_matching_symbols_for_section`: Scans for pairs of symbols where one has a `.NON_MATCHING` suffix.
*   It sets the `nonmatching_sym_exists` flag on the base symbol [[src/rs/symbol.rs:60]]() and marks the marker symbol with `is_nonmatching = true` [[src/rs/symbol.rs:61]]().
*   This is critical for progress tracking logic in `SymbolDecompStateIter` [[src/rs/symbol_decomp_state.rs:41-72]]().

#### Static Symbol Injection (`fill_static_symbols`)
Linker maps typically only list global symbols. To provide a complete view, the parser can "inject" static symbols if provided with external information, marking them with the `inferred_static` flag [[src/rs/symbol.rs:62]]().

#### VROM Address Calculation
While VRAM (Virtual Runtime Address) is usually explicit, VROM (Virtual ROM Address) may only be provided at the Segment level [[src/rs/parser.rs:179]](). The parser propagates these addresses down to Sections and Symbols by calculating offsets relative to the Segment's start VRAM.

### Parsing Logic Data Flow

The following diagram illustrates the transition from raw text to the internal Rust core entities.

**Diagram: Parsing Pipeline Flow**
```mermaid
graph TD
    subgraph "Natural Language / File Space"
        A["Raw Map File Text"]
        B["Linker Format (GNU/LLD/MW)"]
    end

    subgraph "Code Entity Space (src/rs/parser.rs)"
        C["MapFile::new_from_map_str"]
        D["preprocess_map_data_gnu"]
        E["regex_section_data_entry"]
        F["regex_function_entry"]
    end

    subgraph "Post-Processing (src/rs/mapfile.rs)"
        G["post_process_segments_gnu"]
        H["fixup_non_matching_symbols"]
        I["VROM Calculation"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I
    I --> J["Final MapFile Object"]
```
**Sources:** [src/rs/parser.rs:51-183](), [src/rs/mapfile.rs:1-100](), [src/rs/symbol.rs:55-65]()

---

## Implementation Details

### GNU Parser Logic
The GNU parser maintains a `temp_segment_list` starting with a placeholder segment [[src/rs/parser.rs:185]](). As it iterates through the preprocessed lines:
1.  It detects new **Segments** and appends them to the list [[src/rs/parser.rs:222-243]]().
2.  It detects **Sections** (files) and adds them to the current segment [[src/rs/parser.rs:209-220]]().
3.  It captures **Symbols** and associates them with the last active section [[src/rs/parser.rs:198-207]]().

### VROM and Alignment
The parser handles `*fill*` blocks, which represent padding inserted by the linker to satisfy alignment requirements. These are treated as special symbols or section properties to ensure the VRAM/VROM continuity is preserved [[src/rs/parser.rs:177-178]]().

**Diagram: Entity Association Map**
```mermaid
graph LR
    subgraph "Code Entity Space"
        MapFile["MapFile (class)"]
        Segment["Segment (class)"]
        Section["Section (class)"]
        Symbol["Symbol (class)"]
    end

    subgraph "Parser Logic (src/rs/parser.rs)"
        NewFrom["new_from_map_str"]
        ParseGnu["parse_map_contents_gnu"]
        RegexSym["regex_function_entry"]
        RegexSect["regex_section_data_entry"]
    end

    NewFrom --> ParseGnu
    ParseGnu --> RegexSect
    ParseGnu --> RegexSym
    
    RegexSect -- "Instantiates" --> Section
    RegexSym -- "Instantiates" --> Symbol
    Section -- "Stored in" --> Segment
    Segment -- "Stored in" --> MapFile
```
**Sources:** [src/rs/parser.rs:24-88](), [src/rs/parser.rs:168-250](), [src/mapfile_parser/mapfile.py:118-225]()

### Post-Processing Summary Table

| Step | Function/Logic | Purpose |
| :--- | :--- | :--- |
| **Preprocessing** | `preprocess_map_data_gnu` | Joins wrapped lines and removes noise. |
| **Size Fixup** | `post_process_segments_gnu` | Calculates symbol `size` via VRAM adjacency. |
| **Non-Matching** | `fixup_non_matching_symbols` | Links `func` and `func.NON_MATCHING` symbols. |
| **VROM Mapping** | `vrom` calculation | Maps VRAM offsets to physical ROM addresses. |
| **Static Injection** | `fill_static_symbols` | Adds symbols not exported to the global map. |

**Sources:** [src/rs/parser.rs:183-258](), [src/rs/symbol.rs:55-70](), [tests/check_progress_nonmatchings.py:71-80]()

---

# Page: Partially Linked Files (PLF) Resolution

# Partially Linked Files (PLF) Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mapfile_parser/frontends/pj64_syms.py](src/mapfile_parser/frontends/pj64_syms.py)
- [src/mapfile_parser/frontends/progress.py](src/mapfile_parser/frontends/progress.py)
- [src/mapfile_parser/mapfile.py](src/mapfile_parser/mapfile.py)
- [src/rs/mapfile.rs](src/rs/mapfile.rs)
- [src/rs/section.rs](src/rs/section.rs)
- [src/rs/segment.rs](src/rs/segment.rs)
- [src/rs/symbol.rs](src/rs/symbol.rs)

</details>



Partially Linked Files (PLF) resolution is a post-processing step in `mapfile_parser` used when a main executable is linked against object files that were themselves pre-linked from other objects (a common pattern in large software projects or specific SDKs). In these cases, the primary map file only contains information about the combined partial segment, obscuring the individual symbols and sections contained within the original source files.

## The PLF Concept

When a linker creates a partially linked object, the resulting map file for the final executable treats that object as a single unit. The `mapfile_parser` can "unpack" these units by recursively parsing the map files of the partially linked objects and rebasing their internal addresses to match their location in the final executable [src/mapfile_parser/mapfile.py:756-787]().

### Address Rebasing Logic
The core of PLF resolution is the rebasing of VRAM. When a `Section` (representing a file in the main map) is identified as a PLF, its internal symbols and sub-sections must be shifted. The formula used is:

`sect_temp.vram += sect.vram - partial_segment.vram`

Where:
*   `sect.vram`: The VRAM address of the partially linked object in the **main** map file [src/mapfile_parser/mapfile.py:778]().
*   `partial_segment.vram`: The VRAM address where the object thought it was located during its **own** partial link [src/mapfile_parser/mapfile.py:778]().
*   `sect_temp.vram`: The resulting absolute VRAM address for the symbol/section in the final binary [src/mapfile_parser/mapfile.py:778]().

## Implementation Flow

The resolution is handled by `resolvePartiallyLinkedFiles` which serves as a wrapper for the recursive `_resolvePlfImpl` method [src/mapfile_parser/mapfile.py:789-803]().

### PLF Resolution Data Flow
The following diagram illustrates how the `plfResolver` callback bridges the main `MapFile` object with external map files on disk.

"PLF Resolution Data Flow"
```mermaid
graph TD
    subgraph "Main Map Context"
        [MapFile] -- "iterates" --> [Segment]
        [Segment] -- "iterates" --> [Section]
    end

    [Section] -- "filepath" --> [plfResolver_Callback]
    [plfResolver_Callback] -- "Finds .map for .o" --> [Disk]
    [Disk] -- "Raw Text" --> [MapFile_newFromMapFile]
    
    subgraph "Rebasing Logic"
        [MapFile_newFromMapFile] -- "Partial Map" --> [_resolve_plf_impl]
        [_resolve_plf_impl] -- "Calculate Offset" --> [Offset_Calc]
        [Offset_Calc] -- "sect.vram - partial.vram" --> [Apply_Shift]
    end

    [Apply_Shift] -- "Flattened Sections" --> [New_MapFile]

```
Sources: [src/mapfile_parser/mapfile.py:756-803](), [src/mapfile_parser/frontends/progress.py:29-30]()

## Key Functions and Classes

### `plfResolver` Callback Pattern
The frontends (like `progress` or `pj64_syms`) do not know the project-specific logic for finding partial map files. Instead, they accept a `plfResolver` callback [src/mapfile_parser/frontends/progress.py:25]().

In the CLI, this is often configured via the `-x` or `--plf-ext` argument [src/mapfile_parser/frontends/progress.py:196-200](). If provided, a resolver is created that checks if a file with a specific extension (e.g., `.o`) has a corresponding `.map` file in the same directory [src/mapfile_parser/frontends/progress.py:105-112]().

### Implementation Details

| Function | Role | Source |
| :--- | :--- | :--- |
| `resolvePartiallyLinkedFiles` | Public API to trigger resolution on a `MapFile` instance. | [src/mapfile_parser/mapfile.py:789]() |
| `_resolvePlfImpl` | Recursive implementation that performs the VRAM arithmetic and symbol flattening. | [src/mapfile_parser/mapfile.py:756]() |
| `MapFile.newFromMapFile` | Used within the resolver to parse the sub-map files. | [src/mapfile_parser/mapfile.py:770]() |

### Code Entity Relationships
This diagram shows how the PLF resolution logic interacts with the core data models defined in both Python and Rust (via bindings).

"PLF Code Entity Space"
```mermaid
classDiagram
    class MapFile {
        +segmentsList: List~Segment~
        +resolvePartiallyLinkedFiles(plfResolver)
        +getProgress(asmPath, nonmatchingsPath)
    }
    class Section {
        +filepath: Path
        +vram: int
        +symbols: List~Symbol~
    }
    class Symbol {
        +name: str
        +vram: int
    }
    
    MapFile "1" *-- "many" Segment
    Segment "1" *-- "many" Section
    Section "1" *-- "many" Symbol

    MapFile ..> Section : "Extracts filepath for resolver"
    Section <.. MapFile : "Replaces one Section with many from PLF"
```
Sources: [src/mapfile_parser/mapfile.py:37-40](), [src/mapfile_parser/mapfile.py:219-223](), [src/mapfile_parser/mapfile.py:756-803]()

## Frontend Integration

The PLF resolution is typically invoked immediately after parsing the main map file but before performing analysis like progress tracking or symbol export.

Example from `getProgress`:
1.  Parse main map: `mapFile = mapfile.MapFile.newFromMapFile(mapPath)` [src/mapfile_parser/frontends/progress.py:27]()
2.  Filter sections: `mapFile.filterBySectionType(".text")` [src/mapfile_parser/frontends/progress.py:28]()
3.  Resolve PLFs: `mapFile = mapFile.resolvePartiallyLinkedFiles(plfResolver)` [src/mapfile_parser/frontends/progress.py:30]()
4.  Calculate stats: `mapFile.getProgress(...)` [src/mapfile_parser/frontends/progress.py:32]()

Sources:
* [src/mapfile_parser/mapfile.py:756-803]()
* [src/mapfile_parser/frontends/progress.py:18-37]()
* [src/mapfile_parser/frontends/pj64_syms.py:26-45]()

---

# Page: Rust Core and Python Bindings

# Rust Core and Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [src/mapfile_parser/frontends/objdiff_report.py](src/mapfile_parser/frontends/objdiff_report.py)
- [src/rs/lib.rs](src/rs/lib.rs)

</details>



The `mapfile_parser` library utilizes a hybrid architecture where a high-performance **Rust core** handles the heavy lifting of parsing, data manipulation, and iteration, while a **Python layer** provides a developer-friendly interface and CLI frontends. This design allows the library to achieve native speeds for large map files while remaining easily integrable into the Python-based build systems common in decompilation projects.

## Hybrid Architecture Overview

The system is structured as a Rust crate that can be compiled either as a standalone library or as a Python extension module using `pyo3`.

### Architecture Diagram: Rust-Python Bridge

This diagram illustrates how the Python classes wrap the underlying Rust implementations.

```mermaid
graph TD
    subgraph "Python Space (mapfile_parser)"
        PY_MF["class MapFile"]
        PY_SEG["class Segment"]
        PY_SECT["class Section"]
        PY_SYM["class Symbol"]
        PY_RS_SHIM["mapfile_rs.py (Shim)"]
    end

    subgraph "Rust Core (mapfile_parser crate)"
        RS_MF["struct MapFile"]
        RS_SEG["struct Segment"]
        RS_SECT["struct Section"]
        RS_SYM["struct Symbol"]
        RS_BIND["pyo3 Bindings (lib.rs)"]
    end

    PY_MF --> PY_RS_SHIM
    PY_RS_SHIM --> RS_BIND
    RS_BIND --> RS_MF
    
    PY_SEG --> RS_SEG
    PY_SECT --> RS_SECT
    PY_SYM --> RS_SYM

    style RS_BIND stroke-dasharray: 5 5
```

**Sources:**
- [src/rs/lib.rs:41-57]()
- [src/mapfile_parser/mapfile.py:22-30]()

---

## Rust Crate Structure

The Rust core is organized into a modular crate where each major entity (MapFile, Segment, Section, Symbol) resides in its own module. The crate uses **feature flags** to manage dependencies and functionality:

*   `python_bindings`: Enables the `pyo3` integration and exports Rust structs to Python [Cargo.toml:35-40]().
*   `serde`: Enables serialization support for the data models [Cargo.toml:27-30]().
*   `objdiff_report`: Integrates with `objdiff-core` for generating decompilation progress reports [Cargo.toml:31-33]().

The `iterators` module provides specialized logic for searching and filtering symbols by VRAM, VROM, or name across the entire map hierarchy [src/rs/lib.rs:7-18]().

For a detailed breakdown of the Rust modules and feature flags, see **[Rust Crate Structure](#4.1)**.

**Sources:**
- [Cargo.toml:19-50]()
- [src/rs/lib.rs:6-33]()

---

## Python Layer and pyo3 Bindings

The Python integration is achieved through `pyo3` bindings defined in `src/rs/lib.rs`. These bindings expose the Rust structs as Python classes, allowing for seamless data transfer between the two languages.

### Data Flow: Rust to Python

When a map file is parsed in Rust, the resulting objects are projected into Python. The library uses a "shim" approach where the Python `MapFile` class manages an internal reference to the native Rust object.

```mermaid
sequenceDiagram
    participant User as Python Script
    participant PyMF as MapFile (Python)
    participant Native as MapFile (Rust Core)

    User->>PyMF: newFromMapFile(path)
    PyMF->>Native: parser::parse_file(path)
    Native-->>PyMF: return Native Object
    User->>PyMF: findSymbolByName("main")
    PyMF->>Native: iterators::find_symbol(name)
    Native-->>User: PyFoundSymbolInfo
```

Key components of this layer include:
*   **`mapfile_rs.py`**: The primary shim that bridges the Python `MapFile` class to the native Rust implementation.
*   **Monkey-patching**: The Python layer adds convenience methods (like `toJson` or `to_csv`) to the native Rust objects after they are instantiated.
*   **Type Stubs (`.pyi`)**: Provide static type checking for the native Rust components in Python IDEs.

For details on the bridge implementation and the transfer of contents, see **[Python Layer and pyo3 Bindings](#4.2)**.

**Sources:**
- [src/rs/lib.rs:44-57]()
- [src/mapfile_parser/frontends/objdiff_report.py:45-59]()
- [src/mapfile_parser/mapfile.py:22-40]()

---

## Sub-pages

| Page | Description |
| :--- | :--- |
| **[Rust Crate Structure](#4.1)** | Detailed view of the `src/rs` directory, iterator logic, and `objdiff` integration. |
| **[Python Layer and pyo3 Bindings](#4.2)** | Technical details on `pyo3` class exports, the `_transferContentsFromNativeMapFile` mechanism, and Python shims. |

---

# Page: Rust Crate Structure

# Rust Crate Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [src/rs/iterators/iter_mapfile_syms_by_name.rs](src/rs/iterators/iter_mapfile_syms_by_name.rs)
- [src/rs/iterators/iter_mapfile_syms_by_vram.rs](src/rs/iterators/iter_mapfile_syms_by_vram.rs)
- [src/rs/iterators/iter_mapfile_syms_by_vrom.rs](src/rs/iterators/iter_mapfile_syms_by_vrom.rs)
- [src/rs/iterators/iter_segment_syms_by_name.rs](src/rs/iterators/iter_segment_syms_by_name.rs)
- [src/rs/iterators/mod.rs](src/rs/iterators/mod.rs)
- [src/rs/lib.rs](src/rs/lib.rs)
- [src/rs/report.rs](src/rs/report.rs)
- [src/rs/utils.rs](src/rs/utils.rs)
- [tests/output/gnuld/misc/stcen.objdiff_report.json](tests/output/gnuld/misc/stcen.objdiff_report.json)
- [tests/output/gnuld/misc/vim.objdiff_report.json](tests/output/gnuld/misc/vim.objdiff_report.json)
- [tests/output/gnuld/misc/w0_000.objdiff_report.json](tests/output/gnuld/misc/w0_000.objdiff_report.json)
- [tests/output/gnuld/n64/animalforest.jp.objdiff_report.json](tests/output/gnuld/n64/animalforest.jp.objdiff_report.json)
- [tests/output/gnuld/n64/banjotooie_decompressed.objdiff_report.json](tests/output/gnuld/n64/banjotooie_decompressed.objdiff_report.json)
- [tests/output/gnuld/n64/drmario64.cn.objdiff_report.json](tests/output/gnuld/n64/drmario64.cn.objdiff_report.json)

</details>



The `mapfile_parser` Rust crate provides the high-performance core for parsing and analyzing linker map files. It is designed as a hybrid library that can be consumed as a standard Rust dependency (`rlib`), a static library (`staticlib`), or as a Python extension module via `pyo3` bindings [Cargo.toml:19-22]().

## Module Layout

The crate's internal structure is organized into functional modules, with `src/rs/lib.rs` acting as the central entry point and public API exporter.

### Module Hierarchy Diagram
"Crate Module Organization"
```mermaid
graph TD
    subgraph "Core API"
        LIB["src/rs/lib.rs"]
        MAP["mapfile.rs"]
        SEG["segment.rs"]
        SEC["section.rs"]
        SYM["symbol.rs"]
    end

    subgraph "Specialized Logic"
        PARSER["parser.rs"]
        ITER["iterators/"]
        UTIL["utils.rs"]
        STATS["progress_stats.rs"]
        COMP["comparison/ (various)"]
    end

    subgraph "Integration Features"
        REPORT["report.rs (objdiff_report)"]
        PY["pyo3 bindings (python_bindings)"]
    end

    LIB --> MAP
    LIB --> SEG
    LIB --> SEC
    LIB --> SYM
    LIB --> ITER
    LIB --> UTIL
    LIB --> STATS
    LIB --> PARSER
    LIB --> REPORT
    LIB --> PY
```
Sources: [src/rs/lib.rs:6-18](), [src/rs/lib.rs:20-21]()

## Feature Flags

The crate uses Cargo features to manage dependencies and optional functionality, keeping the core lightweight for users who do not require specific integrations.

| Feature Flag | Purpose | Dependencies |
| :--- | :--- | :--- |
| `serde` | Enables JSON/YAML serialization for core types. | `serde` [Cargo.toml:27-30]() |
| `objdiff_report` | Enables `report.rs` for generating `objdiff` compatible JSON reports. | `objdiff-core` [Cargo.toml:31-33]() |
| `python_bindings` | Compiles the `pyo3` module and enables `serde` and `objdiff_report`. | `pyo3`, `serde`, `serde_json`, `objdiff-core` [Cargo.toml:35-40]() |

## Iterators Module

The `iterators` module provides specialized, high-performance iteration over the `MapFile` hierarchy. These are used primarily for symbol lookups across segments and sections.

### Key Iterator Types
*   **`IterMapFileSymsByVram`**: Iterates through all segments to find symbols matching a specific VRAM address [src/rs/iterators/iter_mapfile_syms_by_vram.rs:9-13]().
*   **`IterMapFileSymsByVrom`**: Similar to VRAM, but searches based on VROM (ROM) addresses [src/rs/iterators/iter_mapfile_syms_by_vrom.rs:9-13]().
*   **`IterMapFileSymsByName`**: Searches the entire map file for symbols matching a specific string name [src/rs/iterators/iter_mapfile_syms_by_name.rs:10-15]().
*   **`IterSegmentSymsByName`**: Scoped iteration that searches for a symbol name within a specific `Segment` [src/rs/iterators/iter_segment_syms_by_name.rs:9-13]().

### Implementation Pattern
The iterators typically maintain an internal `index` and a reference to the parent structure. For example, `IterMapFileSymsByVram` loops through the `segments_list` and calls `find_possible_symbol_by_vram` on each segment until a match is found or the list is exhausted [src/rs/iterators/iter_mapfile_syms_by_vram.rs:24-35]().

Sources: [src/rs/iterators/mod.rs:4-12](), [src/rs/iterators/iter_mapfile_syms_by_vram.rs:24-35](), [src/rs/iterators/iter_mapfile_syms_by_name.rs:27-43]()

## Utility Helpers (`utils.rs`)

The `utils.rs` module contains shared logic used by the parsers and frontends.

*   **`parse_hex(src: &str) -> u64`**: Safely converts hex strings (with or without `0x` prefix) into integers [src/rs/utils.rs:10-12]().
*   **`read_file_contents(file_path: &Path) -> String`**: Standardized helper for reading map files from disk into memory [src/rs/utils.rs:14-22]().
*   **`is_noload_section(section_name: &str) -> bool`**: Identifies sections that do not occupy space in the final binary (e.g., `.bss`, `.sbss`, `COMMON`) [src/rs/utils.rs:24-39]().

Sources: [src/rs/utils.rs:1-39]()

## Objdiff Integration (`report.rs`)

When the `objdiff_report` feature is enabled, the crate provides integration with the `objdiff` tool via `report.rs`. This allows generating progress reports in a format compatible with the `objdiff` UI and `decomp.dev`.

### Data Flow: MapFile to Objdiff Report
"Objdiff Report Generation Flow"
```mermaid
graph LR
    MF["MapFile Struct"] -->|get_objdiff_report| DR["do_report()"]
    DR -->|process_units| UNITS["Vec&lt;ReportUnit&gt;"]
    DR -->|process_categories| CATS["Vec&lt;ReportCategory&gt;"]
    UNITS -->|calculate_progress| REP["report::Report (JSON)"]

    subgraph "Unit Processing"
        SEC["Section"] -->|report_from_section| RU["ReportUnit"]
        RU -->|merge_measures| UNITS
    end
```

### Key Functions
*   **`MapFile::get_objdiff_report`**: Public entry point that takes `ReportCategories` and `PathDecompSettings` to generate a full report [src/rs/report.rs:18-34]().
*   **`process_units`**: Iterates through all segments and sections, converting them into `ReportUnit` objects. It handles merging measures if multiple sections map to the same unit name [src/rs/report.rs:66-110]().
*   **`BANNED_SECTIONS`**: A `HashSet` of section names (like `.debug_info`, `.comment`, `.note`) that are excluded from the report to avoid cluttering progress stats [src/rs/report.rs:163-201]().

Sources: [src/rs/report.rs:16-34](), [src/rs/report.rs:66-140](), [src/rs/report.rs:163-202]()

---

# Page: Python Layer and pyo3 Bindings

# Python Layer and pyo3 Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/mapfile_parser/__init__.py](src/mapfile_parser/__init__.py)
- [src/mapfile_parser/mapfile.py](src/mapfile_parser/mapfile.py)
- [src/mapfile_parser/mapfile_parser.pyi](src/mapfile_parser/mapfile_parser.pyi)
- [src/mapfile_parser/mapfile_rs.py](src/mapfile_parser/mapfile_rs.py)
- [src/mapfile_parser/progress_stats.py](src/mapfile_parser/progress_stats.py)
- [src/mapfile_parser/progress_stats_rs.py](src/mapfile_parser/progress_stats_rs.py)
- [src/mapfile_parser/utils.py](src/mapfile_parser/utils.py)

</details>



This page details the architecture of the Python layer and its integration with the Rust core via `pyo3`. The library employs a hybrid approach where high-performance parsing and data structures are implemented in Rust, while the Python layer provides a user-friendly API, type stubs for IDE support, and monkey-patched serialization methods for convenience.

## Architecture Overview

The `mapfile_parser` library uses `maturin` to build a mixed Rust/Python package [pyproject.toml:24-35](). The Rust code is compiled into a native extension module named `mapfile_parser` (often referred to as the "native" or "RS" layer), which is then wrapped by Python shims to maintain backward compatibility and provide additional functionality.

### Hybrid Component Bridge

The following diagram illustrates the relationship between the pure Python code, the type stubs, and the Rust-backed extension module.

**Bridge between Python and Rust Entities**
```mermaid
graph TD
    subgraph "Python User Space"
        [MapFile_py]:::pyClass
        [Section_py]:::pyClass
        [Symbol_py]:::pyClass
    end

    subgraph "pyo3 Binding Layer (mapfile_rs.py)"
        [MapFile_rs]:::rsClass
        [Section_rs]:::rsClass
        [Symbol_rs]:::rsClass
        [MonkeyPatched_toJson]:::pyMethod
    end

    subgraph "Native Rust Core (mapfile_parser.so/pyd)"
        [Rust_MapFile]:::native
        [Rust_Section]:::native
        [Rust_Symbol]:::native
    end

    [MapFile_py] -- "Wraps" --> [MapFile_rs]
    [MapFile_rs] -- "pyo3 calls" --> [Rust_MapFile]
    [mapfile_parser.pyi] -- "Describes" --> [MapFile_rs]
    [MonkeyPatched_toJson] -- "Injected into" --> [Section_rs]

    classDef pyClass stroke-dasharray: 5 5
    classDef rsClass stroke-width: 2px
    classDef native stroke-width: 4px
    classDef pyMethod font-style: italic
```
**Sources:** [src/mapfile_parser/mapfile.py:17-21](), [src/mapfile_parser/mapfile_rs.py:11-18](), [pyproject.toml:32-35]()

---

## The Rust-Backed Shim (`mapfile_rs.py`)

The `mapfile_rs.py` module acts as the primary bridge between the native extension and the Python frontend. It imports the native classes and performs "monkey-patching" to add methods that are more easily implemented or maintained in Python, specifically serialization and printing logic.

### Monkey-Patched Methods
Because the native Rust objects (exposed via `pyo3`) are not easily extensible within Rust to support arbitrary Python dictionary structures, `mapfile_rs.py` injects several methods at runtime:

*   **Serialization**: `serializeVram`, `serializeSize`, and `serializeVrom` are added to `Section` (aliased as `File`) and `Segment` [src/mapfile_parser/mapfile_rs.py:24-41, 67-90]().
*   **JSON Conversion**: The `toJson` method is injected into `File`, `Segment`, and `MapFile` to recursively build Python dictionaries suitable for JSON export [src/mapfile_parser/mapfile_rs.py:44-58, 93-107, 128-134]().
*   **CSV Printing**: `printAsCsv` and `printSymbolsCsv` are attached to the `MapFile` class [src/mapfile_parser/mapfile_rs.py:116-126]().

### Progress Statistics Bridge
The `progress_stats_rs.py` file provides a functional interface for the Rust-backed `ProgressStats` class, specifically the `printStats` helper which iterates over a dictionary of stats and prints them in a formatted table [src/mapfile_parser/progress_stats_rs.py:11-17]().

**Sources:** [src/mapfile_parser/mapfile_rs.py:1-139](), [src/mapfile_parser/progress_stats_rs.py:1-17]()

---

## Type Stubs (`mapfile_parser.pyi`)

Since the core logic resides in a compiled binary, IDEs cannot inspect the source code to provide completions or type checking. The `mapfile_parser.pyi` file serves as the definitive type specification for the native layer.

| Class | Key Stubs | Description |
| :--- | :--- | :--- |
| `Symbol` | `serializeVram`, `toJson`, `__hash__` | Represents a single linker symbol [src/mapfile_parser/mapfile_parser.pyi:67-105](). |
| `Section` | `containsVram`, `findSymbolByVram`, `copySymbolList` | Represents a file/section containing symbols [src/mapfile_parser/mapfile_parser.pyi:107-162](). |
| `Segment` | `filterBySectionType`, `mixFolders` | Represents a top-level linker segment [src/mapfile_parser/mapfile_parser.pyi:164-203](). |
| `MapFile` | `findSymbolByName`, `toCsv` | The root object containing segments [src/mapfile_parser/mapfile_parser.pyi:205-242](). |

**Sources:** [src/mapfile_parser/mapfile_parser.pyi:1-242]()

---

## Pure-Python Fallback and Bridge (`mapfile.py`)

The `mapfile.py` module contains two distinct parts: the pure-Python implementation of the data model (used if the Rust extension is unavailable or for specific legacy logic) and the bridge logic that initializes the native components.

### Data Flow and Initialization
When a user imports `MapFile` from `mapfile_parser`, they are typically interacting with the classes defined in `mapfile.py` which import the `_rs` variants.

**MapFile Construction Flow**
```mermaid
sequenceDiagram
    participant U as User Code
    participant M as mapfile.py
    participant R as mapfile_rs.py
    participant N as Native (Rust)

    U->>M: MapFile.newFromMapFile(path)
    M->>N: call native new_from_map_file
    N-->>M: return native MapFile object
    M->>R: apply monkey-patches (toJson, etc.)
    M-->>U: return initialized MapFile
```

### The `_transferContentsFromNativeMapFile` Bridge
For certain operations where a pure-Python object is required from a native one, the library previously utilized internal transfer logic. However, in the current architecture, the `mapfile.py` module primarily acts as a facade, importing `MapFileRs`, `SegmentRs`, etc., and re-exporting them [src/mapfile_parser/mapfile.py:17-21]().

**Sources:** [src/mapfile_parser/mapfile.py:1-35](), [src/mapfile_parser/__init__.py:14-23]()

---

## Implementation Details

### Renamed Types and Compatibility
To maintain backward compatibility during the transition from v2.x to v3.0, the library provides aliases. The most significant is `File`, which is now an alias for `Section` [src/mapfile_parser/__init__.py:29](), [src/mapfile_parser/mapfile_rs.py:21]().

### Utility Integration
The Python layer integrates with `utils.py` for system-level operations such as:
*   **Git Integration**: `getGitCommitHash` and `getGitCommitTimestamp` are used for progress reporting [src/mapfile_parser/utils.py:39-49]().
*   **Frogress**: Helpers like `getFrogressCategoriesDict` prepare data for the `upload_frogress` frontend [src/mapfile_parser/utils.py:55-67]().

**Sources:** [src/mapfile_parser/utils.py:1-67](), [src/mapfile_parser/__init__.py:1-29]()

---

# Page: CLI Frontends

# CLI Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mapfile_parser/__main__.py](src/mapfile_parser/__main__.py)
- [src/mapfile_parser/frontends/__init__.py](src/mapfile_parser/frontends/__init__.py)

</details>



The `mapfile_parser` library includes a suite of command-line utilities designed to facilitate decompilation workflows. These frontends provide high-level functionality such as progress tracking, symbol lookup, and binary comparison by leveraging the underlying parsing engine.

### Dispatch Mechanism

The CLI is unified under a single entry point: `mapfile_parser.__main__.py`. This script uses `argparse` to dispatch commands to specific frontend modules.

*   **Subparser Pattern**: Each frontend module must implement an `addSubparser` function. This function registers the frontend's specific arguments and flags to the main parser [src/mapfile_parser/__main__.py:51-59]().
*   **Execution Flow**: When a command is invoked, the `mapfileParserMain` function parses the arguments and executes the callback associated with the selected subparser (stored in `args.func`) [src/mapfile_parser/__main__.py:61-62]().

### Auto-Configuration with decomp.yaml

A key feature of the CLI is its integration with the `decomp_settings` project. The dispatcher automatically attempts to locate a `decomp.yaml` file in the working directory [src/mapfile_parser/__main__.py:16-19]().

If a configuration is found:
1.  **Argument Inference**: Parameters like map file paths, expected ROM paths, and base directory structures are automatically filled [src/mapfile_parser/__main__.py:27-29]().
2.  **Version Selection**: For projects targeting multiple versions of a binary, a `--version` argument is added to allow switching between configurations defined in the YAML [src/mapfile_parser/__main__.py:30-32]().

#### CLI Dispatch Architecture

The following diagram illustrates how the `__main__` entry point delegates tasks to specialized frontends.

**CLI Command Routing**
```mermaid
graph TD
    subgraph "Entry Point Space"
        MAIN["__main__.py"]
        CONFIG["decomp_settings.scan_for_config()"]
    end

    subgraph "Frontend Space"
        subgraph "Analysis & Diffing"
            SYM["sym_info"]
            DIFF["first_diff"]
        end
        
        subgraph "Progress & Reporting"
            PROG["progress"]
            FROG["upload_frogress"]
            OBJ["objdiff_report"]
        end
        
        subgraph "Export & Validation"
            JSON["jsonify"]
            CSV["symbol_sizes_csv"]
            BSS["bss_check"]
            PJ64["pj64_syms"]
        end
    end

    MAIN --> CONFIG
    MAIN -- "args.func(args, decompConfig)" --> SYM
    MAIN -- "args.func(args, decompConfig)" --> DIFF
    MAIN -- "args.func(args, decompConfig)" --> PROG
    MAIN -- "args.func(args, decompConfig)" --> FROG
    MAIN -- "args.func(args, decompConfig)" --> OBJ
    MAIN -- "args.func(args, decompConfig)" --> JSON
    MAIN -- "args.func(args, decompConfig)" --> CSV
    MAIN -- "args.func(args, decompConfig)" --> BSS
    MAIN -- "args.func(args, decompConfig)" --> PJ64
```
Sources: [src/mapfile_parser/__main__.py:14-63](), [src/mapfile_parser/frontends/__init__.py:9-17]()

---

### Frontend Groups

The frontends are categorized based on their primary role in a decompilation project.

#### [Symbol Lookup and Binary Diffing (sym_info, first_diff)](#5.1)
These tools focus on inspecting the map file and comparing the resulting binary against a target. `sym_info` allows for rapid querying of VRAM/VROM addresses, while `first_diff` identifies the exact point where a built ROM diverges from the base ROM.

#### [Progress Tracking and Symbol Export (progress, pj64_syms)](#5.2)
Tools for measuring project completion. `progress` calculates statistics by checking for the existence of assembly files vs. compiled C files. `pj64_syms` exports the map data into a format compatible with the Project64 emulator debugger.

#### [Data Export (jsonify, symbol_sizes_csv)](#5.3)
Utility scripts for converting complex map file structures into standard data formats. `jsonify` provides a full JSON representation of the `MapFile` object, and `symbol_sizes_csv` generates summaries of file and symbol sizes for spreadsheet analysis.

#### [BSS Validation and Objdiff Reporting (bss_check, objdiff_report)](#5.4)
Validation tools for ensuring binary consistency. `bss_check` ensures that the BSS section (uninitialized data) has not been reordered, which is critical for matching. `objdiff_report` generates reports compatible with `objdiff` and GitHub Actions to track function-level matching status.

#### [Frogress Integration (upload_frogress)](#5.5)
A specialized wrapper for the `progress` tool that formats the resulting statistics and uploads them to a `frogress` server instance for public progress tracking.

---

### Implementation Pattern

Every frontend follows a consistent internal structure to remain compatible with the main dispatcher:

| Component | Role |
| :--- | :--- |
| `addSubparser(subparsers, decompConfig)` | Defines the CLI flags. Uses `decompConfig` to set default values. |
| `processArguments(args)` | Extracts and validates the arguments from the `argparse.Namespace`. |
| `do[FrontendName](...)` | The core logic function that performs the work (e.g., `doJsonify`). |

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Layer"
        CLI_ARGS["argparse.Namespace"]
    end

    subgraph "Frontend Implementation"
        SUB["addSubparser()"]
        PROC["processArguments()"]
        LOGIC["doAction()"]
    end

    subgraph "Core Library"
        MAP["MapFile"]
    end

    CLI_ARGS --> PROC
    PROC --> LOGIC
    LOGIC --> MAP
```
Sources: [src/mapfile_parser/__main__.py:51-62](), [README.md:92-127]()

---

# Page: Symbol Lookup and Binary Diffing (sym_info, first_diff)

# Symbol Lookup and Binary Diffing (sym_info, first_diff)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mapfile_parser/frontends/first_diff.py](src/mapfile_parser/frontends/first_diff.py)
- [src/mapfile_parser/frontends/sym_info.py](src/mapfile_parser/frontends/sym_info.py)

</details>



This page documents the frontends responsible for querying symbol information and performing binary comparisons between built and expected ROMs. These tools leverage the `MapFile` object model to provide context-aware feedback during the reverse engineering process.

## Symbol Lookup (`sym_info`)

The `sym_info` frontend provides a mechanism to look up information about a symbol by its name, VRAM address, or VROM address. It is designed to be flexible, attempting to guess the input type if not explicitly specified.

### Core Logic and Implementation
The primary entry point is `doSymInfo` [[src/mapfile_parser/frontends/sym_info.py:18-26]](), which initializes a `MapFile` and delegates the search to the `iterateSymbols` generator.

*   **`iterateSymbols`**: A generator that yields `MaybeFoundSymbolInfo` objects based on the provided criteria [[src/mapfile_parser/frontends/sym_info.py:52-81]]().
*   **Guessing Mechanism**: If no specific flag (`--vram`, `--vrom`, `--name`) is provided, the tool checks if the input is convertible to an integer. If so, it searches by VRAM and VROM; otherwise, it searches by name [[src/mapfile_parser/frontends/sym_info.py:72-80]]().
*   **Output**: Results are printed using `info.getAsStrPlusOffset(symName)`, which provides the symbol name, containing file, and the offset from the start of the symbol if an address was used for lookup [[src/mapfile_parser/frontends/sym_info.py:43]]().

### Symbol Search Data Flow
The following diagram illustrates how `sym_info` routes user input through the `MapFile` API.

**Figure 1: sym_info Input Routing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Input (symName)"]
        Type["Lookup Type (VRAM/VROM/Name)"]
    end

    subgraph "Code Entity Space"
        sym_info["frontends/sym_info.py"]
        MapFile["mapfile.MapFile"]
        Found["MaybeFoundSymbolInfo"]

        Input --> sym_info
        Type --> sym_info
        
        sym_info -- "iterateSymbols()" --> MapFile
        MapFile -- "findPossibleSymbolsByVram()" --> Found
        MapFile -- "findPossibleSymbolsByVrom()" --> Found
        MapFile -- "findPossibleSymbolsByName()" --> Found
    end
```
Sources: [[src/mapfile_parser/frontends/sym_info.py:36-81]]()

---

## Binary Diffing (`first_diff`)

The `first_diff` frontend performs a byte-by-byte comparison between two ROM files (typically a "built" ROM and an "expected" base ROM). It uses map files to identify which symbols are affected by differences or shifts.

### Byte-by-Byte Comparison
The comparison starts at offset `0x18` (skipping the header) and iterates in 4-byte steps [[src/mapfile_parser/frontends/first_diff.py:75]](). It identifies two types of differences:
1.  **General Mismatch**: Any byte difference between the two ROMs [[src/mapfile_parser/frontends/first_diff.py:77-82]]().
2.  **Instruction Mismatch**: Specifically looks for differences in the high bits of a word (often indicating a branch target or immediate value change), adjusted for endianness [[src/mapfile_parser/frontends/first_diff.py:105-108]]().

### Shift Detection
`first_diff` distinguishes between local instruction changes and global ROM shifts.
*   **`shift_cap`**: A threshold (default: 1000) of differing words. If exceeded, the tool concludes the ROM has shifted [[src/mapfile_parser/frontends/first_diff.py:74]](), [[src/mapfile_parser/frontends/first_diff.py:155-157]]().
*   **`findLowestDifferingSymbol`**: If a shift is detected, this `MapFile` method is called to compare the two map files and locate the exact symbol where the addresses first diverge [[src/mapfile_parser/frontends/first_diff.py:162-173]]().

### Custom Conversion Interface
The `doFirstDiff` function accepts a `bytesConverterCallback` [[src/mapfile_parser/frontends/first_diff.py:26-27]](). This allows frontends to provide custom disassembly or data formatting for the differing bytes, which is then printed alongside the raw hex values [[src/mapfile_parser/frontends/first_diff.py:96-102]]().

### Diffing Logic Flow
The following diagram shows the relationship between ROM data and the `MapFile` metadata during a diff operation.

**Figure 2: first_diff Comparison Logic**
```mermaid
graph TD
    subgraph "Binary Space"
        ROM_A["Built ROM"]
        ROM_B["Expected ROM"]
    end

    subgraph "Logic Entity Space"
        doFirstDiff["doFirstDiff()"]
        MapFile["MapFile Object"]
        DiffSym["findLowestDifferingSymbol()"]
    end

    ROM_A -- "Byte Comparison" --> doFirstDiff
    ROM_B -- "Byte Comparison" --> doFirstDiff
    
    doFirstDiff -- "If diffs > shift_cap" --> DiffSym
    DiffSym -- "Compare Symbols" --> MapFile
    MapFile -- "findSymbolByVrom()" --> Context["Symbol Context Output"]
```
Sources: [[src/mapfile_parser/frontends/first_diff.py:45-175]]()

### Summary of Key Parameters
| Parameter | Role |
| :--- | :--- |
| `diffCount` | Maximum number of instruction differences to report [[src/mapfile_parser/frontends/first_diff.py:23]](). |
| `shift_cap` | Threshold (1000 words) to trigger shift detection [[src/mapfile_parser/frontends/first_diff.py:74]](). |
| `plfResolver` | Optional callback to resolve partially linked files into map files [[src/mapfile_parser/frontends/first_diff.py:29]](). |
| `endian` | Determines byte offset for instruction difference checks [[src/mapfile_parser/frontends/first_diff.py:28]](). |

Sources: [[src/mapfile_parser/frontends/first_diff.py:18-31]]()

---

# Page: Progress Tracking and Symbol Export (progress, pj64_syms)

# Progress Tracking and Symbol Export (progress, pj64_syms)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mapfile_parser/frontends/pj64_syms.py](src/mapfile_parser/frontends/pj64_syms.py)
- [src/mapfile_parser/frontends/progress.py](src/mapfile_parser/frontends/progress.py)
- [src/mapfile_parser/mapfile_parser.pyi](src/mapfile_parser/mapfile_parser.pyi)
- [src/mapfile_parser/progress_stats.py](src/mapfile_parser/progress_stats.py)
- [src/mapfile_parser/utils.py](src/mapfile_parser/utils.py)

</details>



This section documents the CLI frontends and underlying logic used to track decompression progress and export symbol maps for use in emulators. The progress tracking system calculates completion percentages by analyzing the presence of assembly files versus compiled symbols, while the symbol export utility generates Project64-compatible CSV files.

## Progress Tracking (progress)

The `progress` frontend computes the current completion state of a project. It primarily operates on the `.text` section of the map file to determine how many bytes of code have been matched (decompiled) versus how many remain as raw assembly.

### Logic Flow and Implementation

The progress calculation relies on a specific folder structure, typically used by tools like `splat`. It assumes that matched functions no longer have a corresponding assembly file in the `nonmatchings` directory.

1.  **Map Loading**: The frontend calls `getProgress` in [src/mapfile_parser/frontends/progress.py:18-26](), which initializes a `MapFile` object.
2.  **Filtering**: It immediately calls `filterBySectionType(".text")` [src/mapfile_parser/frontends/progress.py:28]() to focus exclusively on executable code.
3.  **Partially Linked File Resolution**: If a `plfResolver` is provided, it resolves symbols across partially linked objects [src/mapfile_parser/frontends/progress.py:29-30]().
4.  **Stats Computation**: The core logic is delegated to the `MapFile.getProgress` method [src/mapfile_parser/frontends/progress.py:32-37](), which iterates through symbols and checks for the existence of assembly files.

### Progress Data Flow

The following diagram illustrates how the `doProgress` function orchestrates the data retrieval and output:

**Diagram: Progress Tracking Data Flow**
```mermaid
graph TD
    subgraph "Frontend Logic"
        A["doProgress()"] --> B["getProgress()"]
        B --> C["MapFile.newFromMapFile()"]
        C --> D["MapFile.filterBySectionType('.text')"]
        D --> E["MapFile.getProgress()"]
    end

    subgraph "Filesystem Checks"
        E --> F["checkFunctionFiles"]
        F -- "If True" --> G["Path(nonmatchingsPath).exists()"]
    end

    subgraph "Output Formatting"
        E --> H["ProgressStats"]
        H --> I["print_json == True"]
        I -- "Yes" --> J["json.dumps(ProgressStats.asJsonEntry)"]
        I -- "No" --> K["progress_stats.printStats()"]
    end
```
**Sources:** [src/mapfile_parser/frontends/progress.py:40-71](), [src/mapfile_parser/mapfile_parser.pyi:44-65]()

### Key Parameters

*   **pathIndex**: Specifies the index in the file path to start categorizing folders (defaults to 2). This allows grouping progress by directory (e.g., `src/code`, `src/libultra`) [src/mapfile_parser/frontends/progress.py:95]().
*   **checkFunctionFiles**: If enabled, the system determines if a function is matched by checking if its corresponding `.s` file exists in the `nonmatchings` directory [src/mapfile_parser/frontends/progress.py:96]().
*   **JSON Output**: When the `--json` flag is used, the output is formatted as a dictionary containing `decomped`, `total`, and `percentage` for every folder and the project total [src/mapfile_parser/frontends/progress.py:64-68]().

### ProgressStats Class

The `ProgressStats` class stores the raw byte counts and provides methods for percentage calculation and reporting.

| Method | Description |
| :--- | :--- |
| `total` | Property returning `undecompedSize + decompedSize` [src/mapfile_parser/progress_stats.py:17-18](). |
| `decompedPercentage()` | Returns `(decompedSize / total) * 100` [src/mapfile_parser/progress_stats.py:23-24](). |
| `getAsFrogressEntry(name)` | Formats stats for the Frogress API (e.g., `{"name": size, "name/total": total}`) [src/mapfile_parser/progress_stats.py:32-36](). |
| `asJsonEntry()` | Returns a dict with keys `decomped`, `total`, and `percentage` [src/mapfile_parser/progress_stats.py:62-67](). |

**Sources:** [src/mapfile_parser/progress_stats.py:12-68]()

---

## Project64 Symbol Export (pj64_syms)

The `pj64_syms` frontend generates a CSV-formatted symbol map compatible with the Project64 emulator's debugger.

### Format Specification
The output follows a strict `VRAM,Type,Name` format:
*   **VRAM**: 8-digit uppercase hexadecimal address.
*   **Type**: Either `code` (if the symbol is in a `.text` section) or `data` (otherwise).
*   **Name**: The symbol name as it appears in the map file.

### Implementation: writePj64SymsToFile

The export logic iterates through the `MapFile` hierarchy:
1.  Iterates through every `Segment` in the `MapFile` [src/mapfile_parser/frontends/pj64_syms.py:19]().
2.  Iterates through every `Section` (file) in the `Segment` [src/mapfile_parser/frontends/pj64_syms.py:20]().
3.  Iterates through every `Symbol` in the `Section` [src/mapfile_parser/frontends/pj64_syms.py:21]().
4.  Determines `symType` based on `file.sectionType == ".text"` [src/mapfile_parser/frontends/pj64_syms.py:22]().
5.  Writes the formatted string to the output stream [src/mapfile_parser/frontends/pj64_syms.py:23]().

**Diagram: Symbol Export Logic**
```mermaid
graph LR
    subgraph "Input"
        MF["MapFile"]
    end

    subgraph "Extraction Loop"
        MF --> Seg["Segment"]
        Seg --> Sec["Section"]
        Sec --> Sym["Symbol"]
    end

    subgraph "Type Classification"
        Sym --> Type{".text?"}
        Type -- "Yes" --> C["'code'"]
        Type -- "No" --> D["'data'"]
    end

    subgraph "Output Format"
        C --> Out["VRAM,Type,Name"]
        D --> Out
    end
```
**Sources:** [src/mapfile_parser/frontends/pj64_syms.py:18-23]()

### Usage via CLI
The `doPj64Syms` function handles the file I/O. If no output path is provided, it defaults to `sys.stdout` [src/mapfile_parser/frontends/pj64_syms.py:39-43](). It also supports `plfResolver` to handle projects using partially linked objects [src/mapfile_parser/frontends/pj64_syms.py:36-37]().

**Sources:** [src/mapfile_parser/frontends/pj64_syms.py:26-45]()

---

# Page: Data Export (jsonify, symbol_sizes_csv)

# Data Export (jsonify, symbol_sizes_csv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mapfile_parser/frontends/bss_check.py](src/mapfile_parser/frontends/bss_check.py)
- [src/mapfile_parser/frontends/jsonify.py](src/mapfile_parser/frontends/jsonify.py)
- [src/mapfile_parser/frontends/symbol_sizes_csv.py](src/mapfile_parser/frontends/symbol_sizes_csv.py)

</details>



The `mapfile_parser` provides two primary frontends for exporting parsed map data into structured formats: `jsonify` and `symbol_sizes_csv`. These tools allow users to transform raw linker map data into JSON for machine consumption or CSV for spreadsheet-based size analysis.

## JSON Export (jsonify)

The `jsonify` frontend converts a `MapFile` object into a structured JSON format. It supports both a "human-readable" mode (with hexadecimal strings for addresses) and a "machine" mode (with raw integer values).

### Implementation and Data Flow
The core logic resides in `doJsonify`, which orchestrates the loading of the map, optional resolution of Partially Linked Files (PLF), and serialization [src/mapfile_parser/frontends/jsonify.py:17-40]().

The serialization itself is handled by the `toJson` method of the `MapFile` class (and its constituent `Segment`, `Section`, and `Symbol` objects) [src/mapfile_parser/frontends/jsonify.py:32-32]().

### JSON Export Pipeline
The following diagram illustrates the transformation from a raw map file to the final JSON output.

**Diagram: Jsonify Data Transformation**
```mermaid
graph TD
    subgraph "Input Space"
        A["Map File Path"] --> B["mapfile.MapFile.newFromMapFile"]
    end

    subgraph "Processing Space"
        B --> C["resolvePartiallyLinkedFiles (Optional)"]
        C --> D["MapFile.toJson(humanReadable)"]
    end

    subgraph "Output Space"
        D --> E["json.dumps (indent=4)"]
        E --> F["Stdout or File"]
    end

    style B stroke-width:2px
    style D stroke-width:2px
```
**Sources:** [src/mapfile_parser/frontends/jsonify.py:28-38]()

### Key Features
*   **Human Readable vs Machine Mode**: Controlled by the `humanReadable` flag. When `True` (default), addresses and sizes are formatted as hex strings (e.g., `0x80001000`). When `False`, they are emitted as standard JSON numbers [src/mapfile_parser/frontends/jsonify.py:20-20](), [src/mapfile_parser/frontends/jsonify.py:75-75]().
*   **PLF Resolution**: If `--plf-ext` is provided, the frontend uses a resolver to locate map files for partially linked objects, ensuring accurate symbol information for complex build systems [src/mapfile_parser/frontends/jsonify.py:59-69]().

**Sources:** [src/mapfile_parser/frontends/jsonify.py:17-40](), [src/mapfile_parser/frontends/jsonify.py:117-120]()

---

## CSV Export (symbol_sizes_csv)

The `symbol_sizes_csv` frontend generates comma-separated summaries of the map file, focusing on the size distribution of files and symbols. It is particularly useful for identifying "bloat" in specific sections like `.text` or `.data`.

### Modes of Operation
This frontend supports two distinct output formats:
1.  **File Summary (Default)**: Summarizes the total size of each file within the map.
2.  **Symbol Summary**: Enabled via `--symbols`, this prints the size and address of every individual symbol [src/mapfile_parser/frontends/symbol_sizes_csv.py:39-44]().

### CSV Implementation Logic
The function `doSymbolSizesCsv` handles the filtering and transformation logic [src/mapfile_parser/frontends/symbol_sizes_csv.py:16-24]().

| Argument | Code Entity | Effect |
| :--- | :--- | :--- |
| `--filter-section` | `filterBySectionType` | Restricts output to a specific section (e.g., `.text`) [src/mapfile_parser/frontends/symbol_sizes_csv.py:33-34](). |
| `--same-folder` | `mixFolders` | Aggregates files located in the same directory [src/mapfile_parser/frontends/symbol_sizes_csv.py:36-37](). |
| `--symbols` | `toCsvSymbols` | Switches output from file-level to symbol-level granularity [src/mapfile_parser/frontends/symbol_sizes_csv.py:39-40](). |
| `--all` | `skipWithoutSymbols` | Includes files in the CSV even if they contain no symbols [src/mapfile_parser/frontends/symbol_sizes_csv.py:42-44](). |

### Code Entity Association
This diagram bridges the CLI arguments to the internal `MapFile` methods that perform the data manipulation.

**Diagram: CSV Frontend to MapFile Methods**
```mermaid
graph LR
    subgraph "CLI Arguments (argparse.Namespace)"
        ARGS["args"]
        ARGS --> F_SEC["filter_section"]
        ARGS --> S_FOLD["same_folder"]
        ARGS --> SYM_SUM["symbols"]
    end

    subgraph "Frontend Logic (doSymbolSizesCsv)"
        F_SEC --> M_FILT["MapFile.filterBySectionType()"]
        S_FOLD --> M_MIX["MapFile.mixFolders()"]
        SYM_SUM -- "True" --> M_CSVS["MapFile.toCsvSymbols()"]
        SYM_SUM -- "False" --> M_CSV["MapFile.toCsv()"]
    end

    M_FILT --> M_MIX
    M_MIX --> M_CSVS
    M_MIX --> M_CSV
```
**Sources:** [src/mapfile_parser/frontends/symbol_sizes_csv.py:33-44](), [src/mapfile_parser/frontends/symbol_sizes_csv.py:67-70]()

### PLF Resolver Implementation
Both `jsonify` and `symbol_sizes_csv` implement a local `resolver` function if the `--plf-ext` argument is passed. This function maps a partially linked file path (e.g., `file.o`) to a corresponding map file (e.g., `file.map`) to allow the parser to extract deeper symbol information [src/mapfile_parser/frontends/jsonify.py:62-69](), [src/mapfile_parser/frontends/symbol_sizes_csv.py:76-83]().

**Sources:** [src/mapfile_parser/frontends/jsonify.py:59-69](), [src/mapfile_parser/frontends/symbol_sizes_csv.py:73-83]()

---

# Page: BSS Validation and Objdiff Reporting (bss_check, objdiff_report)

# BSS Validation and Objdiff Reporting (bss_check, objdiff_report)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [src/mapfile_parser/frontends/bss_check.py](src/mapfile_parser/frontends/bss_check.py)
- [src/mapfile_parser/frontends/jsonify.py](src/mapfile_parser/frontends/jsonify.py)
- [src/mapfile_parser/frontends/objdiff_report.py](src/mapfile_parser/frontends/objdiff_report.py)
- [src/mapfile_parser/internals/objdiff_report.py](src/mapfile_parser/internals/objdiff_report.py)
- [src/rs/report.rs](src/rs/report.rs)
- [tests/output/gnuld/misc/stcen.objdiff_report.json](tests/output/gnuld/misc/stcen.objdiff_report.json)
- [tests/output/gnuld/misc/vim.objdiff_report.json](tests/output/gnuld/misc/vim.objdiff_report.json)
- [tests/output/gnuld/misc/w0_000.objdiff_report.json](tests/output/gnuld/misc/w0_000.objdiff_report.json)
- [tests/output/gnuld/n64/animalforest.jp.objdiff_report.json](tests/output/gnuld/n64/animalforest.jp.objdiff_report.json)
- [tests/output/gnuld/n64/banjotooie_decompressed.objdiff_report.json](tests/output/gnuld/n64/banjotooie_decompressed.objdiff_report.json)
- [tests/output/gnuld/n64/drmario64.cn.objdiff_report.json](tests/output/gnuld/n64/drmario64.cn.objdiff_report.json)

</details>



This page documents the specialized validation and reporting frontends of `mapfile_parser`. These tools are designed for decompilation projects to verify symbol ordering in NOLOAD sections (specifically `.bss`) and to generate comprehensive progress reports compatible with the `objdiff` ecosystem.

## BSS Validation (`bss_check`)

The `bss_check` frontend is used to compare the `.bss` section of a current build against an "expected" map file (typically from a retail binary or a known-good build). It detects symbol reordering, shifts, and missing symbols within uninitialized data sections.

### Implementation and Data Flow

The core logic resides in `doBssCheck`, which utilizes the `MapFile` comparison engine to identify discrepancies.

1.  **Filtering**: Both the build and expected map files are filtered using `filterBySectionType('.bss')` to isolate NOLOAD symbols `[src/mapfile_parser/frontends/bss_check.py:26-31]()`.
2.  **Comparison**: The `compareFilesAndSymbols` method is called to generate a `MapsComparisonInfo` object `[src/mapfile_parser/frontends/bss_check.py:35-35]()`.
3.  **State Categorization**: Symbols are assigned states based on their address and file location:
    *   **GOOD**: Address matches exactly `[src/mapfile_parser/frontends/bss_check.py:64-64]()`.
    *   **BAD**: Address differs from the expected map `[src/mapfile_parser/frontends/bss_check.py:62-62]()`.
    *   **MISSING**: Symbol exists in one map but not the other `[src/mapfile_parser/frontends/bss_check.py:59-59]()`.
    *   **MOVED**: Symbol address is correct, but it has migrated to a different object file `[src/mapfile_parser/frontends/bss_check.py:80-80]()`.

### Key Functions

| Function | Description |
| :--- | :--- |
| `doBssCheck` | Entry point for the frontend; handles file existence checks and orchestrates comparison `[src/mapfile_parser/frontends/bss_check.py:184-210]()`. |
| `getComparison` | Loads map files, applies `.bss` filters, and performs the cross-check `[src/mapfile_parser/frontends/bss_check.py:17-35]()`. |
| `printSymbolComparison` | Dispatches results to either `printSymbolComparisonAsCsv` or `printSymbolComparisonAsListing` `[src/mapfile_parser/frontends/bss_check.py:148-160]()`. |

### BSS Validation Logic
Title: BSS Comparison Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Target .bss section"
        "Reference .bss section"
        "Discrepancy Report"
    end

    subgraph "Code Entity Space"
        B["doBssCheck()"]
        M1["MapFile (Build)"]
        M2["MapFile (Expected)"]
        F1["filterBySectionType('.bss')"]
        C["compareFilesAndSymbols()"]
        R["MapsComparisonInfo"]
    end

    "Target .bss section" --> M1
    "Reference .bss section" --> M2
    M1 --> F1
    M2 --> F1
    F1 --> C
    C --> R
    R --> B
    B --> "Discrepancy Report"
```
Sources: `[src/mapfile_parser/frontends/bss_check.py:17-42]()`, `[src/mapfile_parser/frontends/bss_check.py:184-210]()`

---

## Objdiff Reporting (`objdiff_report`)

The `objdiff_report` frontend generates JSON reports compatible with [objdiff](https://github.com/encounter/objdiff). These reports provide granular decompilation progress metrics, including code/data match percentages and function-level metadata.

### Data Flow and Processing

1.  **Report Generation**: The Rust core generates a `report::Report` struct by iterating over segments and sections `[src/rs/report.rs:37-64]()`.
2.  **Unit Mapping**: Sections are mapped to "units" (usually object files). If multiple sections belong to the same unit name, their measures are merged via `merge_measures` `[src/rs/report.rs:90-93]()`.
3.  **Path Reduction**: The `reduceCategorySegmentPaths` function optimizes the category list by finding the shortest unique parent directory for groups of files, preventing redundant path nesting in the report `[src/mapfile_parser/frontends/objdiff_report.py:138-170]()`.
4.  **GitHub Integration**: If running in a GitHub Actions environment, the tool automatically appends a formatted summary table to `$GITHUB_STEP_SUMMARY` `[src/mapfile_parser/frontends/objdiff_report.py:74-79]()`.

### Key Components

*   **`ReportMeasures`**: A dataclass containing metrics like `matched_code_percent`, `total_functions`, and `fuzzy_match_percent` `[src/mapfile_parser/internals/objdiff_report.py:161-172]()`.
*   **`doObjdiffReport`**: High-level wrapper that handles PLF resolution, report writing, and optional console summary printing `[src/mapfile_parser/frontends/objdiff_report.py:27-60]()`.
*   **`printDefaultCategories`**: Analyzes the map file to suggest a category structure based on the project's directory layout `[src/mapfile_parser/frontends/objdiff_report.py:84-113]()`.

### Objdiff Report Architecture
Title: Objdiff Report Generation Pipeline
```mermaid
graph LR
    subgraph "Input"
        MAP["MapFile"]
        CFG["ReportCategories"]
    end

    subgraph "Rust Core (src/rs/report.rs)"
        DU["process_units()"]
        RM["process_root_measures()"]
        PC["process_categories()"]
    end

    subgraph "Output"
        JSON["objdiff_report.json"]
        GHA["GitHub Step Summary"]
    end

    MAP --> DU
    CFG --> DU
    DU --> RM
    DU --> PC
    RM --> JSON
    PC --> JSON
    JSON --> GHA
```
Sources: `[src/rs/report.rs:37-64]()`, `[src/mapfile_parser/frontends/objdiff_report.py:52-80]()`

### Decomp.dev Integration
The generated report includes `fuzzy_match_percent` and `matched_code_percent` which are used by decompilation tracking sites. In the root measures, `fuzzy_match_percent` is explicitly set to match `matched_code_percent` to align with expected industry standards for code-only progress `[src/rs/report.rs:142-149]()`.

Sources:
- `src/mapfile_parser/frontends/bss_check.py`
- `src/mapfile_parser/frontends/objdiff_report.py`
- `src/mapfile_parser/internals/objdiff_report.py`
- `src/rs/report.rs`

---

# Page: Frogress Integration (upload_frogress)

# Frogress Integration (upload_frogress)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mapfile_parser/frontends/upload_frogress.py](src/mapfile_parser/frontends/upload_frogress.py)
- [src/mapfile_parser/mapfile_parser.pyi](src/mapfile_parser/mapfile_parser.pyi)
- [src/mapfile_parser/progress_stats.py](src/mapfile_parser/progress_stats.py)
- [src/mapfile_parser/utils.py](src/mapfile_parser/utils.py)

</details>



The `upload_frogress` frontend provides a bridge between the map file analysis engine and the [frogress](https://github.com/decompals/frogress) HTTP API. It automates the process of calculating project completion percentages and uploading them to a progress tracking server, typically used in reverse engineering projects to visualize decompilation milestones.

## Implementation Overview

The integration follows a linear data flow: it calculates progress using the standard `progress` frontend logic, transforms the resulting `ProgressStats` objects into a format compatible with the frogress API schema, attaches Git metadata (hash and timestamp), and performs an authenticated HTTP POST request.

### Data Flow Diagram

The following diagram illustrates the transition from raw map file data to the final API payload.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Map File & ASM Folders"] --> B["Progress Calculation"]
        B --> C["Data Formatting"]
        C --> D["Metadata Injection"]
        D --> E["API Transmission"]
    end

    subgraph "Code Entity Space"
        [mapPath] --> [getProgress]
        [getProgress] --> [ProgressStats]
        [ProgressStats] --> [getAsFrogressEntry]
        [getAsFrogressEntry] --> [getFrogressCategoriesDict]
        [getGitCommitHash] --> [getFrogressCategoriesDict]
        [getFrogressCategoriesDict] --> [uploadEntriesToFrogress]
        [uploadEntriesToFrogress] --> [requests.post]
    end

    [getProgress] -- "returns (totalStats, progressPerFolder)" --> [ProgressStats]
    [getAsFrogressEntry] -- "dict[str, int]" --> [getFrogressCategoriesDict]
```
**Sources:**
- `src/mapfile_parser/frontends/upload_frogress.py:91-106`
- `src/mapfile_parser/utils.py:55-67`

---

## Key Functions and Classes

### Progress Calculation and Entry Formatting

The core logic resides in `doUploadFrogress`, which orchestrates the call to `progress.getProgress` [src/mapfile_parser/frontends/upload_frogress.py:91-97](). 

The `ProgressStats` class (defined in `progress_stats.py`) contains the method `getAsFrogressEntry(name: str)` [src/mapfile_parser/progress_stats.py:32-36](). This method formats the stats into the specific key-value pairs expected by frogress:
- `{name}`: The decompiled size in bytes.
- `{name}/total`: The total size of the category in bytes.

The function `getFrogressEntriesFromStats` iterates through all folder-specific stats and the global project stats to aggregate these entries into a single dictionary [src/mapfile_parser/frontends/upload_frogress.py:19-39]().

### Metadata and API Utilities

The `utils.py` module provides helper functions to enrich the data with version control information:
- `getGitCommitTimestamp()`: Executes `git show -s --format=%ct` to get the Unix timestamp of the latest commit [src/mapfile_parser/utils.py:39-44]().
- `getGitCommitHash()`: Executes `git rev-parse HEAD` to retrieve the full SHA-1 hash [src/mapfile_parser/utils.py:47-48]().

These are bundled into the final JSON payload via `getFrogressCategoriesDict` and `getFrogressDataDict` [src/mapfile_parser/utils.py:55-67]().

### API Interaction

The `uploadEntriesToFrogress` function handles the network layer [src/mapfile_parser/frontends/upload_frogress.py:42-70]().

| Feature | Implementation |
| :--- | :--- |
| **Endpoint URL** | Generated via `generateFrogressEndpointUrl(baseurl, project, version)` [src/mapfile_parser/utils.py:51-52]() |
| **Authentication** | Passed via the `api_key` field in the JSON body [src/mapfile_parser/utils.py:65]() |
| **Dry Run** | If `dryRun` is `True` or `apikey` is missing, the function prints the entries and exits without calling `requests.post` [src/mapfile_parser/frontends/upload_frogress.py:55-60]() |
| **Error Handling** | Uses `r.raise_for_status()` to catch HTTP errors [src/mapfile_parser/frontends/upload_frogress.py:67]() |

---

## Technical Data Flow

This diagram associates the internal function calls with the specific API data structure.

```mermaid
sequenceDiagram
    participant CLI as upload_frogress.py
    participant Utils as utils.py
    participant Stats as ProgressStats
    participant API as Frogress API

    CLI->>Stats: getAsFrogressEntry("all")
    Stats-->>CLI: {"all": 100, "all/total": 1000}
    
    CLI->>Utils: getFrogressCategoriesDict(entries)
    Utils->>Utils: getGitCommitHash()
    Utils->>Utils: getGitCommitTimestamp()
    Utils-->>CLI: {"timestamp": 123, "git_hash": "abc", "categories": {...}}
    
    CLI->>Utils: getFrogressDataDict(apikey, entries)
    Utils-->>CLI: {"api_key": "secret", "entries": [...]}
    
    CLI->>API: POST [url] with JSON body
```
**Sources:**
- `src/mapfile_parser/frontends/upload_frogress.py:62-66`
- `src/mapfile_parser/utils.py:55-67`
- `src/mapfile_parser/progress_stats.py:32-36`

---

## Configuration and Arguments

The frontend supports both manual command-line arguments and `decomp.yaml` integration via `decomp_settings`.

| Argument | Source | Description |
| :--- | :--- | :--- |
| `project` | `args.project` | The project slug in the frogress database. |
| `version` | `args.version` | The version slug (e.g., `us`, `jp`). |
| `category` | `args.category` | The category slug (e.g., `code`). |
| `apikey` | `args.apikey` | Secret key for API authentication. |
| `plf_ext` | `args.plf_ext` | List of extensions to treat as Partially Linked Files, triggering the `plfResolver` [src/mapfile_parser/frontends/upload_frogress.py:143-152](). |

**Sources:**
- `src/mapfile_parser/frontends/upload_frogress.py:109-141`
- `src/mapfile_parser/frontends/upload_frogress.py:172-235`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/maturin_upload_pypi.yml](.github/workflows/maturin_upload_pypi.yml)
- [.github/workflows/md_lint.yml](.github/workflows/md_lint.yml)
- [.github/workflows/publish_crate.yml](.github/workflows/publish_crate.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [requirements.txt](requirements.txt)
- [tests/README.md](tests/README.md)

</details>



The `mapfile_parser` testing infrastructure is designed to ensure the accuracy of the parsing engine across multiple linker formats and platforms, while maintaining stability through a hybrid Rust/Python architecture. The suite relies on a comprehensive map file corpus, snapshot-based regression testing, and a multi-platform CI/CD pipeline.

## Test Strategy Overview

The repository employs a "Golden Master" or snapshot testing approach. Instead of manually writing assertions for every symbol in a map file, the suite parses a collection of real-world map files and compares the resulting data structures against saved expected outputs.

### Natural Language to Code Entity Mapping

The following diagram illustrates how the testing concepts map to specific scripts and workflows in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Test Corpus"]
        B["Snapshot Testing"]
        C["Integration Testing"]
        D["Multi-platform Validation"]
    end

    subgraph "Code Entity Space"
        A1["tests/maps/"]
        B1["tests/update_outputs.py"]
        B2["check_if_output_files_changed"]
        C1["check_frontends"]
        D1["maturin-action"]
        D2["ci_check_wheel.sh"]
    end

    A --> A1
    B --> B1
    B --> B2
    C --> C1
    D --> D1
    D --> D2
```

**Sources:**
- [.github/workflows/tests.yml:7-22]()
- [.github/workflows/tests.yml:118-133]()
- [.github/workflows/maturin_upload_pypi.yml:57-63]()
- [tests/README.md:3-13]()

## Map File Corpus and Snapshots

The core of the validation logic resides in `tests/maps/`, which contains a variety of map files organized by linker type (e.g., `gnuld`, `mwld`, `ld.lld`) and platform (e.g., `n64`, `gcn`, `wii`) [tests/README.md:5-8](). 

The script `tests/update_outputs.py` acts as the primary tool for generating and updating the expected JSON snapshots of these parsed maps [.github/workflows/tests.yml:53-55](). In CI, the `check_if_output_files_changed` job runs this script and uses `tj-actions/verify-changed-files` to ensure that no pull request inadvertently changes the parsing logic without an intentional update to the snapshots [.github/workflows/tests.yml:7-67]().

For details on the directory structure and how to add new test cases, see **[Test Map Corpus and Output Snapshots](#6.1)**.

**Sources:**
- [tests/README.md:1-13]()
- [.github/workflows/tests.yml:7-67]()

## CI/CD and Multi-Platform Validation

The CI infrastructure, powered by GitHub Actions, ensures the project remains healthy across its supported environments. The pipeline is split into three main categories:

1.  **Frontend Integration**: The `check_frontends` job validates that CLI tools like `sym_info`, `first_diff`, and `progress` do not crash when processing real maps [.github/workflows/tests.yml:118-189]().
2.  **Rust Core Integrity**: The `publish_crate.yml` workflow runs `cargo test` for the core logic and performs MSRV (Minimum Supported Rust Version) checks using `cargo-hack` [.github/workflows/publish_crate.yml:89-128]().
3.  **Cross-Platform Python Wheels**: Using `maturin`, the project builds and verifies wheels for Linux (x86_64, aarch64, armv7, etc.), Windows, and macOS [.github/workflows/maturin_upload_pypi.yml:17-46](). Built wheels are verified using `ci_check_wheel.sh` to ensure they are installable and functional on the target architectures [.github/workflows/maturin_upload_pypi.yml:78-91]().

For details on the automated workflows and release process, see **[CI/CD Pipeline](#6.2)**.

### Testing Lifecycle

The following diagram shows the lifecycle of a change as it passes through the testing infrastructure.

```mermaid
sequenceDiagram
    participant Developer
    participant Local as "Local Environment"
    participant CI as "GitHub Actions"
    
    Developer->>Local: Add new map to "tests/maps/"
    Developer->>Local: Run "update_outputs.py"
    Local-->>Developer: Generates .json snapshots
    Developer->>CI: Git Push
    
    rect rgb(240, 240, 240)
        Note right of CI: check_if_output_files_changed
        CI->>CI: Run "update_outputs.py"
        CI->>CI: verify-changed-files
    end
    
    rect rgb(240, 240, 240)
        Note right of CI: check_frontends
        CI->>CI: Invoke "mapfile_parser sym_info"
        CI->>CI: Invoke "mapfile_parser progress"
    end
    
    rect rgb(240, 240, 240)
        Note right of CI: Build & Verify
        CI->>CI: "cargo test"
        CI->>CI: "maturin build"
        CI->>CI: "ci_check_wheel.sh"
    end
```

**Sources:**
- [.github/workflows/tests.yml:1-189]()
- [.github/workflows/publish_crate.yml:1-150]()
- [.github/workflows/maturin_upload_pypi.yml:1-103]()

## Quality Control (Linting)

Beyond functional tests, the codebase undergoes strict static analysis:
*   **Python**: `mypy` for type checking and `ruff` for linting and formatting [.github/workflows/linting.yml:7-87]().
*   **Rust**: `cargo fmt` for style and `clippy` for idiomatic code, checked across multiple feature flag combinations (e.g., `serde`, `objdiff_report`) [.github/workflows/publish_crate.yml:7-87]().
*   **Documentation**: Markdown files are linted via `articulate/actions-markdownlint` [.github/workflows/md_lint.yml:7-17]().

**Sources:**
- [.github/workflows/linting.yml:1-87]()
- [.github/workflows/publish_crate.yml:1-88]()
- [.github/workflows/md_lint.yml:1-17]()

---

# Page: Test Map Corpus and Output Snapshots

# Test Map Corpus and Output Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/rs/parser.rs](src/rs/parser.rs)
- [src/rs/symbol_decomp_state.rs](src/rs/symbol_decomp_state.rs)
- [tests/README.md](tests/README.md)
- [tests/check_progress_nonmatchings.py](tests/check_progress_nonmatchings.py)
- [tests/maps/gnuld/misc/eth_simple_mips.map](tests/maps/gnuld/misc/eth_simple_mips.map)
- [tests/maps/gnuld/n64/mischiefmakers.map](tests/maps/gnuld/n64/mischiefmakers.map)
- [tests/maps/gnuld/n64/oot_debug_partial_linking.map](tests/maps/gnuld/n64/oot_debug_partial_linking.map)
- [tests/maps/gnuld/n64/oot_debug_partial_linking/boot.map](tests/maps/gnuld/n64/oot_debug_partial_linking/boot.map)
- [tests/maps/gnuld/n64/oot_debug_partial_linking/code.map](tests/maps/gnuld/n64/oot_debug_partial_linking/code.map)
- [tests/maps/mwld/gcn_1.3.2/zelda_tww/GZLE01/d_a_acorn_leaf/d_a_acorn_leaf.plf.MAP](tests/maps/mwld/gcn_1.3.2/zelda_tww/GZLE01/d_a_acorn_leaf/d_a_acorn_leaf.plf.MAP)
- [tests/maps/mwld/gcn_1.3.2/zelda_tww/GZLE01/d_a_acorn_leaf/d_a_acorn_leaf.preplf.MAP](tests/maps/mwld/gcn_1.3.2/zelda_tww/GZLE01/d_a_acorn_leaf/d_a_acorn_leaf.preplf.MAP)
- [tests/maps/mwld/gcn_1.3.2/zelda_tww/GZLE01/d_a_agbsw0/d_a_agbsw0.plf.MAP](tests/maps/mwld/gcn_1.3.2/zelda_tww/GZLE01/d_a_agbsw0/d_a_agbsw0.plf.MAP)
- [tests/maps/mwld/gcn_1.3.2/zelda_tww/GZLE01/d_a_agbsw0/d_a_agbsw0.preplf.MAP](tests/maps/mwld/gcn_1.3.2/zelda_tww/GZLE01/d_a_agbsw0/d_a_agbsw0.preplf.MAP)
- [tests/maps/mwld/gcn_1.3.2/zelda_tww/GZLE01/framework.elf.MAP](tests/maps/mwld/gcn_1.3.2/zelda_tww/GZLE01/framework.elf.MAP)
- [tests/output/gnuld/n64/mischiefmakers.csv](tests/output/gnuld/n64/mischiefmakers.csv)
- [tests/output/gnuld/n64/mischiefmakers.json](tests/output/gnuld/n64/mischiefmakers.json)
- [tests/output/gnuld/n64/mischiefmakers.machine.json](tests/output/gnuld/n64/mischiefmakers.machine.json)
- [tests/output/gnuld/n64/mischiefmakers.objdiff_report.json](tests/output/gnuld/n64/mischiefmakers.objdiff_report.json)
- [tests/output/gnuld/n64/mischiefmakers.sym](tests/output/gnuld/n64/mischiefmakers.sym)
- [tests/output/gnuld/n64/mischiefmakers.symbols.csv](tests/output/gnuld/n64/mischiefmakers.symbols.csv)
- [tests/output/gnuld/n64/oot_debug_partial_linking/boot.csv](tests/output/gnuld/n64/oot_debug_partial_linking/boot.csv)
- [tests/output/gnuld/n64/oot_debug_partial_linking/boot.json](tests/output/gnuld/n64/oot_debug_partial_linking/boot.json)
- [tests/update_outputs.py](tests/update_outputs.py)

</details>



The `mapfile_parser` test suite relies on a comprehensive corpus of real-world linker map files and a snapshot-based regression testing system. This infrastructure ensures that changes to the core parsing engine or frontends do not introduce regressions across the diverse set of supported linker formats (GNU `ld`, LLVM `lld`, and Metrowerks `mwld`).

### Test Corpus Structure

The `tests/maps` directory serves as the ground truth for the parser. It is organized by linker type and target platform to exercise specific parsing logic and regex patterns [src/rs/parser.rs:138-155]().

| Directory | Linker Format | Platforms / Characteristics |
|:---|:---|:---|
| `gnuld/n64` | GNU `ld` | Nintendo 64 (MIPS), includes `NON_MATCHING` symbol fixups. |
| `gnuld/misc` | GNU `ld` | Simple MIPS maps for edge-case validation. |
| `ld.lld/n64` | Clang `ld.lld` | Modern LLVM-based MIPS maps. |
| `mwld/gcn` | Metrowerks `mwld` | GameCube (PowerPC) maps, including v1.3, v2.7, and Wii v1.3. |
| `.../partial_linking` | GNU `ld` | Demonstrates PLF (Partially Linked File) resolution. |

**Sources:** `tests/maps/`, `src/rs/parser.rs`

### Snapshot Generation and Validation

The testing strategy uses **Output Snapshots**. Instead of writing manual assertions for every symbol, the suite runs the frontends against the corpus and compares the results to stored reference files in `tests/output/`.

#### `update_outputs.py` Implementation
This script is the primary tool for maintaining the snapshot library. It iterates through the entire `tests/maps` tree and executes multiple frontends to generate serialized representations of the map data [tests/update_outputs.py:45-97]().

**Data Flow in Snapshot Generation:**
1. **Discovery:** Uses `Path.rglob("*")` to find all map files in the corpus [tests/update_outputs.py:45]().
2. **Parsing:** Invokes `MapFile.newFromMapFile` (or specific factory methods) to create the in-memory object model [tests/update_outputs.py:52-97]().
3. **PLF Resolution:** Employs a `plfResolver` callback to handle maps that reference partially linked objects, ensuring addresses are correctly rebased [tests/update_outputs.py:37-42]().
4. **Serialization:** Generates five distinct file types per map to test different frontend outputs:
   - `.json`: Human-readable JSON via `jsonify` [tests/update_outputs.py:52-56]().
   - `.machine.json`: Compact JSON for machine consumption [tests/update_outputs.py:58-64]().
   - `.sym`: Project64 compatible symbol files via `pj64_syms` [tests/update_outputs.py:67-71]().
   - `.objdiff_report.json`: Integration data for `objdiff` [tests/update_outputs.py:73-82]().
   - `.csv` & `.symbols.csv`: Size summaries and symbol lists [tests/update_outputs.py:84-97]().

**Sources:** `tests/update_outputs.py`

### Progress and Non-Matching Validation

The `tests/check_progress_nonmatchings.py` script validates the parser's ability to correctly attribute sizes when `.NON_MATCHING` suffixes are present. This is critical for decompilation projects where a symbol might exist twice (once as a compiled function and once as a `.NON_MATCHING` assembly reference) [tests/check_progress_nonmatchings.py:8-9]().

#### Logic for Symbol Decompression State
The script simulates the logic found in `SymbolDecompStateIter` [src/rs/symbol_decomp_state.rs:41-72](). It verifies that:
1. If a symbol name ends in `.NON_MATCHING`, its size is transferred to the "real" symbol if the real symbol currently has a size of 0 [tests/check_progress_nonmatchings.py:72-79]().
2. The `ProgressStats` (decomped vs. undecomped size) match hardcoded expectations for specific N64 maps like *Dr. Mario 64* and *Puzzle League 64* [tests/check_progress_nonmatchings.py:88-109]().

**Sources:** `tests/check_progress_nonmatchings.py`, `src/rs/symbol_decomp_state.rs`

### Architecture Mapping: Test Space to Code Space

The following diagram maps the testing components to the core library entities they exercise.

**Test-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Test Space"
        Corpus["Map Corpus (tests/maps/)"]
        SnapGen["Snapshot Generator (update_outputs.py)"]
        ProgCheck["Progress Validator (check_progress_nonmatchings.py)"]
    end

    subgraph "Code Entity Space (mapfile_parser)"
        MF_Parse["MapFile::new_from_map_str"]
        PLF_Res["plfResolver Callback"]
        Sym_State["SymbolDecompStateIter"]
        Json_FE["jsonify frontend"]
    end

    Corpus --> MF_Parse
    SnapGen --> MF_Parse
    SnapGen --> PLF_Res
    SnapGen --> Json_FE
    ProgCheck --> Sym_State
```
**Sources:** `tests/update_outputs.py`, `tests/check_progress_nonmatchings.py`, `src/rs/parser.rs`

### Adding New Test Cases

To add a new test case (e.g., a new linker version or a complex map structure):

1. **Place the Map:** Add the raw `.map` file to the appropriate subdirectory in `tests/maps/`.
2. **Update Snapshots:** Run `python3 tests/update_outputs.py`. This will generate the new reference files in `tests/output/`.
3. **Verify:** Manually inspect the generated `.json` or `.csv` files to ensure the parser interpreted the new map correctly.
4. **CI Integration:** The GitHub Actions workflow `check_if_output_files_changed` will automatically detect these new files. If a code change alters the output of existing maps, CI will fail, signaling a potential regression.

**Snapshot File Relationships**
```mermaid
graph LR
    MapFile["Input: .map file"]
    
    subgraph "update_outputs.py Processing"
        Parser["MapFile.new_from_map_file()"]
        Resolver["plfResolver()"]
    end
    
    subgraph "Snapshot Outputs"
        JSON[".json / .machine.json"]
        SYM[".sym (PJ64)"]
        CSV[".csv (Sizes)"]
        ObjDiff[".objdiff_report.json"]
    end

    MapFile --> Parser
    Parser --> Resolver
    Resolver --> JSON
    Resolver --> SYM
    Resolver --> CSV
    Resolver --> ObjDiff
```
**Sources:** `tests/update_outputs.py`, `src/rs/parser.rs`

### Key Test Utilities

| File | Purpose |
|:---|:---|
| `tests/README.md` | Documentation for running the test suite locally. |
| `tests/output/...` | The reference snapshots against which the library is validated. |
| `src/rs/symbol_decomp_state.rs` | The Rust iterator that determines if a symbol is `Decomped` or `Undecomped` based on file paths and `.NON_MATCHING` flags [src/rs/symbol_decomp_state.rs:8-15](). |

**Sources:** `tests/README.md`, `src/rs/symbol_decomp_state.rs`

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/ci_check_wheel.ps1](.github/scripts/ci_check_wheel.ps1)
- [.github/scripts/ci_check_wheel.sh](.github/scripts/ci_check_wheel.sh)
- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/maturin_upload_pypi.yml](.github/workflows/maturin_upload_pypi.yml)
- [.github/workflows/md_lint.yml](.github/workflows/md_lint.yml)
- [.github/workflows/publish_crate.yml](.github/workflows/publish_crate.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [mypy.ini](mypy.ini)
- [requirements.txt](requirements.txt)

</details>



The `mapfile_parser` project utilizes a comprehensive CI/CD infrastructure powered by GitHub Actions to ensure cross-platform compatibility, maintain code quality across its hybrid Rust/Python architecture, and automate the distribution of high-performance binaries.

## 1. Test Suite and Integration Workflows

The primary testing logic is housed in `.github/workflows/tests.yml`, which validates the core parsing engine and CLI frontends against a matrix of Python versions (3.8 through 3.14, including free-threaded 3.14t) [ .github/workflows/tests.yml:12-22]().

### 1.1. Output Regression Testing (`check_if_output_files_changed`)
This job ensures that changes to the parser do not unintentionally alter the expected output for the map file corpus.
1.  **Environment Setup**: Configures Rust and Python, then uses `uv` for high-speed dependency synchronization [ .github/workflows/tests.yml:28-51]().
2.  **Snapshot Generation**: Runs `tests/update_outputs.py` to generate new snapshots based on the current code [ .github/workflows/tests.yml:55]().
3.  **Verification**: Uses `tj-actions/verify-changed-files` to detect if the generated files differ from those committed in the repository. If changes are detected, the CI fails, instructing the developer to review and commit the new snapshots [ .github/workflows/tests.yml:57-66]().

### 1.2. Frontend Integration Tests (`check_frontends`)
This job verifies that all CLI subcommands (frontends) remain functional and do not crash when processing real-world map files. It executes a battery of commands against the `drmario64.us.map` test case [ .github/workflows/tests.yml:164-190]():

| Frontend | Command Verified |
| :--- | :--- |
| `bss_check` | Validates BSS section consistency between two maps. |
| `first_diff` | Performs byte-by-byte comparison for shift detection. |
| `jsonify` | Exports map structure to JSON format. |
| `objdiff_report` | Generates reports for `objdiff` integration. |
| `pj64_syms` | Generates Project64 emulator symbol files. |
| `progress` | Calculates decomposition percentages. |
| `sym_info` | Looks up specific symbol metadata (e.g., `entrypoint`). |
| `symbol_sizes_csv` | Exports symbol/file size summaries to CSV. |
| `upload_frogress` | Dry-run of the API upload logic. |

**Sources:** [ .github/workflows/tests.yml:7-190]()

---

## 2. Multi-Platform Build Pipeline (Maturin)

The project uses `maturin` to build and package the Rust core as a Python wheel. The workflow in `.github/workflows/maturin_upload_pypi.yml` handles complex cross-compilation for multiple operating systems and architectures.

### 2.1. Build Matrix and Targets
The pipeline builds wheels for the following platforms [ .github/workflows/maturin_upload_pypi.yml:17-217]():

*   **Linux (manylinux/musllinux)**: `x86_64`, `x86`, `aarch64`, `armv7`, `s390x`, `ppc64le`.
*   **Windows**: `x64`, `x86`.
*   **macOS**: `x86_64`, `aarch64`.

### 2.2. Wheel Verification (`ci_check_wheel.sh`)
After building, the pipeline verifies the integrity of the wheels using a specialized script, `ci_check_wheel.sh` (and its PowerShell counterpart `ci_check_wheel.ps1` for Windows) [ .github/scripts/ci_check_wheel.sh:1-39]().

**Wheel Verification Logic Flow**
```mermaid
graph TD
    Start["Start Verification"] --> CreateVenv["uv venv --no-project -p $PYTHON_VERSION"]
    CreateVenv --> FindWheel["find ./dist/ -name 'mapfile_parser-*-$KEY*'"]
    FindWheel --> InstallWheel["uv pip install --no-cache $WHEEL"]
    InstallWheel --> TestImport["uv run python -c 'import mapfile_parser'"]
    TestImport --> Success["Verification Passed"]

    subgraph "ci_check_wheel.sh Entities"
        CreateVenv
        FindWheel
        InstallWheel
        TestImport
    end
```

**Sources:** [ .github/workflows/maturin_upload_pypi.yml:57-102](), [ .github/scripts/ci_check_wheel.sh:14-39](), [ .github/scripts/ci_check_wheel.ps1:5-41]()

---

## 3. Rust Quality and MSRV Checks

The Rust core is validated via `.github/workflows/publish_crate.yml` to ensure adherence to language standards and compatibility.

### 3.1. Linting and Formatting
*   **Format**: Runs `cargo fmt --check` to enforce consistent styling [ .github/workflows/publish_crate.yml:19]().
*   **Clippy**: Runs `cargo clippy` across multiple feature configurations (`serde`, `objdiff_report`, and `all-features`) to catch common mistakes and enforce best practices [ .github/workflows/publish_crate.yml:36-87]().

### 3.2. Minimum Supported Rust Version (MSRV)
The project maintains strict MSRV compliance using `cargo-hack`. This ensures that the library remains buildable on older toolchains often found in restricted environments [ .github/workflows/publish_crate.yml:103-128]().

### 3.3. Crate Publication
On tag pushes, the workflow automatically publishes the Rust crate to `crates.io` using `cargo publish` [ .github/workflows/publish_crate.yml:148-150]().

**Sources:** [ .github/workflows/publish_crate.yml:7-151]()

---

## 4. Python Linting and Static Analysis

Python code quality is enforced in `.github/workflows/linting.yml` using modern tooling [ .github/workflows/linting.yml:1-88]().

*   **Mypy**: Performs static type checking using the configuration in `mypy.ini` [ mypy.ini:1-4](). It specifically targets Python 3.8 compatibility [ .github/workflows/linting.yml:37]().
*   **Ruff**: Used for both linting (`ruff check`) and formatting verification (`ruff format --check`) [ .github/workflows/linting.yml:62-87]().

**CI Entity Mapping**
```mermaid
graph LR
    subgraph "Python Quality Space"
        Ruff["ruff (Linter/Formatter)"]
        Mypy["mypy (Type Checker)"]
        UV["uv (Package Manager)"]
    end

    subgraph "Workflow Files"
        LINT_WF[".github/workflows/linting.yml"]
        MYPY_INI["mypy.ini"]
    end

    LINT_WF -->|"executes"| Ruff
    LINT_WF -->|"executes"| Mypy
    Mypy -->|"reads config"| MYPY_INI
    LINT_WF -->|"uses for venv"| UV
```

**Sources:** [ .github/workflows/linting.yml:7-88](), [ mypy.ini:1-4]()

---

# Page: Glossary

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