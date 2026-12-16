<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/mapfile_parser · page 4 Rust Core and Python Bindings · fetched 2026-11-16 -->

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

