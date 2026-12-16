<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 2 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [rust/core/Cargo.toml](rust/core/Cargo.toml)
- [rust/core/src/engine/app.rs](rust/core/src/engine/app.rs)
- [rust/core/src/engine/component.rs](rust/core/src/engine/component.rs)
- [rust/core/src/engine/context.rs](rust/core/src/engine/context.rs)
- [rust/core/src/engine/execution.rs](rust/core/src/engine/execution.rs)
- [rust/core/src/engine/live_component.rs](rust/core/src/engine/live_component.rs)
- [rust/core/src/engine/mod.rs](rust/core/src/engine/mod.rs)
- [rust/core/src/prelude.rs](rust/core/src/prelude.rs)
- [rust/core/src/state/db_schema.rs](rust/core/src/state/db_schema.rs)
- [rust/py/Cargo.toml](rust/py/Cargo.toml)
- [rust/py/src/app.rs](rust/py/src/app.rs)
- [rust/py/src/component.rs](rust/py/src/component.rs)
- [rust/py/src/prelude.rs](rust/py/src/prelude.rs)
- [rust/utils/Cargo.toml](rust/utils/Cargo.toml)
- [rust/utils/src/lib.rs](rust/utils/src/lib.rs)
- [rust/utils/src/retryable.rs](rust/utils/src/retryable.rs)

</details>



This page describes CocoIndex's high-level architecture, including its three-tier design, Python-Rust hybrid implementation, and how components relate. 

CocoIndex is structured around a declarative model where data flows through processing components and target states are reconciled incrementally [rust/core/src/engine/execution.rs:87-115](). For details on the Python SDK package layout and common types, see [Python SDK Overview](#2.1). For information on the Rust core engine, memoization, and state management, see [Rust Engine Internals](#2.2). For pure Rust pipeline development, see [Rust SDK](#2.3).

## Three-Tier Architecture

CocoIndex is organized into three distinct layers that separate user-facing declarative APIs from high-performance execution.

### Layer 1: User Interface & Python API
The top layer provides the declarative programming model where users specify the relationship between sources and targets. Key entry points include the `App` class `[rust/core/src/engine/app.rs:87-107]()` and processing components `[rust/core/src/engine/component.rs:63-76]()`.

### Layer 2: Python SDK (Abstractions)
The middle layer implements high-level abstractions, managing component lifecycles, context sharing, and orchestration. For a deeper dive, see [Python SDK Overview](#2.1).

### Layer 3: Rust Engine (Execution)
The bottom layer provides high-performance execution through a Rust implementation exposed via PyO3. It handles change detection, memoization caching via LMDB, and atomic target state reconciliation. For details, see [Rust Engine Internals](#2.2).

Title: "Three-Tier Architecture Component Map"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PythonApp["Python App & Decorators"]
        PythonSDK["Python SDK Abstractions"]
    end

    subgraph "CodeEntitySpace"
        AppClass["App<br/>rust/core/src/engine/app.rs:87"]
        ComponentTrait["ComponentProcessor<br/>rust/core/src/engine/component.rs:63"]
        AppContextStruct["AppContext<br/>rust/core/src/engine/context.rs:68"]
        AppStoreStruct["AppStore<br/>rust/core/src/state_store/mod.rs"]
    end

    PythonApp --> AppClass
    PythonSDK --> ComponentTrait
    ComponentTrait --> AppContextStruct
    AppContextStruct --> AppStoreStruct
```
Sources: [rust/core/src/engine/app.rs:87-107](), [rust/core/src/engine/component.rs:63-76](), [rust/core/src/engine/context.rs:68-78]()

---

## Python-Rust Integration via Maturin

CocoIndex bridges Python and Rust using **Maturin**, which compiles the Rust workspace `[Cargo.toml:1-12]()` into a native Python extension module named `cocoindex._internal.core`. 

The PyO3 binding layer `[rust/py/src/component.rs:42-67]()` connects Python callbacks and asynchronous execution loops to the Tokio-powered Rust core engine `[rust/core/src/engine/app.rs:155-176]()`. For details on the FFI layer, build configuration, and ABI3 interface, see [PyO3 Integration and Build System](#2.2.1).

Title: "Python-Rust Hybrid Integration Architecture"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PythonCallbacks["Python Processing Callbacks"]
    end

    subgraph "CodeEntitySpace"
        PyProcessor["PyComponentProcessor<br/>rust/py/src/component.rs:42"]
        RustEngine["ComponentProcessor<br/>rust/core/src/engine/component.rs:63"]
        TokioRuntime["Tokio Runtime<br/>rust/core/src/engine/runtime.rs"]
    end

    PythonCallbacks --> PyProcessor
    PyProcessor --> RustEngine
    RustEngine --> TokioRuntime
```
Sources: [Cargo.toml:1-12](), [rust/core/src/engine/component.rs:63-76](), [rust/py/src/component.rs:42-67]()

---

## Data Flow and Incremental Processing

Data flows through processing components identified by a `StablePath` [rust/core/src/engine/execution.rs:98-100](). The engine uses fingerprinting and LMDB storage (`db_schema.rs`) to detect logic or input changes [rust/core/src/state/db_schema.rs:64-91]().

If cached memoization entries are valid, re-processing is skipped; otherwise, the component executes and reconciles target states atomically [rust/core/src/engine/execution.rs:87-115]().

Sources: [rust/core/src/engine/execution.rs:87-115](), [rust/core/src/state/db_schema.rs:64-91]()

---

## Summary of Child Pages

- **[Python SDK Overview](#2.1)** — Package layout, common types (`StableKey`, `Symbol`), and async/sync API composition.
- **[Rust Engine Internals](#2.2)** — Core engine execution lifecycle, memoization fingerprinting, LMDB layout, and target state reconciliation.
- **[Rust SDK](#2.3)** — Native Rust SDK (`rust/sdk/cocoindex`), `cocoindex_macros` proc-macros, and pure Rust pipeline authoring.

---

