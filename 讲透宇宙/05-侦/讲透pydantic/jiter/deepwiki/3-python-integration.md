<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/jiter · page 3 Python Integration · fetched 2026-11-25 -->

# Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter-python/pyproject.toml](crates/jiter-python/pyproject.toml)
- [crates/jiter/src/python.rs](crates/jiter/src/python.rs)

</details>



This page provides an overview of how jiter integrates with Python through pyo3 bindings and the `jiter-python` package. It covers the architecture, key components, and configuration system that enables high-performance JSON parsing from Python applications.

For details about the `jiter-python` crate configuration and build setup, see [Python Package](#3.1). For the Python API surface including `jiter.from_json`, see [Python API](#3.2). For Python-specific performance optimizations, see [Performance Optimizations](#3.3). For information on testing the Python integration, see [Python Testing](#3.4).

## Integration Architecture

The Python integration is built on a two-layer architecture where the core Rust parsing logic is exposed to Python through pyo3 FFI bindings. The integration uses compile-time generics to optimize for different configuration combinations while maintaining a simple Python API.

### Python Integration Flow

The following diagram illustrates how Python configuration parameters are mapped to the Rust `PythonParse` struct and eventually to specific generic parser implementations.

```mermaid
graph TD
    subgraph "Python Layer"
        PyApp["Python Application"] --> JiterPy["jiter.from_json()"]
        JiterPy --> PyConfig["Configuration Parameters"]
    end
    
    subgraph "Configuration Options"
        PyConfig --> CacheMode["cache_mode"]
        PyConfig --> FloatMode["float_mode"] 
        PyConfig --> PartialMode["partial_mode"]
        PyConfig --> DupeKeys["catch_duplicate_keys"]
        PyConfig --> InfNan["allow_inf_nan"]
    end
    
    subgraph "Rust Integration Layer"
        CacheMode --> PythonParse["PythonParse struct"]
        FloatMode --> PythonParse
        PartialMode --> PythonParse
        DupeKeys --> PythonParse
        InfNan --> PythonParse
    end
    
    subgraph "Generic Parser Selection"
        PythonParse --> ParserSelection["python_parse() method"]
        ParserSelection --> CacheTypes["StringCache types"]
        ParserSelection --> KeyTypes["KeyCheck types"]
        ParserSelection --> NumTypes["ParseNumber types"]
    end
    
    subgraph "pyo3 FFI Layer"
        CacheTypes --> PyO3["pyo3 Python Objects"]
        KeyTypes --> PyO3
        NumTypes --> PyO3
        PyO3 --> PyResult["PyObject Result"]
    end
    
    subgraph "Core Parser"
        PyO3 --> CoreParser["jiter::Parser"]
        CoreParser --> JsonData["JSON Bytes"]
    end
```

Sources: [crates/jiter/src/python.rs:19-77]()

### Code Entity Mapping

This diagram bridges the high-level configuration types to the specific Rust structs and Python types used during the parsing process.

```mermaid
graph LR
    subgraph "Python Configuration"
        PythonParse["PythonParse"] --> CacheMode["cache_mode: StringCacheMode"]
        PythonParse --> FloatMode["float_mode: FloatMode"]
        PythonParse --> PartialMode["partial_mode: PartialMode"]
        PythonParse --> CatchDupe["catch_duplicate_keys: bool"]
        PythonParse --> AllowInf["allow_inf_nan: bool"]
    end
    
    subgraph "Generic Type Parameters"
        StringCacheAll["StringCacheAll"] --> StringCache["StringCache"]
        StringCacheKeys["StringCacheKeys"] --> StringCache
        StringNoCache["StringNoCache"] --> StringCache
        
        DuplicateKeyCheck["DuplicateKeyCheck"] --> KeyCheck["KeyCheck"]
        NoopKeyCheck["NoopKeyCheck"] --> KeyCheck
        
        ParseNumberLossy["ParseNumberLossy"] --> ParseNumber["ParseNumber"]
        ParseNumberDecimal["ParseNumberDecimal"] --> ParseNumber
        ParseNumberLossless["ParseNumberLossless"] --> ParseNumber
    end
    
    subgraph "Core Parser Components"
        PythonParser["PythonParser<StringCache, KeyCheck, ParseNumber>"]
        Parser["Parser"]
        Tape["Tape"]
        
        PythonParser --> Parser
        PythonParser --> Tape
    end
    
    subgraph "Python Objects"
        PyObject["Bound<PyAny>"]
        PyDict["PyDict"]
        PyList["PyList"] 
        PyString["PyString"]
        PyBool["PyBool"]
        LosslessFloat["LosslessFloat"]
    end
    
    StringCache --> PyString
    KeyCheck --> PyDict
    ParseNumber --> PyObject
```

Sources: [crates/jiter/src/python.rs:84-96](), [crates/jiter/src/python.rs:123-171]()

## Core Components

### PythonParse Configuration

The `PythonParse` struct serves as the main configuration interface, containing all parsing options that can be set from Python. It determines which generic implementation of the `PythonParser` will be executed:

| Field | Type | Purpose |
|-------|------|---------|
| `allow_inf_nan` | `bool` | Whether to allow `Infinity` and `NaN` values [crates/jiter/src/python.rs:23-23]() |
| `cache_mode` | `StringCacheMode` | String caching strategy (`All`, `Keys`, `None`) [crates/jiter/src/python.rs:25-25]() |
| `partial_mode` | `PartialMode` | Handling of incomplete JSON (`Off`, `On`, `TrailingStrings`) [crates/jiter/src/python.rs:27-27]() |
| `catch_duplicate_keys` | `bool` | Whether to detect duplicate object keys [crates/jiter/src/python.rs:29-29]() |
| `float_mode` | `FloatMode` | Float representation (`Float`, `Decimal`, `LosslessFloat`) [crates/jiter/src/python.rs:32-32]() |

The configuration drives compile-time optimization through macro-based generic selection in the `python_parse` method [crates/jiter/src/python.rs:47-76]().

### Generic Parser Architecture

The system uses a three-dimensional generic type system to optimize parsing performance by avoiding runtime branching on configuration flags:

1. **String Caching**: `StringCacheAll`, `StringCacheKeys`, `StringNoCache` [crates/jiter/src/python.rs:71-75]()
2. **Key Validation**: `DuplicateKeyCheck`, `NoopKeyCheck` [crates/jiter/src/python.rs:60-67]()
3. **Number Parsing**: `ParseNumberLossy`, `ParseNumberDecimal`, `ParseNumberLossless` [crates/jiter/src/python.rs:60-67]()

This architecture allows the Rust compiler to generate optimized machine code for each specific combination of parsing requirements.

Sources: [crates/jiter/src/python.rs:84-96](), [crates/jiter/src/python.rs:48-75]()

### Python Object Creation

The `PythonParser` creates Python objects directly through pyo3 FFI calls:

- **Direct PyDict/PyList operations**: Uses `PyDict::new(py)` [crates/jiter/src/python.rs:162-162]() and `PyList::new(py, vec)` [crates/jiter/src/python.rs:157-157]().
- **SmallVec buffering**: Arrays use `SmallVec<[Bound<'_, PyAny>; 8]>` to minimize heap allocations during collection of elements [crates/jiter/src/python.rs:150-150]().
- **Value Dispatch**: The `py_take_value` method maps JSON tokens (like `Null`, `True`, `False`, `String`) to their Python equivalents [crates/jiter/src/python.rs:123-172]().

## Error Handling

Python integration includes mapping from Rust `JsonResult` to Python exceptions. The `map_json_error` function converts a `JsonError` into a Python `PyValueError` with a descriptive message including the position in the source JSON [crates/jiter/src/python.rs:79-82]().

Sources: [crates/jiter/src/python.rs:79-82](), [crates/jiter/src/python.rs:158-158]()

## Package Structure

The Python integration is delivered through the `jiter-python` crate, configured via `pyproject.toml` to use `maturin` as the build backend [crates/jiter-python/pyproject.toml:1-3](). It targets Python >= 3.9 and supports both CPython and GraalPy [crates/jiter-python/pyproject.toml:8-27]().

Sources: [crates/jiter-python/pyproject.toml:1-45]()

---

