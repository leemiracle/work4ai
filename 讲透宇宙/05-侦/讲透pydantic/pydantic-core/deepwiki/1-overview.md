<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-core · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [README.md](README.md)
- [build.rs](build.rs)
- [pyproject.toml](pyproject.toml)
- [src/lib.rs](src/lib.rs)
- [uv.lock](uv.lock)

</details>



**pydantic-core** is a high-performance validation and serialization library written in Rust that provides the core functionality for Pydantic v2+. It implements a schema-based validation system that processes Python objects, JSON, and string inputs through compiled validators, producing validated output or detailed error information. The library exposes both a Python API for schema definition and a compiled Rust extension module for performance-critical operations.

This page provides a high-level overview of pydantic-core's architecture, components, and build system. For detailed information about specific subsystems, see: [Architecture](#2), [Schema System](#3), [Validators](#5), [Serialization](#7), [Error Handling](#6), and [Development](#8).

## Project Structure

pydantic-core is a hybrid Rust/Python package distributed as a Python library with compiled Rust components:

```mermaid
graph TB
    subgraph "Repository Root"
        CARGO["Cargo.toml<br/>Rust package manifest"]
        PYPROJECT["pyproject.toml<br/>Python package metadata<br/>maturin backend"]
        MAKEFILE["Makefile<br/>Development targets"]
        BUILD_RS["build.rs<br/>Compile-time config"]
    end
    
    subgraph "Python Source (python/pydantic_core/)"
        INIT["__init__.py<br/>Public API exports"]
        CORE_SCHEMA["core_schema.py<br/>Schema DSL functions"]
        STUBS["_pydantic_core.pyi<br/>Type stubs for Rust"]
    end
    
    subgraph "Rust Source (src/)"
        LIB_RS["lib.rs<br/>Module root<br/>_pydantic_core PyModule"]
        VALIDATORS_MOD["validators/mod.rs<br/>SchemaValidator"]
        SERIALIZERS_MOD["serializers/mod.rs<br/>SchemaSerializer"]
        INPUT_MOD["input/mod.rs<br/>Input trait"]
        ERRORS_MOD["errors/mod.rs<br/>ValidationError"]
    end
    
    subgraph "Build Artifacts"
        SO["_pydantic_core.so/.pyd<br/>Compiled extension"]
        WHEEL["pydantic_core-*.whl<br/>Distribution wheel"]
    end
    
    CARGO --> LIB_RS
    PYPROJECT --> INIT
    BUILD_RS --> LIB_RS
    
    LIB_RS --> VALIDATORS_MOD
    LIB_RS --> SERIALIZERS_MOD
    LIB_RS --> INPUT_MOD
    LIB_RS --> ERRORS_MOD
    
    VALIDATORS_MOD --> SO
    SERIALIZERS_MOD --> SO
    STUBS -.type hints.-> SO
    INIT -.imports.-> SO
    CORE_SCHEMA --> INIT
    
    SO --> WHEEL
    INIT --> WHEEL
    CORE_SCHEMA --> WHEEL
    
    style SO fill:#f0f0f0
    style WHEEL fill:#e0e0e0
```

**Sources:** [Cargo.toml:1-107](), [pyproject.toml:1-172](), [src/lib.rs:1-132](), [python/pydantic_core/]()

## Core Components

The library consists of three primary user-facing classes exposed from the `_pydantic_core` Rust module:

| Component | Rust Implementation | Purpose |
|-----------|-------------------|---------|
| `SchemaValidator` | [src/validators/mod.rs]() | Validates input against a compiled schema, returns validated output or `ValidationError` |
| `SchemaSerializer` | [src/serializers/mod.rs]() | Serializes data according to a schema to Python objects or JSON |
| `ValidationError` | [src/errors/mod.rs]() | Python exception containing structured error information |

Supporting modules provide the implementation:

```mermaid
graph LR
    subgraph "Public API"
        SV["SchemaValidator"]
        SS["SchemaSerializer"]
        VE["ValidationError"]
    end
    
    subgraph "Core Abstractions"
        INPUT["Input trait<br/>input/mod.rs"]
        COMBINED_VAL["CombinedValidator enum<br/>validators/mod.rs"]
        COMBINED_SER["CombinedSerializer enum<br/>serializers/mod.rs"]
        VALERROR["ValError<br/>errors/mod.rs"]
    end
    
    subgraph "Schema Processing"
        BUILD_TOOLS["BuildValidator trait<br/>build_tools/mod.rs"]
        DEFINITIONS["Definitions<br/>DefinitionsBuilder<br/>definitions/mod.rs"]
        CORE_SCHEMA_PY["core_schema.py<br/>Schema DSL"]
    end
    
    CORE_SCHEMA_PY --> SV
    SV --> BUILD_TOOLS
    BUILD_TOOLS --> COMBINED_VAL
    BUILD_TOOLS --> DEFINITIONS
    COMBINED_VAL --> INPUT
    
    CORE_SCHEMA_PY --> SS
    SS --> COMBINED_SER
    
    COMBINED_VAL --> VALERROR
    VALERROR --> VE
    
    style INPUT fill:#f0f0f0
    style COMBINED_VAL fill:#f0f0f0
    style BUILD_TOOLS fill:#f0f0f0
```

**Sources:** [src/lib.rs:35-42](), [src/validators/mod.rs](), [src/serializers/mod.rs](), [src/input/mod.rs](), [src/errors/mod.rs]()

## Architecture Layers

pydantic-core implements a three-layer architecture that separates schema definition, core logic, and distribution:

### Python API Layer

The Python API layer provides user-facing schema definition functions in `core_schema.py`:

```python
# Schema construction (examples from python/pydantic_core/core_schema.py)
int_schema()          # Integer validation
model_schema()        # Pydantic model
union_schema()        # Union type
typed_dict_schema()   # TypedDict structure
```

These functions return `CoreSchema` TypedDict structures with a `'type'` discriminator field that are passed to `SchemaValidator.__new__()` for compilation.

**Sources:** [python/pydantic_core/core_schema.py]()

### Rust Core Layer

The Rust layer implements validation and serialization engines in high-performance compiled code:

- **Validation Engine:** Recursive descent through `CombinedValidator` enum using `enum_dispatch` pattern
- **Serialization Engine:** Type inference via `ObType` enum and schema-based serializers
- **Input System:** `Input` trait unifies Python objects, JSON, and strings
- **Error System:** Structured error collection with 80+ `ErrorType` variants

The entry point is `_pydantic_core` module defined in [src/lib.rs:109-131]().

**Sources:** [src/lib.rs:1-132](), [src/validators/mod.rs](), [src/serializers/mod.rs]()

### Build and Distribution Layer

pydantic-core uses **maturin** as the PEP 517 build backend to integrate Rust and Python:

```mermaid
graph TB
    subgraph "Build Configuration"
        CARGO_TOML["Cargo.toml<br/>dependencies:<br/>pyo3, jiter, serde<br/>enum_dispatch, smallvec"]
        PYPROJECT_TOML["pyproject.toml<br/>build-backend: maturin<br/>python-source: python<br/>module-name: _pydantic_core"]
    end
    
    subgraph "Build Tools"
        UV["uv<br/>Python dependency manager"]
        MATURIN["maturin<br/>Rust/Python build<br/>PEP 517 backend"]
        CARGO["cargo<br/>Rust compiler"]
    end
    
    subgraph "Build Variants"
        DEV["make build-dev<br/>Fast iteration"]
        PROD["make build-prod<br/>--release optimization"]
        PGO["make build-pgo<br/>Profile-guided opt"]
        WASM["make build-wasm<br/>Emscripten target"]
    end
    
    subgraph "Artifacts"
        SO_FILE["_pydantic_core.so<br/>Linux/macOS"]
        PYD_FILE["_pydantic_core.pyd<br/>Windows"]
        WHEEL_FILE["pydantic_core-*.whl<br/>Platform wheel"]
    end
    
    CARGO_TOML --> CARGO
    PYPROJECT_TOML --> MATURIN
    UV --> MATURIN
    CARGO --> MATURIN
    
    MATURIN --> DEV
    MATURIN --> PROD
    MATURIN --> PGO
    MATURIN --> WASM
    
    DEV --> SO_FILE
    PROD --> SO_FILE
    DEV --> PYD_FILE
    
    SO_FILE --> WHEEL_FILE
    PYD_FILE --> WHEEL_FILE
    
    style MATURIN fill:#f0f0f0
    style SO_FILE fill:#e0e0e0
```

**Sources:** [Cargo.toml:1-107](), [pyproject.toml:1-172](), [Makefile:35-65]()

## Key Dependencies

pydantic-core relies on carefully selected Rust crates for performance and interoperability:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `pyo3` | 0.26 | Rust-Python bindings, FFI layer |
| `jiter` | 0.11.1 | Fast JSON parsing with Python integration |
| `serde` | 1.0.219 | Serialization framework for JSON output |
| `enum_dispatch` | 0.3.13 | Zero-cost enum method dispatch |
| `speedate` | 0.17.0 | Date/time parsing |
| `smallvec` | 1.15.1 | Stack-allocated vectors for small collections |
| `ahash` | 0.8.12 | Fast hashing for hash maps |
| `regex` | 1.12.2 | Regular expression validation |

**Sources:** [Cargo.toml:27-49](), [Cargo.lock:433-457]()

## Data Flow Overview

The typical validation flow from user input to validated output:

```mermaid
graph LR
    subgraph "Input Sources"
        PY_OBJ["Python object<br/>Bound&lt;PyAny&gt;"]
        JSON_STR["JSON string/bytes"]
        URL_STR["URL query string"]
    end
    
    subgraph "Entry Points"
        VP["SchemaValidator<br/>.validate_python"]
        VJ["SchemaValidator<br/>.validate_json"]
        VS["SchemaValidator<br/>.validate_strings"]
    end
    
    subgraph "Input Layer"
        INPUT_TRAIT["Input trait<br/>input/mod.rs"]
        VALMATCH["ValidationMatch&lt;T&gt;<br/>Exactness enum"]
    end
    
    subgraph "Validation Core"
        COMBINED["CombinedValidator<br/>Recursive descent"]
        VSTATE["ValidationState<br/>Context management"]
    end
    
    subgraph "Output"
        SUCCESS["Py&lt;PyAny&gt;<br/>Validated output"]
        VALERR["ValidationError<br/>Python exception"]
    end
    
    PY_OBJ --> VP
    JSON_STR --> VJ
    URL_STR --> VS
    
    VP --> INPUT_TRAIT
    VJ --> INPUT_TRAIT
    VS --> INPUT_TRAIT
    
    INPUT_TRAIT --> VALMATCH
    VALMATCH --> COMBINED
    VSTATE --> COMBINED
    
    COMBINED -->|Success| SUCCESS
    COMBINED -->|Failure| VALERR
    
    style INPUT_TRAIT fill:#f0f0f0
    style COMBINED fill:#f0f0f0
```

**Sources:** [src/validators/mod.rs](), [src/input/mod.rs](), [src/errors/mod.rs]()

## Build Targets

The `Makefile` provides standard development targets:

| Target | Command | Purpose |
|--------|---------|---------|
| `build-dev` | `maturin develop --uv` | Fast development build, unoptimized |
| `build-prod` | `maturin develop --uv --release` | Production build with full optimization |
| `build-pgo` | Two-phase compilation | Profile-guided optimization using benchmarks |
| `build-coverage` | `RUSTFLAGS='-C instrument-coverage'` | Instrumented build for coverage analysis |
| `build-wasm` | `--target wasm32-unknown-emscripten` | WebAssembly build for Pyodide |
| `test` | `uv run pytest` | Run Python test suite |
| `lint` | `ruff`, `clippy`, `fmt` | Code quality checks |

**Sources:** [Makefile:35-70]()

## Performance Optimizations

pydantic-core implements several performance optimizations:

1. **Rust Compilation**: Core validation logic in Rust provides 5-50x speedup over pure Python
2. **`enum_dispatch`**: Zero-cost abstraction for polymorphic validator dispatch via [src/validators/mod.rs]()
3. **`jiter` JSON Parser**: Custom JSON parser optimized for Python object creation
4. **Profile-Guided Optimization (PGO)**: Two-phase compilation using benchmark profiles ([Makefile:56-64]())
5. **`smallvec`**: Stack-allocated vectors avoid heap allocation for small collections
6. **`ahash`**: Fast non-cryptographic hashing for internal hash maps

**Sources:** [Cargo.toml:27-49](), [Makefile:56-64]()

## Distribution

pydantic-core is distributed via PyPI with binary wheels for multiple platforms:

- **Python Versions**: 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 (CPython), PyPy 3.10-3.11, GraalPy 3.11-3.12
- **Operating Systems**: Linux (manylinux/musllinux), macOS, Windows
- **Architectures**: x86_64, aarch64, i686, armv7, ppc64le, s390x
- **Special Builds**: WASM wheels for Pyodide (browser environments)

The package metadata is defined in [pyproject.toml:5-42]() with `maturin` configured in [pyproject.toml:96-99]().

**Sources:** [pyproject.toml:1-172](), [.github/workflows/]()

## Module Exports

The `_pydantic_core` extension module exports the following public API:

```python
# From src/lib.rs:114-120
from _pydantic_core import (
    SchemaValidator,          # Main validation class
    SchemaSerializer,         # Main serialization class
    ValidationError,          # Exception type
    SchemaError,              # Schema compilation error
    PydanticCustomError,      # Custom error constructor
    PydanticKnownError,       # Known error type
    PydanticOmit,             # Omit field marker
    PydanticUseDefault,       # Use default marker
    PydanticUndefined,        # Undefined sentinel
    to_json,                  # Standalone JSON serializer
    to_jsonable_python,       # JSON-compatible Python
    from_json,                # JSON parser
    # ... other utilities
)
```

The Python wrapper in `python/pydantic_core/__init__.py` re-exports these and adds the `core_schema` module.

**Sources:** [src/lib.rs:114-120](), [python/pydantic_core/__init__.py]()

## Version Information

The package version is synchronized between Rust and Python:

- **Rust Version**: Defined in [Cargo.toml:3]() as `version = "2.41.5"`
- **Python Version**: Dynamically extracted from `Cargo.toml` by `maturin`
- **Version Conversion**: Alpha/beta suffixes converted from Rust format (`-alpha`) to Python format (`a`) in [src/lib.rs:71-82]()

Build metadata is exposed via `build_info()` and `build_profile` module attributes ([src/lib.rs:98-107](), [src/lib.rs:125-126]()).

**Sources:** [Cargo.toml:1-4](), [src/lib.rs:71-107](), [pyproject.toml:5-7]()

---

