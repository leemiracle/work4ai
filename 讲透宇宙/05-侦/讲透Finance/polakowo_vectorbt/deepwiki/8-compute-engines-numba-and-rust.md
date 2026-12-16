<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 8 Compute Engines: Numba and Rust · fetched 2026-11-12 -->

# Compute Engines: Numba and Rust

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [vectorbt/_engine.py](vectorbt/_engine.py)
- [vectorbt/generic/dispatch.py](vectorbt/generic/dispatch.py)
- [vectorbt/indicators/dispatch.py](vectorbt/indicators/dispatch.py)
- [vectorbt/labels/dispatch.py](vectorbt/labels/dispatch.py)

</details>



`vectorbt` is designed with a dual-engine architecture, leveraging both Numba and Rust for high-performance computations. This page provides a high-level overview of how `vectorbt` dispatches operations to these engines, the structure of the Rust extension, and how performance is measured and compared. The goal is to offer flexibility and optimal performance, allowing users to choose the most suitable engine for their needs or let `vectorbt` decide automatically.

## Engine Resolution and Dispatch Layer

`vectorbt` employs an engine-neutral API, meaning that most public functions can be executed using either the Numba or Rust engine without changing the Python code. This is achieved through a dispatch layer that intelligently routes function calls to the appropriate compiled kernel.

The core logic for engine resolution resides in `vectorbt/_engine.py` [vectorbt/_engine.py:1-370](). This module defines how `vectorbt` determines which engine to use based on global settings, function-specific `engine` arguments, and compatibility checks. Key components include:
- `resolve_engine()`: The primary function for deciding between Numba and Rust for a given call.
- `is_rust_available()` [vectorbt/_engine.py:51-74](): Checks if the `vectorbt-rust` package is installed and version-compatible.
- `RustSupport` [vectorbt/_engine.py:30-49]() and `RustConversion` [vectorbt/_engine.py:18-27]() dataclasses: Used to communicate whether a function call is supported by Rust and if any array conversions are needed.
- Compatibility functions (e.g., `array_compatible_with_rust()` [vectorbt/_engine.py:108-124](), `flex_array_compatible_with_rust()`, `scalar_compatible_with_rust()`): These functions assess if input arguments meet the requirements of the Rust engine, such as data types and array dimensions.
- `prepare_array_for_rust()` [vectorbt/_engine.py:138-151](): Handles necessary data type conversions for arrays before passing them to Rust kernels.

Each `vectorbt` submodule that contains compiled kernels (e.g., `generic`, `signals`, `records`, `returns`, `indicators`, `labels`, `portfolio`) has a corresponding `dispatch.py` file (e.g., `vectorbt/generic/dispatch.py` [vectorbt/generic/dispatch.py:1-198](), `vectorbt/labels/dispatch.py` [vectorbt/labels/dispatch.py:1-198](), `vectorbt/indicators/dispatch.py` [vectorbt/indicators/dispatch.py:1-208]()). These files contain engine-neutral wrapper functions that call `resolve_engine()` and then import and execute the appropriate Numba (`_nb.py`) or Rust (`_rs`) kernel.

Users can control the engine selection:
- **Globally**: By setting `vbt.settings["engine"] = "rust"` [rust/README.md:79-80]().
- **Per-call**: By passing `engine="rust"` to specific functions [rust/README.md:72-73]().
- **Automatic**: The default `engine="auto"` [rust/README.md:85-87]() attempts to use Rust if available and compatible, falling back to Numba otherwise.

For details on the dispatch logic and compatibility checks, see [Engine Resolution and Dispatch Layer](#8.1).

### Engine Dispatch Flow
```mermaid
graph TD
    A[Python API Call] --> B{Engine Parameter?};
    B -- "engine='numba'" --> C[Call Numba Kernel];
    B -- "engine='rust'" --> D{Rust Available & Compatible?};
    B -- "engine='auto'" --> D;
    D -- "Yes" --> E[Call Rust Kernel];
    D -- "No" --> C;
    C --> F[Return Result];
    E --> F;
    D -- "No, with error" --> G[Raise Error];

    subgraph "vectorbt/_engine.py"
        D -- "is_rust_available()" --> H[Check Rust Installation];
        D -- "array_compatible_with_rust()" --> I[Check Array Compatibility];
        D -- "combine_rust_support()" --> J[Aggregate Compatibility];
        E -- "prepare_array_for_rust()" --> K[Convert Arrays for Rust];
    end

    subgraph "Module Dispatch (e.g., vectorbt/generic/dispatch.py)"
        A --> L[Engine-Neutral Wrapper Function];
        L --> B;
    end

    subgraph "Rust Kernel Crate (vectorbt_rust)"
        E --> M[Rust Kernel Function (e.g., shuffle_1d_rs)];
    end

    subgraph "Numba Kernel Module (e.g., vectorbt/generic/nb.py)"
        C --> N[Numba Kernel Function (e.g., shuffle_1d_nb)];
    end
```
Sources:
- [vectorbt/_engine.py:1-370]()
- [vectorbt/generic/dispatch.py:1-198]()
- [vectorbt/labels/dispatch.py:1-198]()
- [vectorbt/indicators/dispatch.py:1-208]()
- [rust/README.md:72-87]()

## Rust Kernel Crate

The `vectorbt-rust` package provides Rust-accelerated kernels that serve as high-performance alternatives to `vectorbt`'s Numba implementations. This optional extension is built as a Python extension module using `PyO3` and `maturin`.

The Rust codebase is located in the `rust/` directory. Key files and their roles include:
- `rust/Cargo.toml` [rust/Cargo.toml:1-23](): The manifest file for the Rust project, defining package metadata, dependencies (like `pyo3` for Python integration and `ndarray` for array manipulation), and build profiles.
- `rust/Cargo.lock` [rust/Cargo.lock:1-247](): Automatically generated by Cargo, it specifies the exact versions of dependencies used.
- `rust/pyproject.toml`: Used by `maturin` to build the Rust extension into a Python package.
- `rust/src/lib.rs`: The main library file that exposes Rust functions to Python. It uses `PyO3` macros to define the Python module `vectorbt_rust` and registers the various kernel modules.
- `rust/src/*.rs` (e.g., `generic.rs`, `portfolio.rs`, `signals.rs`, `records.rs`, `returns.rs`, `indicators.rs`, `labels.rs`): These files contain the actual Rust kernel implementations, mirroring the structure of the Numba kernels. They are designed to be drop-in replacements, maintaining the same argument order and return shapes as their Numba counterparts.

Installation of the Rust extension can be done via `pip install "vectorbt[rust]"` or `pip install vectorbt-rust` [rust/README.md:30-38](). `vectorbt-rust` must be version-compatible with `vectorbt`; a mismatch will cause `vectorbt` to fall back to Numba [vectorbt/_engine.py:59-69]().

For a detailed look at the Rust crate structure and kernel implementations, see [Rust Kernel Crate](#8.2).

### Rust Crate Structure
```mermaid
graph TD
    A[rust/Cargo.toml] --> B[Defines Package Metadata & Dependencies];
    A --> C[Specifies `vectorbt-rust` as a `cdylib`];
    B --> D[pyo3];
    B --> E[numpy];
    B --> F[ndarray];
    G[rust/Cargo.lock] --> H[Exact Dependency Versions];
    I[rust/pyproject.toml] --> J[Maturin Build Configuration];
    K[rust/src/lib.rs] --> L[PyO3 Module `vectorbt_rust`];
    L --> M[Register `generic` module];
    L --> N[Register `portfolio` module];
    L --> O[Register `signals` module];
    L --> P[Register `records` module];
    L --> Q[Register `returns` module];
    L --> R[Register `indicators` module];
    L --> S[Register `labels` module];
    M --> T[rust/src/generic.rs];
    N --> U[rust/src/portfolio.rs];
    O --> V[rust/src/signals.rs];
    P --> W[rust/src/records.rs];
    Q --> X[rust/src/returns.rs];
    R --> Y[rust/src/indicators.rs];
    S --> Z[rust/src/labels.rs];
```
Sources:
- [rust/Cargo.toml:1-23]()
- [rust/Cargo.lock:1-247]()
- [rust/README.md:30-38]()
- [vectorbt/_engine.py:59-69]()

## Benchmarks and Performance Measurement

`vectorbt` includes a dedicated benchmarking suite to compare the performance of its Numba and Rust kernels. These benchmarks are crucial for verifying performance gains and ensuring correctness between the two implementations.

The `benchmarks/` directory [benchmarks/README.md:1-3]() contains the tooling:
- `benchmarks/bench_engine.py`: This script is used for single-run comparisons between Numba and Rust for specific functions. It allows control over input array shapes (`--rows`, `--cols`), window sizes (`--window`), NaN ratios (`--nan-ratio`), and includes options for correctness checking (`--check`) and layout modes (`view`, `contiguous`, `copy-included`) [benchmarks/README.md:30-82]().
- `benchmarks/bench_matrix.py`: This script generates comprehensive markdown reports (`BENCHMARKS.md`, `BENCHMARKS_NUMBA.md`, `BENCHMARKS_RUST.md`) that summarize performance across a range of functions and input configurations [benchmarks/README.md:101-113]().

Benchmark results are typically presented as speedup ratios (`numba_s / rust_s`), where values greater than 1.00x indicate Rust is faster [benchmarks/README.md:127-129](). It's important to use release builds of the Rust extension for accurate performance measurements, as debug builds introduce overhead [benchmarks/README.md:60-61]().

For detailed instructions on running benchmarks and interpreting results, see [Benchmarks and Performance Measurement](#8.3).

Sources:
- [benchmarks/README.md:1-163]()
- [rust/README.md:60-61]()

---

