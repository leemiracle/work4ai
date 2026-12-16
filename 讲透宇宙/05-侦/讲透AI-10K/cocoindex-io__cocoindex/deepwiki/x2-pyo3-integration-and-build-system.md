<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · extra page PyO3 Integration and Build System · fetched 2026-11-19 -->

# PyO3 Integration and Establish System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [python/cocoindex/_internal/__init__.py](python/cocoindex/_internal/__init__.py)
- [python/cocoindex/_internal/api.py](python/cocoindex/_internal/api.py)
- [python/cocoindex/_internal/app.py](python/cocoindex/_internal/app.py)
- [python/cocoindex/_internal/core.pyi](python/cocoindex/_internal/core.pyi)
- [python/cocoindex/_internal/function.py](python/cocoindex/_internal/function.py)
- [rust/core/Cargo.toml](rust/core/Cargo.toml)
- [rust/core/src/engine/function.rs](rust/core/src/engine/function.rs)
- [rust/core/src/engine/profile.rs](rust/core/src/engine/profile.rs)
- [rust/py/src/context.rs](rust/py/src/context.rs)
- [rust/py/src/function.rs](rust/py/src/function.rs)
- [rust/py/src/lib.rs](rust/py/src/lib.rs)
- [rust/py/src/profile.rs](rust/py/src/profile.rs)
- [rust/py/src/runtime.rs](rust/py/src/runtime.rs)
- [rust/utils/Cargo.toml](rust/utils/Cargo.toml)
- [rust/utils/src/lib.rs](rust/utils/src/lib.rs)
- [rust/utils/src/retryable.rs](rust/utils/src/retryable.rs)

</details>



## Purpose and Scope

This document details the Python-Rust Foreign Function Interface (FFI) layer in CocoIndex, which enables seamless integration between the high-performance Rust execution engine (`cocoindex_core`) and the Python SDK. Built using [PyO3](https://pyo3.rs/) (`rust/py`), this architecture bridges Python's `asyncio` event loop with Rust's asynchronous `tokio` runtime, manages data marshalling, implements the ABI3 stable Python interface, and uses `maturin` for packaging and building.

Sources: `Cargo.toml:1-12](), [rust/py/src/lib.rs:26-28]()

---

## PyO3 Module Architecture

CocoIndex's Rust engine is compiled as a C dynamic library (`cdylib`) and loaded by Python as an extension module (`cocoindex._internal.core`). The workspace separates core data structures from the Python binding layer (`rust/py`), utility crates (`rust/py_utils`), and type stubs (`python/cocoindex/_internal/core.pyi`).

### Module Structure and Code Entity Mapping

The diagram below bridges natural language descriptions of the initialization and module hierarchy to their exact code entities (`core_module`, `init_runtime`, `_internal/__init__.py`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Initialization["Package Import & Initialization"]
        ExtensionModule["Compiled Extension Module"]
        TypeDefinitions["Python Type Stubs"]
    end

    subgraph "Code Entity Space [python/cocoindex/ & rust/py/]"
        InitPy["python/cocoindex/_internal/__init__.py"] -->|"calls _core.init_runtime()"| InitRuntime["rust/py/src/runtime.rs:init_runtime"]
        CoreModule["rust/py/src/lib.rs:core_module"] -->|"registers #[pyfunction] & #[pyclass]"| Cdylib["_internal/core.abi3.so/pyd"]
        TypeStubs["python/cocoindex/_internal/core.pyi"] -->|"provides typing for"| Cdylib
    end

    Initialization -.-> InitPy
    ExtensionModule -.-> CoreModule
    TypeDefinitions -.-> TypeStubs
```

Sources: `python/cocoindex/_internal/__init__.py:22-30](), [rust/py/src/lib.rs:26-28](), [rust/py/src/runtime.rs:46-55]()

### Runtime Initialization

When the `cocoindex` Python package is imported, `python/cocoindex/_internal/__init__.py` invokes `_core.init_runtime` [python/cocoindex/_internal/__init__.py:22-30](). This registers global callback handlers, exception converters, serialization utilities, and target state codecs into a thread-safe `OnceLock` named `PY_OBJECTS` located in `rust/py/src/runtime.rs` [rust/py/src/runtime.rs:44-73]().

Sources: `python/cocoindex/_internal/__init__.py:22-30](), [rust/py/src/runtime.rs:44-73]()

---

## Async Runtime Integration and Bridging

CocoIndex bridges Python's `asyncio` execution model with Rust's multi-threaded `tokio` runtime using `pyo3-async-runtimes` and custom callback wrappers (`PyCallback`).

### Dual-Runtime Bridge & Task Execution

The following diagram illustrates how asynchronous operations cross the FFI boundary, associating natural language tasks with their implementation functions in `rust/py/src/runtime.rs`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AsyncAwait["Python Awaitable Coroutine"]
        EventLoopBridge["Event Loop Task Locals"]
        BlockingBridge["Blocking Threadpool Execution"]
    end

    subgraph "Code Entity Space [rust/py/src/runtime.rs]"
        PyAsyncCtx["PyAsyncContext(Arc<TaskLocals>)"] -->|"captures context"| FromPyFuture["cocoindex_py_utils::from_py_future()"]
        PyCallback["PyCallback::call()"] -->|"Sync branch"| SpawnBlocking["tokio::runtime::Runtime::spawn_blocking()"]
        PyCallback -->|"Async branch"| PythonAttach["Python::attach() & from_py_future()"]
        InitRuntime["runtime::init_runtime()"] -->|"initializes with"| TokioRuntime["cocoindex_core::engine::runtime::get_runtime()"]
    end

    AsyncAwait -.-> PyAsyncCtx
    EventLoopBridge -.-> PyAsyncCtx
    BlockingBridge -.-> SpawnBlocking
```

Sources: `rust/py/src/runtime.rs:101-171](), [rust/py/src/runtime.rs:46-73]()

### Global Runtime Management & Cancellation

- **Initialization**: `init_runtime` links `tokio` with `pyo3_async_runtimes::tokio::init_with_runtime` [rust/py/src/runtime.rs:57-61]().
- **Shutdown**: `shutdown_tokio_runtime` invokes `shutdown_runtime()` to terminate background worker threads [rust/py/src/runtime.rs:75-78]().
- **Global Cancellation**: `py_cancel_all` and `py_reset_global_cancellation` expose global cancellation tokens across the FFI to cleanly abort in-flight pipelines [rust/py/src/runtime.rs:80-94]().

Sources: `rust/py/src/runtime.rs:57-94]()

---

## Build System: Maturin and ABI3

CocoIndex uses `maturin` as its build and packaging backend, targeting the stable Python ABI (`abi3`) to ensure compatibility across minor Python versions without requiring recompilation.

### Build Configuration and Workspace Layout

The workspace centralizes Rust package dependencies in `Cargo.toml` while distributing functionality across specialized crates.

| Crate Path | Role / Description | Key Dependencies / Features |
| :--- | :--- | :--- |
| `rust/py` | FFI bindings crate compiling to `cdylib` | `pyo3 = "0.29.0"`, `pyo3-async-runtimes` [Cargo.toml:44-45](), [rust/py/src/lib.rs:26-28]() |
| `rust/py_utils` | Shared FFI utilities, error converters | `anyhow`, error handling bridges [Cargo.toml:6](), [rust/py/src/lib.rs:32]() |
| `rust/core` | Core engine, state store, and execution logic | `heed` (LMDB), `tokio`, `serde` [rust/core/Cargo.toml:8-30]() |
| `Cargo.toml` | Workspace root defining shared profiles and versions | Edition `2024`, lto, strip symbols [Cargo.toml:1-80]() |

Sources: `Cargo.toml:1-82](), [rust/core/Cargo.toml:8-30](), [rust/py/src/lib.rs:26-32]()

### ABI3 Stable Interface

By enabling the `abi3` feature (targeting Python 3.11+), the compiled module can be loaded by any compliant interpreter version. Type stubs in `python/cocoindex/_internal/core.pyi` provide full IDE and static type-checking support for all exposed classes (e.g. `PyComponentProcessorContext`, `StablePath`, `Fingerprint`) [python/cocoindex/_internal/core.pyi:1-198]().

Sources: `python/cocoindex/_internal/core.pyi:1-198]()

---

## Data Marshalling and State Management Across FFI

Passing objects between Python and Rust relies on zero-copy primitives where possible, and specialized serialization wrappers when crossing execution boundaries.

### PyStoredValue and Lazy Deserialization

`PyStoredValue` (`rust/py/src/value.rs`) manages values that can exist either as un-serialized Python objects or persisted byte arrays. 
- **`get(deserialize_fn)`**: Decodes serialized bytes on demand using a provided Python deserializer function, caching the resulting object [python/cocoindex/_internal/core.pyi:138-140]().
- **State Storage**: Methods like `ComponentProcessorContext.use_state()` and `update_user_state()` accept Python objects and defer serialization until commit time to avoid redundant round-trips [rust/py/src/context.rs:127-148]().

Sources: `python/cocoindex/_internal/core.pyi:138-140](), [rust/py/src/context.rs:127-148]()

---

## Live Component Integration

Live components and long-running operators leverage the FFI layer to register asynchronous loops and handle state persistence from Python into the Rust engine's LMDB backend.

- **`PyLiveComponentController`**: Manages controller state and background coroutines (`mount_live_async`) [rust/py/src/lib.rs:67-68]().
- **Error Propagation**: `build_on_error` wraps Python coroutine exceptions using `cerror_to_pyerr` so that Python-originated failures maintain their type and traceback across the FFI boundary [rust/py/src/runtime.rs:173-195]().

Sources: `rust/py/src/lib.rs:67-68](), [rust/py/src/runtime.rs:173-195]()

---

