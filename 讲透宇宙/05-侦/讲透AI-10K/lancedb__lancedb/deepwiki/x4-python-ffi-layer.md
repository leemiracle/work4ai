<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · extra page Python FFI Layer · fetched 2026-11-19 -->

# Python FFI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/src/arrow.rs](python/src/arrow.rs)
- [python/src/error.rs](python/src/error.rs)
- [python/src/header.rs](python/src/header.rs)
- [python/src/lib.rs](python/src/lib.rs)
- [python/src/permutation.rs](python/src/permutation.rs)
- [python/src/util.rs](python/src/util.rs)

</details>



## Purpose and Scope

This page documents the Foreign Function Interface (FFI) layer that connects Python code to the Rust core implementation of LanceDB. The FFI layer uses PyO3 to expose Rust functionality as native Python objects, handles type conversions between Python and Rust, and enables zero-copy data transfer through Apache Arrow's C FFI.

The FFI layer is implemented primarily in the `python/` directory as the `lancedb-python` crate, which compiles into the `_lancedb` extension module.

## PyO3 Framework and Build Configuration

The Python FFI layer is built using PyO3, a Rust framework for creating Python extensions. PyO3 provides proc macros for exposing Rust types and functions to Python, automatic type conversion, and error handling that maps Rust `Result` types to Python exceptions.

### Build Configuration

The Python bindings are compiled as a native extension module named `_lancedb` with the following key characteristics:

```toml
[lib]
name = "_lancedb"
crate-type = ["cdylib"]
```
[python/Cargo.toml:12-14]()

**ABI3 Compatibility**: The bindings target Python's stable ABI (ABI3) for Python 3.9+, allowing a single wheel to work across multiple Python versions:

```toml
pyo3 = { version = "0.23", features = ["extension-module", "abi3-py39"] }
```
[python/Cargo.toml:34]()

**Key Dependencies**:
- `pyo3` (0.23): Core FFI framework with extension module and ABI3 support. [python/Cargo.toml:34]()
- `pyo3-async-runtimes`: Bridges Rust's tokio runtime with Python's asyncio. [python/Cargo.toml:35-38]()
- `arrow` (53.0): Apache Arrow with PyArrow integration (`pyarrow` feature). [python/Cargo.toml:18]()
- `lancedb`: The Rust core implementation referenced via path. [python/Cargo.toml:24]()

### Build Process Flow

```mermaid
graph TB
    subgraph "Build_Time"
        CARGO["Cargo.toml<br/>Build Configuration"]
        PYO3_BUILD["pyo3-build-config<br/>Python ABI Detection"]
        RUSTC["Rust Compiler"]
        MATURIN["Maturin<br/>Build Tool"]
    end
    
    subgraph "Compilation_Artifacts"
        CDYLIB["cdylib<br/>_lancedb.so/.pyd"]
        WHEEL["Python Wheel<br/>.whl file"]
    end
    
    subgraph "Runtime"
        PYIMPORT["Python import _lancedb"]
        DLOPEN["dlopen()<br/>Load Native Module"]
        INIT["PyInit__lancedb<br/>Module Initialization"]
    end
    
    CARGO --> PYO3_BUILD
    PYO3_BUILD --> RUSTC
    RUSTC --> MATURIN
    MATURIN --> CDYLIB
    MATURIN --> WHEEL
    
    WHEEL --> PYIMPORT
    PYIMPORT --> DLOPEN
    DLOPEN --> INIT
```

The build uses `pyo3-build-config` at build time to detect the target Python ABI and generate appropriate bindings. The resulting `cdylib` (shared library) is packaged into a wheel by maturin.

Sources: [python/Cargo.toml:12-14](), [python/Cargo.toml:34-38]()

## Type Conversion Architecture

PyO3 provides bidirectional type conversion between Python and Rust through the `FromPyObject` and `IntoPy` traits. The FFI layer implements conversions for LanceDB-specific types and leverages the `arrow` crate for data structures.

### Type Conversion Diagram

```mermaid
graph LR
    subgraph "Python_Types"
        PY_NONE["None"]
        PY_STR["str"]
        PY_LIST["list"]
        PY_DICT["dict"]
        PY_ARROW["pyarrow.RecordBatch<br/>pyarrow.Schema"]
    end
    
    subgraph "FFI_Boundary"
        CONVERT["PyO3 Conversion<br/>FromPyObject/IntoPy"]
    end
    
    subgraph "Rust_Types"
        RUST_OPT["Option<T>"]
        RUST_STR["String"]
        RUST_VEC["Vec<T>"]
        RUST_MAP["HashMap<String, String>"]
        RUST_ARROW["arrow::RecordBatch"]
    end
    
    PY_NONE -->|"extract()"| CONVERT
    PY_STR -->|"extract()"| CONVERT
    PY_LIST -->|"extract()"| CONVERT
    PY_DICT -->|"extract()"| CONVERT
    PY_ARROW -->|"IntoPyArrow"| CONVERT
    
    CONVERT -->|"ToPyArrow"| PY_ARROW
    CONVERT --> RUST_OPT
    CONVERT --> RUST_STR
    CONVERT --> RUST_VEC
    CONVERT --> RUST_MAP
    CONVERT --> RUST_ARROW
```

### Arrow FFI Integration

The `RecordBatchStream` class in the Python FFI layer provides the bridge for streaming Arrow data. It wraps a Rust `SendableRecordBatchStream` and exposes it as an asynchronous iterator in Python.

**Key Components**:
- `RecordBatchStream`: A `#[pyclass]` that holds a `SchemaRef` and a `tokio::sync::Mutex` wrapping the Rust stream. [python/src/arrow.rs:18-22]()
- `__anext__`: Implements the Python async next protocol using `future_into_py`. It locks the inner Rust stream, awaits the next batch, and converts the resulting `RecordBatch` to a PyArrow object using `to_pyarrow(py)`. [python/src/arrow.rs:48-64]()

Sources: [python/src/arrow.rs:18-65](), [python/Cargo.toml:18]()

## Async Runtime Bridge

LanceDB's Rust core uses tokio for async operations, while Python uses asyncio. The `pyo3-async-runtimes` crate bridges these two runtimes.

### Async Integration Architecture

```mermaid
graph TB
    subgraph "Python_Asyncio_Runtime"
        ASYNC_CALL["await python_function()"]
        EVENT_LOOP["asyncio Event Loop"]
    end
    
    subgraph "FFI_Boundary"
        PYO3_FUTURE["crate::runtime::future_into_py"]
    end
    
    subgraph "Tokio_Runtime"
        TOKIO_SPAWN["tokio::spawn()"]
        RUST_ASYNC["async fn rust_function()"]
    end
    
    ASYNC_CALL --> EVENT_LOOP
    EVENT_LOOP --> PYO3_FUTURE
    PYO3_FUTURE --> TOKIO_SPAWN
    TOKIO_SPAWN --> RUST_ASYNC
    
    RUST_ASYNC -.->|"result"| PYO3_FUTURE
    PYO3_FUTURE -.->|"Python future"| EVENT_LOOP
```

### Implementation Patterns

The bridge is used extensively for operations like fetching the next batch from a stream or executing queries. For example, `RecordBatchStream::__anext__` uses `future_into_py` to return a Python-awaitable future that executes the Rust `next()` call on a tokio-managed stream. [python/src/arrow.rs:50-56]()

Sources: [python/Cargo.toml:35-38](), [python/src/arrow.rs:48-64]()

## Error Handling and Propagation

The `PythonErrorExt` trait is implemented to provide a consistent way to map `lancedb::error::Error` (Rust) to Python exceptions.

### Error Mapping Table

| Rust Error (`LanceError`) | Python Exception |
|---------------------------|------------------|
| `InvalidInput`, `InvalidTableName`, `TableNotFound`, `Schema`, `TableAlreadyExists` | `PyValueError` |
| `CreateDir` | `PyOSError` |
| `ObjectStore` | `PyIOError` |
| `NotSupported` | `PyNotImplementedError` |
| `Http`, `Retry` | Custom `HttpError` / `RetryError` from `lancedb.remote.errors` |
| `JobFailed`, `JobCancelled` | Custom `JobFailedError` / `JobCancelledError` from `lancedb.exceptions` |
| Default / Other | `PyRuntimeError` |

[python/src/error.rs:24-118]()

### Remote Error Handling
For remote connections, errors are imported from `lancedb.remote.errors` and instantiated with metadata like `request_id` and `status_code`. [python/src/error.rs:39-52]() If a source error exists, it is attached to the Python exception's `__cause__` attribute using the `http_from_rust_error` helper. [python/src/error.rs:54-64]()

Sources: [python/src/error.rs:1-154]()

## Module Structure and Exports

The `_lancedb` module acts as the entry point for the Python extension. It initializes logging via `env_logger` and registers all native classes and functions. [python/src/lib.rs:41-45]()

### Code-to-Entity Mapping: Module Exports

```mermaid
classDiagram
    class _lancedb {
        <<module>>
        +connect()
        +connect_namespace()
        +validate_table_name()
        +expr_col()
    }
    class Connection {
        <<pyclass>>
    }
    class Table {
        <<pyclass>>
    }
    class RecordBatchStream {
        <<pyclass>>
    }
    class Query {
        <<pyclass>>
    }
    class PyExpr {
        <<pyclass>>
    }
    class AsyncPermutationBuilder {
        <<pyclass>>
    }

    _lancedb ..> Connection : adds class
    _lancedb ..> Table : adds class
    _lancedb ..> RecordBatchStream : adds class
    _lancedb ..> PyExpr : adds class
    _lancedb ..> AsyncPermutationBuilder : adds class
```

### Key Native Classes
- **`Connection`**: Manages the lifecycle of a database connection. [python/src/lib.rs:46]()
- **`Table`**: Represents a LanceDB table and its operations. [python/src/lib.rs:48]()
- **`RecordBatchStream`**: Handles streaming results from queries. [python/src/lib.rs:59]()
- **`PyExpr`**: Represents expressions for filtering and projection. [python/src/lib.rs:73]()
- **`AsyncPermutationBuilder`**: Builder for data permutation and splitting. [python/src/lib.rs:71]()

Sources: [python/src/lib.rs:41-95]()

## Utility and Helper Layers

### Builder Wrapper
Rust's builder pattern (which often consumes `self`) is adapted for Python using `BuilderWrapper<T>`. It uses a `Mutex<Option<T>>` to store the builder and provides a `consume` method that ensures a builder is only used once, raising a `PyRuntimeError` otherwise. [python/src/util.rs:22-43]()

### Header Provider
To support dynamic authentication headers in remote connections, `PyHeaderProvider` wraps a Python object that implements a `get_headers` method. [python/src/header.rs:9-12]() It translates the Python dictionary returned by the provider into a Rust `HashMap<String, String>`. [python/src/header.rs:27-55]()

### Permutation and Splitting
The `permutation` module provides an interface for the `LancePermutationBuilder`. It allows Python users to configure data splits (random, hash-based, sequential, or calculated) and shuffling strategies before executing the build. [python/src/permutation.rs:81-217]()

Sources: [python/src/util.rs:13-43](), [python/src/header.rs:1-71](), [python/src/permutation.rs:41-217]()

## Build Artifacts and Versioning

The Python package versioning is managed via `.bumpversion.toml`, which synchronizes the version across `Cargo.toml` and other metadata files. The package version is also exposed directly in the `_lancedb` module via the `__version__` attribute, which is populated from the `CARGO_PKG_VERSION` environment variable at compile time. [python/src/lib.rs:93]()

Sources: [python/src/lib.rs:93]()

---

