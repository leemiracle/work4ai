<!-- source: DeepWiki mcp.deepwiki.com · repo c3rb3ru5d3d53c/binlex · page 3 APIs and Interfaces · fetched 2026-11-16 -->

# APIs and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/logo.svg](assets/logo.svg)
- [bindings/python/project/binlex/__init__.py](bindings/python/project/binlex/__init__.py)
- [bindings/python/project/binlex/__init__.pyi](bindings/python/project/binlex/__init__.pyi)
- [bindings/python/src/lib.rs](bindings/python/src/lib.rs)
- [crates/binlex_tools/binlex-web/src/assets/logo.svg](crates/binlex_tools/binlex-web/src/assets/logo.svg)
- [src/lib.rs](src/lib.rs)

</details>



This page provides a high-level overview of the different ways to interact with the Binlex framework. Binlex is designed as a multi-layered system, offering everything from low-level Rust primitives to high-level Python bindings and specialized command-line utilities.

## Interface Overview

Binlex exposes its genetic trait extraction and binary analysis capabilities through four primary interfaces. Each interface is tailored for specific use cases, ranging from manual research to automated pipeline integration.

```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["binlex-cli suite"]
        RAPI["Rust API (binlex crate)"]
        PAPI["Python API (PyO3 bindings)"]
    end

    subgraph "Core Logic [src/lib.rs]"
        CFG["controlflow"]
        SEM["semantics"]
        GEN["genetics"]
        LIFT["lifters"]
    end

    subgraph "Data & Config"
        CONF["Configuration [config.rs]"]
        VDB["Vector DB / Server"]
    end

    CLI --> CONF
    RAPI --> CONF
    PAPI --> CONF
    
    CLI --> CFG
    RAPI --> CFG
    PAPI --> CFG
    
    CFG --> SEM
    SEM --> LIFT
    LIFT --> GEN
    GEN --> VDB
```

Sources: [src/lib.rs:23-50](), [README.md:29-38]()

---

## [Command Line Interface](#3.1)

The Binlex CLI suite consists of several specialized tools designed for "Unix-style" piping and automation. These tools typically consume binary files and emit JSON traits, which can be further processed by utilities like `jq`.

*   **`binlex`**: The primary engine for trait extraction (instructions, blocks, functions).
*   **`binlex-yara`**: Generates YARA rules from extracted genetic patterns.
*   **`binlex-hash`**: A utility for calculating specialized hashes (MinHash, TLSH, SHA256).
*   **`binlex-symbols`**: Ingests and converts symbol information for trait enrichment.
*   **`binlex-image`**: Generates visual representations (bitmaps, entropy maps) of binaries.

For details, see [Command Line Interface](#3.1).

Sources: [README.md:45-54]()

---

## [Rust API](#3.2)

The Rust API is the native interface for the Binlex framework, located in the core `binlex` crate. It provides the most performant access to the analysis pipeline and is the foundation upon which all other interfaces are built.

Key components of the Rust API include:
*   **`Configuration`**: The central object managing analysis toggles and processor settings.
*   **`ControlFlow`**: Traits and structures for building and traversing the Graph/Function/Block hierarchy.
*   **`Processor`**: An extensible trait for implementing custom analysis logic that hooks into the extraction lifecycle.

For details, see [Rust API](#3.2).

Sources: [src/lib.rs:26-42](), [src/lib.rs:56-61]()

---

## [Python API](#3.3)

Binlex provides comprehensive Python bindings generated via PyO3. These bindings allow security researchers to perform complex binary analysis, symbolic execution, and IR lifting within Python scripts or Jupyter notebooks.

The Python package `binlex` mirrors the Rust crate structure:
*   **`binlex.controlflow`**: Manage CFGs and genetic hierarchies.
*   **`binlex.lifters`**: Access LLVM and VEX lifting backends.
*   **`binlex.symbolic`**: Interface with the symbolic execution engine.

For details, see [Python API](#3.3).

Sources: [bindings/python/src/lib.rs:78-114](), [bindings/python/project/binlex/__init__.py:31-56]()

---

## [Configuration](#3.4)

Binlex behavior is governed by a unified configuration system. This system allows users to fine-tune the granularity of trait extraction, enable or disable specific lifters, and configure communication with the Binlex Server.

| Interface | Configuration Method |
| :--- | :--- |
| **CLI** | TOML file (default or via `--config`) |
| **Rust** | `binlex::Configuration` struct |
| **Python** | `binlex.Configuration` class |
| **Environment** | `BINLEX_CONFIG` environment variables |

For details, see [Configuration](#3.4).

Sources: [src/lib.rs:56-57](), [README.md:115-121]()

---

## Code Entity Mapping

The following diagram bridges the high-level interface concepts to the specific code entities defined in the `binlex` and `binlex-python` libraries.

```mermaid
graph LR
    subgraph "Python Entity Space"
        PY_CFG["binlex.Configuration"]
        PY_ARCH["binlex.Architecture"]
        PY_SEM["binlex.semantics"]
    end

    subgraph "Rust Entity Space"
        RS_CFG["binlex::config::Configuration"]
        RS_ARCH["binlex::core::Architecture"]
        RS_SEM["binlex::semantics::*"]
        RS_PROC["binlex::processor::Processor"]
    end

    PY_CFG <--> RS_CFG
    PY_ARCH <--> RS_ARCH
    PY_SEM <--> RS_SEM
    
    RS_CFG --> RS_PROC
    RS_SEM --> RS_PROC
```

Sources: [bindings/python/src/lib.rs:104-110](), [src/lib.rs:26-46]()

---

