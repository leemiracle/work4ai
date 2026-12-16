<!-- source: DeepWiki mcp.deepwiki.com · repo pola-rs/polars · page 3 Python-Rust Interface · fetched 2026-11-19 -->

# Python-Rust Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/polars-arrow/Cargo.toml](crates/polars-arrow/Cargo.toml)
- [crates/polars-io/Cargo.toml](crates/polars-io/Cargo.toml)
- [crates/polars-io/src/cloud/dns.rs](crates/polars-io/src/cloud/dns.rs)
- [crates/polars-python/src/c_api/mod.rs](crates/polars-python/src/c_api/mod.rs)
- [crates/polars-python/src/lib.rs](crates/polars-python/src/lib.rs)
- [crates/polars-time/Cargo.toml](crates/polars-time/Cargo.toml)
- [deny.toml](deny.toml)
- [py-polars/pyproject.toml](py-polars/pyproject.toml)
- [py-polars/requirements-dev.txt](py-polars/requirements-dev.txt)
- [py-polars/runtime/polars-runtime-32/Cargo.toml](py-polars/runtime/polars-runtime-32/Cargo.toml)
- [py-polars/runtime/polars-runtime-64/Cargo.toml](py-polars/runtime/polars-runtime-64/Cargo.toml)
- [py-polars/runtime/polars-runtime-compat/Cargo.toml](py-polars/runtime/polars-runtime-compat/Cargo.toml)
- [py-polars/runtime/template/Cargo.template.toml](py-polars/runtime/template/Cargo.template.toml)
- [py-polars/src/polars/_plr.py](py-polars/src/polars/_plr.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Python-Rust integration in Polars, explaining how the Python front-end interfaces with the high-performance Rust core engine. Polars relies on PyO3 to expose its data structures and execution engines to Python, while maintaining a modular runtime loading mechanism and an extensible plugin framework.

As this is a parent page, high-level concepts are summarized below. For deep technical implementation details, refer to the following child pages:
- For PyO3 bindings, wrappers (`PyDataFrame`, `PySeries`, `PyExpr`), data conversions, UDF dispatch, and Arrow/NumPy interop, see [PyO3 Bindings and FFI Layer](#3.1).
- For runtime variant compilation, CPU feature detection, Maturin build configuration, and wheel generation, see [Runtime Selection and Build System](#3.2).
- For the `pyo3-polars` plugin framework, expression derivation macros, function registration, and custom IO plugins, see [Plugin System (pyo3-polars)](#3.3).

Sources: [py-polars/src/polars/_plr.py:1-102](), [py-polars/pyproject.toml:1-50]()

---

## Architecture and Integration Overview

The Python-Rust interface bridges the Python process space with the compiled Rust core library (`crates/polars-python/`). At runtime, Polars dynamically loads a compiled extension module (`_polars_runtime`) that exposes core data structures and operators to Python wrapper classes [py-polars/src/polars/_plr.py:14-41]().

### System Architecture Diagram

Title: "PolarsPythonRustIntegrationArchitecture"
```mermaid
graph TB
    subgraph "PythonSpace [py-polars/src/polars/]"
        UserCode["UserPythonCode"]
        PyWrapper["PythonWrapperClasses<br/>polars.DataFrame<br/>polars.Series<br/>polars.Expr"]
        RuntimeLoader["_plr Module<br/>[py-polars/src/polars/_plr.py]"]
    end
    
    subgraph "PyO3ExtensionLayer [crates/polars-python/]"
        RuntimeModule["_polars_runtime Module<br/>[crates/polars-python/src/c_api/mod.rs]"]
        PyDataFrame["PyDataFrame<br/>[crates/polars-python/src/dataframe.rs]"]
        PySeries["PySeries<br/>[crates/polars-python/src/series.rs]"]
        PyExpr["PyExpr<br/>[crates/polars-python/src/expr/mod.rs]"]
    end
    
    subgraph "RustCoreLayer [crates/]"
        CoreDataFrame["DataFrame<br/>[crates/polars-core/]"]
        CoreSeries["Series<br/>[crates/polars-core/]"]
        CoreExpr["Expr<br/>[crates/polars-plan/]"]
    end
    
    UserCode --> PyWrapper
    PyWrapper --> RuntimeLoader
    RuntimeLoader --> RuntimeModule
    RuntimeModule --> PyDataFrame
    RuntimeModule --> PySeries
    RuntimeModule --> PyExpr
    PyDataFrame --> CoreDataFrame
    PySeries --> CoreSeries
    PyExpr --> CoreExpr
```

Sources: [py-polars/src/polars/_plr.py:1-102](), [crates/polars-python/src/c_api/mod.rs:108-125]()

---

## 3.1 PyO3 Bindings and FFI Layer

The PyO3 binding layer (`crates/polars-python/`) maps native Rust data types (`DataFrame`, `Series`, `Expr`, `LazyFrame`) onto Python-accessible classes (`PyDataFrame`, `PySeries`, `PyExpr`, `PyLazyFrame`) [crates/polars-python/src/c_api/mod.rs:110-123](). This layer handles zero-copy Arrow memory sharing via the Arrow C Data Interface, NumPy array interop, and user-defined function (UDF) dispatch.

For detailed information on PyO3 classes, memory conversion routines, and FFI integrations, see [PyO3 Bindings and FFI Layer](#3.1).

Sources: [crates/polars-python/src/c_api/mod.rs:108-125]()

---

## 3.2 Runtime Selection and Build System

Polars compiles its Rust extension into distinct runtime variants (`rt32`, `rt64`, and `rtcompat`) to accommodate different CPU architectures and pointer widths [py-polars/src/polars/_plr.py:53](). The Python loader (`_plr.py`) inspects environment variables (`POLARS_FORCE_PKG`, `POLARS_PREFER_PKG`), validates CPU instruction set flags, and dynamically imports the appropriate binary wheel [py-polars/src/polars/_plr.py:44-99]().

For details on Cargo workspace packaging, Maturin build configuration, CPU feature detection, and wheel generation, see [Runtime Selection and Build System](#3.2).

Sources: [py-polars/src/polars/_plr.py:1-102](), [py-polars/pyproject.toml:1-50]()

---

## 3.3 Plugin System (pyo3-polars)

The `pyo3-polars` crate provides a standalone framework for extending Polars with custom Rust expressions and IO sources without modifying the main codebase [Cargo.toml:149](). Using procedural macros like `polars_expr`, developers can define custom expression kernels and register them with Python via `register_plugin_function` [pyo3-polars/pyo3-polars-derive/]() [pyo3-polars/pyo3-polars/]().

For documentation on writing expression plugins, IO connectors, and custom Python datasets, see [Plugin System (pyo3-polars)](#3.3).

Sources: [Cargo.toml:149-150]()

---

