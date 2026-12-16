<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · page 8 Native Rust Layer · fetched 2026-11-16 -->

# Native Rust Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [angr/rustylib/__init__.pyi](angr/rustylib/__init__.pyi)
- [angr/rustylib/fuzzer.pyi](angr/rustylib/fuzzer.pyi)
- [native/angr/Cargo.toml](native/angr/Cargo.toml)
- [native/angr/src/fuzzer.rs](native/angr/src/fuzzer.rs)
- [native/angr/src/fuzzer/corpus.rs](native/angr/src/fuzzer/corpus.rs)
- [native/angr/src/fuzzer/engine.rs](native/angr/src/fuzzer/engine.rs)
- [native/angr/src/fuzzer/executor.rs](native/angr/src/fuzzer/executor.rs)
- [native/angr/src/fuzzer/monitor.rs](native/angr/src/fuzzer/monitor.rs)
- [native/angr/src/fuzzer/mutator.rs](native/angr/src/fuzzer/mutator.rs)
- [native/angr/src/segmentlist.rs](native/angr/src/segmentlist.rs)
- [native/clarirs-z3/Cargo.toml](native/clarirs-z3/Cargo.toml)
- [tests/test_fuzzer.py](tests/test_fuzzer.py)
- [tests/utils/test_segment_list.py](tests/utils/test_segment_list.py)

</details>



angr leverages a native Rust layer to enhance performance and provide advanced functionalities that are difficult to implement efficiently in Python. This layer includes components for constraint solving, intermediate language representation, emulation, and fuzzing. These native components are exposed to Python through `pyo3` bindings, primarily under the `angr.rustylib` module.

This page provides a high-level overview of these native components and their integration with the Python codebase. Detailed information about each component can be found on their respective child pages.

## Architecture Overview

The native Rust layer is structured into several crates, each serving a specific purpose. These crates are compiled into a shared library (`rustylib`) that Python can import and interact with.

```mermaid
graph TD
    subgraph Python Layer
        A[angr.claripy] --> B(clarirs-core)
        C[angr.ailment] --> D(rustylib::ailment)
        E[angr.cfg_graph] --> F(rustylib::cfg_graph)
        G[angr.function_graph] --> H(rustylib::function_graph)
        I[angr.segmentlist] --> J(rustylib::segmentlist)
        K[angr.engines.icicle] --> L(icicle-vm)
        M[angr.fuzzer] --> N(icicle-fuzzing)
        M --> O(libafl)
    end

    subgraph Rust Layer
        subgraph Clarirs Solver
            B(clarirs-core) --> P(clarirs-num)
            B --> Q(clarirs-vsa)
            B --> R(clarirs-z3)
            R --> S(z3-sys)
        end

        subgraph AIL & Graph Structures
            D(rustylib::ailment)
            F(rustylib::cfg_graph)
            H(rustylib::function_graph)
            J(rustylib::segmentlist)
        end

        subgraph Icicle & Fuzzer
            L(icicle-vm)
            N(icicle-fuzzing)
            O(libafl)
        end
    end

    style A fill:#add8e6,stroke:#333,stroke-width:2px
    style C fill:#add8e6,stroke:#333,stroke-width:2px
    style E fill:#add8e6,stroke:#333,stroke-width:2px
    style G fill:#add8e6,stroke:#333,stroke-width:2px
    style I fill:#add8e6,stroke:#333,stroke-width:2px
    style K fill:#add8e6,stroke:#333,stroke-width:2px
    style M fill:#add8e6,stroke:#333,stroke-width:2px
```
Diagram: High-level overview of the native Rust layer and its Python bindings.
Sources: [native/angr/Cargo.toml:1-56](), [angr/rustylib/__init__.pyi:1-186]()

The `angr` crate in the native layer (defined in [native/angr/Cargo.toml:1-56]()) acts as the main entry point for Python, exposing various functionalities through `pyo3` bindings. This crate is built as a C-compatible dynamic library (`cdylib`) named `rustylib` [native/angr/Cargo.toml:12-13]().

## Clarirs: Native Constraint Solving

`clarirs` is a collection of Rust crates that provide native constraint solving capabilities. It includes `clarirs-core`, `clarirs-num`, `clarirs-vsa`, and `clarirs-z3`. These crates are designed to offer a high-performance alternative to Python-based symbolic execution components, particularly for operations involving symbolic values and constraints.

The `clarirs-z3` crate [native/clarirs-z3/Cargo.toml:1-18]() specifically integrates with the Z3 SMT solver, providing bindings to its functionalities. The `clarirs` components are exposed to Python through the `angr.claripy` module.

For details, see [Clarirs: Native Constraint Solving](#8.1).

Sources: [native/angr/Cargo.toml:17-20](), [native/clarirs-z3/Cargo.toml:1-18]()

## Rust-Backed AIL and Graph Structures

The native Rust layer implements several core data structures and intermediate representations (IRs) that are critical for angr's static analysis and decompilation capabilities. These include:

- **AIL (Angr Intermediate Language)**: Rust implementations of AIL expressions, statements, and blocks provide a performance-optimized foundation for the decompilation pipeline.
- **VEX Conversion**: Efficient conversion from VEX IR to AIL is handled natively.
- **Graph Structures**: `cfg_graph`, `function_graph`, and `segmentlist` are implemented in Rust to manage control flow graphs, function call graphs, and memory segment information. The `SegmentList` class, for example, manages memory regions and provides efficient querying capabilities [native/angr/src/segmentlist.rs:59-62]().

These Rust-backed structures are exposed to Python via `rustylib` stubs, allowing Python analyses to interact with them seamlessly. For instance, `angr.rustylib.SegmentList` provides methods like `occupy` and `release` for managing memory segments [angr/rustylib/__init__.pyi:155-171]().

For details, see [Rust-Backed AIL and Graph Structures](#8.2).

Sources: [native/angr/src/segmentlist.rs:1-616](), [angr/rustylib/__init__.pyi:37-186]()

## Icicle Emulator and Fuzzer

The native layer includes `Icicle`, a concrete emulation engine, and a fuzzer built on top of `LibAFL`.

- **Icicle Emulator**: `icicle-vm` provides a high-performance concrete execution environment. It is integrated into angr's `SimEngineUnicorn` and can be used for faster concrete execution.
- **LibAFL-based Fuzzer**: The `icicle-fuzzing` crate, along with `libafl` and `libafl_bolts`, forms the basis of a native fuzzer. This fuzzer allows users to define a Python harness function (`apply_fn`) that manipulates a `SimState` and then executes it using the Icicle emulator [native/angr/src/fuzzer/executor.rs:66-71](). The fuzzer collects coverage feedback, such as edge hitmaps, to guide its exploration [native/angr/src/fuzzer/executor.rs:159-168](). The `Fuzzer` class in `angr.rustylib.fuzzer` provides the Python interface to this native fuzzing engine [angr/rustylib/fuzzer.pyi:69-88](). It supports both in-memory and on-disk corpora for managing test cases [native/angr/src/fuzzer/corpus.rs:56-57]().

```mermaid
graph TD
    subgraph Python
        P[angr.fuzzer.Fuzzer] --> |"__init__ (base_state, apply_fn, ...)"| R(rustylib::fuzzer::Fuzzer)
        P --> |"run_once(), run()"| R
        P_STATE[angr.SimState]
        P_ENGINE[angr.engines.icicle.UberIcicleEngine]
    end

    subgraph Rust (rustylib)
        R(rustylib::fuzzer::Fuzzer) --> E(rustylib::fuzzer::PyExecutorInner)
        E --> I(icicle-vm)
        E --> L(libafl)
        E --> O(libafl_bolts)
        E --> C(rustylib::fuzzer::corpus)
        E --> M(rustylib::fuzzer::mutator)
        E --> N(rustylib::fuzzer::monitor)

        subgraph LibAFL Components
            L_FUZZER[libafl::StdFuzzer]
            L_STATE[libafl::StdState]
            L_CORPUS[libafl::corpus::Corpus]
            L_EXECUTOR[libafl::executors::Executor]
            L_MONITOR[libafl::monitors::Monitor]
            L_MUTATOR[libafl::mutators::Mutator]
        end

        E -- "Implements LibAFL Executor trait" --> L_EXECUTOR
        R -- "Manages LibAFL Fuzzer and State" --> L_FUZZER
        R -- "Manages LibAFL Fuzzer and State" --> L_STATE
        C -- "Wraps LibAFL Corpus" --> L_CORPUS
        M -- "Wraps LibAFL Mutator" --> L_MUTATOR
        N -- "Wraps LibAFL Monitor" --> L_MONITOR
    end

    subgraph Icicle
        I(icicle-vm)
    end

    subgraph Python-Rust Bridge
        P_STATE -- "Passed to PyExecutorInner" --> E
        P_ENGINE -- "Optional, passed to PyExecutorInner" --> E
        E -- "Calls Python apply_fn" --> P_STATE
        E -- "Extracts edge_hitmap from SimState" --> P_STATE
        N -- "Calls Python progress_callback" --> P
    end
```
Diagram: Icicle Emulator and Fuzzer Integration
Sources: [native/angr/Cargo.toml:24-27](), [native/angr/src/fuzzer.rs:1-228](), [native/angr/src/fuzzer/executor.rs:1-203](), [native/angr/src/fuzzer/corpus.rs:1-445](), [native/angr/src/fuzzer/monitor.rs:1-120](), [angr/rustylib/fuzzer.pyi:1-105](), [tests/test_fuzzer.py:105-136]()

For details, see [Icicle Emulator and Fuzzer](#8.3).

Sources: [native/angr/Cargo.toml:24-27](), [native/angr/src/fuzzer.rs:1-228](), [native/angr/src/fuzzer/executor.rs:1-203](), [native/angr/src/fuzzer/corpus.rs:1-445](), [native/angr/src/fuzzer/monitor.rs:1-120](), [angr/rustylib/fuzzer.pyi:1-105](), [tests/test_fuzzer.py:105-136]()

---

