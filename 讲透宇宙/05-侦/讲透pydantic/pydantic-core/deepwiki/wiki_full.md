# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pydantic_core/__init__.py](python/pydantic_core/__init__.py)
- [python/pydantic_core/_pydantic_core.pyi](python/pydantic_core/_pydantic_core.pyi)
- [python/pydantic_core/core_schema.py](python/pydantic_core/core_schema.py)
- [src/lib.rs](src/lib.rs)
- [src/serializers/config.rs](src/serializers/config.rs)
- [src/serializers/extra.rs](src/serializers/extra.rs)
- [src/serializers/infer.rs](src/serializers/infer.rs)
- [src/serializers/mod.rs](src/serializers/mod.rs)
- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/mod.rs](src/validators/mod.rs)

</details>



This document describes the high-level architecture of pydantic-core, organized into three distinct layers: the Python API layer, the Rust Core layer, and the Build & Distribution layer. Understanding this architecture is essential for working with the codebase. For details on specific validators and serializers, see [Validators](#5) and [Serialization](#7). For error handling specifics, see [Error Handling](#6).

## Three-Layer Architecture

Pydantic-core follows a three-layer architectural design that separates concerns between user-facing interfaces, high-performance core logic, and the build toolchain.

### Overall System Architecture

```mermaid
graph TB
    subgraph Python["Python API Layer"]
        PYINIT["__init__.py<br/>Public API Exports"]
        PYSTUBS["_pydantic_core.pyi<br/>Type Stubs"]
        CORESCHEMA["core_schema.py<br/>Schema Definition DSL"]
    end
    
    subgraph Rust["Rust Core (_pydantic_core)"]
        LIB["lib.rs<br/>Module Definition"]
        
        subgraph Validation["Validation Engine"]
            VALIDATORS["validators/mod.rs<br/>SchemaValidator<br/>CombinedValidator"]
            INPUT["input/mod.rs<br/>Input Trait"]
            STATE["validation_state.rs<br/>ValidationState"]
        end
        
        subgraph Serialization["Serialization Engine"]
            SERIALIZERS["serializers/mod.rs<br/>SchemaSerializer<br/>CombinedSerializer"]
            INFER["serializers/infer.rs<br/>Type Inference"]
        end
        
        subgraph Support["Support Systems"]
            ERRORS["errors/<br/>ValidationError<br/>ErrorType"]
            SCHEMA_BUILD["build_tools<br/>Schema Compilation"]
        end
    end
    
    subgraph Build["Build & Distribution"]
        MATURIN["maturin<br/>Hybrid Build System"]
        CARGO["Cargo<br/>Rust Build"]
        UV["uv<br/>Python Deps"]
    end
    
    CORESCHEMA --> LIB
    PYINIT --> LIB
    
    LIB --> VALIDATORS
    LIB --> SERIALIZERS
    LIB --> ERRORS
    
    VALIDATORS --> INPUT
    VALIDATORS --> STATE
    VALIDATORS --> ERRORS
    
    SERIALIZERS --> INFER
    SERIALIZERS --> ERRORS
    
    CARGO --> MATURIN
    UV --> MATURIN
    MATURIN --> PYINIT
```

Sources: [src/lib.rs:1-132](), [python/pydantic_core/__init__.py:1-172](), [python/pydantic_core/_pydantic_core.pyi:1-100](), [python/pydantic_core/core_schema.py:1-550](), [src/validators/mod.rs:1-130](), [src/serializers/mod.rs:1-60]()

### Python API Layer

The Python API layer provides the user-facing interface for schema definition and validation/serialization operations. It consists of:

| Component | File | Purpose |
|-----------|------|---------|
| `__init__.py` | [python/pydantic_core/__init__.py]() | Main module exports: `SchemaValidator`, `SchemaSerializer`, error classes |
| `_pydantic_core.pyi` | [python/pydantic_core/_pydantic_core.pyi]() | Type stubs for IDE support and type checking |
| `core_schema.py` | [python/pydantic_core/core_schema.py]() | DSL for defining schemas with 80+ schema types |

The `core_schema` module provides Python functions that construct schema dictionaries (TypedDict structures with 'type' discriminators):

```python
# Example schema construction
int_schema(ge=0, le=100)  # Returns IntSchema TypedDict
str_schema(pattern=r'^[A-Z]')  # Returns StringSchema TypedDict
```

Sources: [python/pydantic_core/__init__.py:1-172](), [python/pydantic_core/_pydantic_core.pyi:1-100](), [python/pydantic_core/core_schema.py:1-1000]()

### Rust Core Layer

The Rust Core layer implements the high-performance validation and serialization engines. Key modules:

| Module | File | Responsibility |
|--------|------|----------------|
| `lib.rs` | [src/lib.rs]() | Module definition, exposes `_pydantic_core` to Python via PyO3 |
| `validators/mod.rs` | [src/validators/mod.rs]() | `SchemaValidator`, `CombinedValidator` enum, validation dispatch |
| `serializers/mod.rs` | [src/serializers/mod.rs]() | `SchemaSerializer`, `CombinedSerializer`, serialization dispatch |
| `input/mod.rs` | [src/input/mod.rs]() | `Input` trait for unified handling of Python/JSON/string inputs |
| `errors/` | [src/errors/]() | Error types, `ValidationError`, error conversion |
| `definitions.rs` | [src/definitions.rs]() | `DefinitionsBuilder` for handling recursive/forward references |

The `CombinedValidator` enum at [src/validators/mod.rs:745-844]() uses `enum_dispatch` for zero-cost abstraction across 60+ validator types:

```rust
pub enum CombinedValidator {
    TypedDict(typed_dict::TypedDictValidator),
    Union(union::UnionValidator),
    Model(model::ModelValidator),
    Str(string::StrValidator),
    Int(int::IntValidator),
    // ... 50+ more variants
}
```

Sources: [src/lib.rs:1-132](), [src/validators/mod.rs:1-886](), [src/serializers/mod.rs:1-296](), [src/input/mod.rs](), [src/errors/]()

### Build & Distribution Layer

The build system bridges Rust and Python, producing binary wheels for multiple platforms:

| Tool | Purpose |
|------|---------|
| `maturin` | PEP 517 build backend that compiles Rust code and packages with Python |
| `cargo` | Rust's build system and package manager |
| `uv` | Fast Python package installer for managing Python dependencies |
| `PyO3` | Rust crate providing Python bindings |

Configuration files:
- [Cargo.toml](): Rust dependencies (pyo3, jiter, serde, etc.)
- [pyproject.toml](): Python metadata and maturin backend configuration
- [Makefile](): Build targets (dev, release, PGO, coverage, WASM)

The build produces:
- Binary wheels for multiple platforms (Linux/macOS/Windows, x86_64/aarch64/etc.)
- Source distributions (sdist)
- WASM wheels for browser environments (via Emscripten)

Sources: [Cargo.toml](), [pyproject.toml](), [Makefile](), [.github/workflows/]()

## Core Components and Their Interactions

The system is organized around several key components that interact to provide validation and serialization functionality.

### Component Overview

```mermaid
graph TB
    subgraph User["User Code"]
        USERCODE["User calls SchemaValidator<br/>or SchemaSerializer"]
    end
    
    subgraph PythonAPI["Python API"]
        SV["SchemaValidator<br/>[validators/mod.rs:108-168]"]
        SS["SchemaSerializer<br/>[serializers/mod.rs:38-76]"]
        CS["CoreSchema functions<br/>[core_schema.py]"]
    end
    
    subgraph Compilation["Schema Compilation"]
        BUILD["build_validator()<br/>[validators/mod.rs:543-549]"]
        DEFBUILDER["DefinitionsBuilder<br/>[definitions.rs]"]
        MATCH["validator_match! macro<br/>[validators/mod.rs:521-531]"]
    end
    
    subgraph Runtime["Runtime Execution"]
        CV["CombinedValidator enum<br/>[validators/mod.rs:745-844]"]
        CSER["CombinedSerializer enum<br/>[serializers/shared.rs]"]
        INPUT["Input trait<br/>[input/mod.rs]"]
        VSTATE["ValidationState<br/>[validators/validation_state.rs]"]
        SSTATE["SerializationState<br/>[serializers/extra.rs]"]
    end
    
    subgraph Errors["Error Handling"]
        VALERR["ValError enum<br/>[errors/mod.rs]"]
        PYERR["ValidationError<br/>[errors/validation_exception.rs]"]
    end
    
    USERCODE --> SV
    USERCODE --> SS
    CS --> SV
    CS --> SS
    
    SV --> BUILD
    BUILD --> MATCH
    MATCH --> DEFBUILDER
    DEFBUILDER --> CV
    
    SS --> CSER
    
    CV --> INPUT
    CV --> VSTATE
    CSER --> SSTATE
    
    CV --> VALERR
    VALERR --> PYERR
```

Sources: [src/validators/mod.rs:108-886](), [src/serializers/mod.rs:38-296](), [src/definitions.rs](), [src/input/mod.rs](), [src/validators/validation_state.rs](), [src/serializers/extra.rs](), [src/errors/mod.rs]()

### SchemaValidator and CombinedValidator

`SchemaValidator` is a Python class defined at [src/validators/mod.rs:108-168]() that wraps Rust validation logic:

```rust
#[pyclass]
pub struct SchemaValidator {
    validator: Arc<CombinedValidator>,
    definitions: Definitions<Arc<CombinedValidator>>,
    py_schema: Py<PyAny>,
    py_config: Option<Py<PyDict>>,
    title: Py<PyAny>,
    // ... configuration fields
}
```

During construction (`__new__`), it:
1. Calls `build_validator_base()` at [src/validators/mod.rs:535-541]()
2. Uses the `validator_match!` macro at [src/validators/mod.rs:521-531]() to dispatch based on schema type
3. Builds a tree of `CombinedValidator` instances via `BuildValidator` trait implementations
4. Resolves recursive references through `DefinitionsBuilder` at [src/definitions.rs]()

The `CombinedValidator` enum at [src/validators/mod.rs:745-844]() contains variants for all validator types:

| Validator Category | Example Variants |
|-------------------|------------------|
| Basic Types | `Int`, `Str`, `Bool`, `Float`, `Bytes` |
| Collections | `List`, `Dict`, `Set`, `Tuple`, `FrozenSet` |
| Structures | `TypedDict`, `Model`, `Dataclass`, `ModelFields` |
| Logic | `Union`, `TaggedUnion`, `Chain`, `Nullable` |
| Functions | `FunctionBefore`, `FunctionAfter`, `FunctionWrap`, `FunctionPlain` |

Sources: [src/validators/mod.rs:108-886](), [src/definitions.rs]()

### SchemaSerializer and CombinedSerializer

`SchemaSerializer` at [src/serializers/mod.rs:38-76]() provides schema-driven serialization:

```rust
#[pyclass]
pub struct SchemaSerializer {
    serializer: Arc<CombinedSerializer>,
    definitions: Definitions<Arc<CombinedSerializer>>,
    expected_json_size: AtomicUsize,
    config: SerializationConfig,
    // ... schema and config references
}
```

The `CombinedSerializer` enum supports:
- Schema-based serialization (via `SerSchema` definitions)
- Inference-based serialization (via `ObType` dispatch at [src/serializers/infer.rs:32-477]())

Both paths share `SerializationState` at [src/serializers/extra.rs:25-163]() for context management.

Sources: [src/serializers/mod.rs:38-198](), [src/serializers/infer.rs:32-477](), [src/serializers/extra.rs:25-163]()

### Input System

The `Input` trait at [src/input/mod.rs]() provides a unified interface for different input sources:

```rust
pub trait Input<'py>: Debug {
    fn as_loc_item(&self) -> LocItem;
    fn is_none(&self) -> bool;
    fn strict_str(&'py self) -> ValResult<ValidationMatch<EitherString<'py, str>>>;
    fn lax_str(&'py self) -> ValResult<ValidationMatch<EitherString<'py, str>>>;
    // ... many more type-checking methods
}
```

Implementations:
- `Bound<PyAny>` for Python objects
- `JsonValue` for parsed JSON data
- `StringMapping` for string inputs (URLs, query parameters)

The `ValidationMatch<T>` wrapper tracks exactness (`Exact`, `Strict`, `Lax`) for union disambiguation.

Sources: [src/input/mod.rs](), [src/validators/validation_state.rs:1-100]()

### Error System

Errors flow through several types:

1. `ValError` enum at [src/errors/value_exception.rs]() represents validation failures in Rust
2. `ValLineError` struct holds error details (type, location, input value)
3. `ErrorType` enum at [src/errors/types.rs]() defines 80+ error variants
4. `ValidationError` at [src/errors/validation_exception.rs]() is the Python exception class

Conversion happens via `from_val_error()` which transforms Rust errors into Python exceptions with rich detail.

Sources: [src/errors/value_exception.rs](), [src/errors/types.rs](), [src/errors/validation_exception.rs]()

## Data Flow Through the System

### Validation Pipeline

The complete validation pipeline from input to output:

```mermaid
graph LR
    subgraph Input["Input Sources"]
        PYOBJ["Python Objects<br/>Bound&lt;PyAny&gt;"]
        JSON["JSON Strings<br/>JsonValue"]
        STRINGS["URL/Query Strings<br/>StringMapping"]
    end
    
    subgraph Entry["Entry Points"]
        VALPYTHON["validate_python()<br/>[validators/mod.rs:172-204]"]
        VALJSON["validate_json()<br/>[validators/mod.rs:248-281]"]
        VALSTRINGS["validate_strings()<br/>[validators/mod.rs:285-319]"]
    end
    
    subgraph Processing["Validation Processing"]
        INPUT_TRAIT["Input Trait<br/>[input/mod.rs]"]
        VALIDATOR["Validator::validate()<br/>[validators/mod.rs:851-856]"]
        STATE["ValidationState<br/>[validators/validation_state.rs]"]
    end
    
    subgraph Output["Output"]
        SUCCESS["Validated Py&lt;PyAny&gt;"]
        VALERROR["ValError"]
        PYERROR["ValidationError<br/>Python Exception"]
    end
    
    PYOBJ --> VALPYTHON
    JSON --> VALJSON
    STRINGS --> VALSTRINGS
    
    VALPYTHON --> INPUT_TRAIT
    VALJSON --> INPUT_TRAIT
    VALSTRINGS --> INPUT_TRAIT
    
    INPUT_TRAIT --> VALIDATOR
    STATE --> VALIDATOR
    
    VALIDATOR -->|Success| SUCCESS
    VALIDATOR -->|Failure| VALERROR
    VALERROR --> PYERROR
```

Sources: [src/validators/mod.rs:172-495](), [src/input/mod.rs](), [src/validators/validation_state.rs](), [src/errors/mod.rs]()

### Schema Compilation Lifecycle

How schemas are transformed from Python definitions to executable validators:

```mermaid
graph TD
    subgraph Definition["Schema Definition (Python)"]
        USER["User Code"] --> FUNCS["core_schema functions<br/>[core_schema.py:267-1500]"]
        FUNCS --> SCHEMA_DICT["CoreSchema TypedDict<br/>Nested dictionaries<br/>with 'type' discriminator"]
    end
    
    subgraph Compilation["Schema Compilation (Rust)"]
        SCHEMA_DICT --> VALIDATOR_NEW["SchemaValidator.__new__<br/>[validators/mod.rs:133-168]"]
        VALIDATOR_NEW --> BUILD_BASE["build_validator_base()<br/>[validators/mod.rs:535-541]"]
        BUILD_BASE --> VALIDATOR_MATCH["validator_match! macro<br/>[validators/mod.rs:521-531]"]
        
        VALIDATOR_MATCH --> BUILDERS["BuildValidator impls<br/>One per schema type<br/>[validators/*/mod.rs]"]
        
        BUILDERS --> DEF_BUILDER["DefinitionsBuilder<br/>[definitions.rs]<br/>Handles recursive refs"]
        
        DEF_BUILDER --> COMBINED_TREE["CombinedValidator Tree<br/>[validators/mod.rs:745-844]<br/>Compiled schema graph"]
        
        COMBINED_TREE --> DEFINITIONS["Definitions Map<br/>Resolves references"]
    end
    
    subgraph Runtime["Runtime Execution"]
        SV["SchemaValidator Instance"]
        
        COMBINED_TREE --> SV
        DEFINITIONS --> SV
        
        SV --> VP["validate_python()"]
        SV --> VJ["validate_json()"]
        SV --> VS["validate_strings()"]
        SV --> VA["validate_assignment()"]
    end
```

The `BuildValidator` trait at [src/validators/mod.rs:497-507]() defines how each schema type is compiled:

```rust
pub trait BuildValidator: Sized {
    const EXPECTED_TYPE: &'static str;
    fn build(
        schema: &Bound<'_, PyDict>,
        config: Option<&Bound<'_, PyDict>>,
        definitions: &mut DefinitionsBuilder<Arc<CombinedValidator>>,
    ) -> PyResult<Arc<CombinedValidator>>;
}
```

Sources: [src/validators/mod.rs:133-665](), [src/definitions.rs](), [python/pydantic_core/core_schema.py:267-1500]()

### Serialization Pipeline

Two parallel serialization paths exist:

```mermaid
graph TB
    subgraph SchemaPath["Schema-Based Path"]
        SS["SchemaSerializer<br/>[serializers/mod.rs:40-76]"]
        SER_SCHEMA["SerSchema Types<br/>[core_schema.py:263-472]"]
        COMBINED_SER["CombinedSerializer<br/>[serializers/shared.rs]"]
        
        SS --> COMBINED_SER
        SER_SCHEMA --> COMBINED_SER
    end
    
    subgraph InferencePath["Inference-Based Path"]
        STANDALONE["Standalone Functions<br/>to_json()<br/>to_jsonable_python()<br/>[serializers/mod.rs:206-295]"]
        
        INFER_TO_PY["infer_to_python()<br/>[serializers/infer.rs:32-270]"]
        INFER_SER["infer_serialize()<br/>[serializers/infer.rs:294-477]"]
        
        STANDALONE --> INFER_TO_PY
        STANDALONE --> INFER_SER
    end
    
    subgraph TypeDispatch["Type Dispatch"]
        OBTYPE["ObType Enum<br/>[serializers/ob_type.rs]<br/>Int, Str, Dict, List<br/>Datetime, PydanticSerializable<br/>Unknown, etc."]
        
        LOOKUP["ObTypeLookup<br/>[serializers/ob_type.rs]<br/>Fast type detection"]
        
        INFER_TO_PY --> LOOKUP
        INFER_SER --> LOOKUP
        LOOKUP --> OBTYPE
    end
    
    subgraph Context["Serialization Context"]
        SER_STATE["SerializationState<br/>[serializers/extra.rs:25-163]<br/>• warnings<br/>• rec_guard<br/>• config<br/>• model<br/>• field_name"]
        
        EXTRA["Extra Constants<br/>[serializers/extra.rs:165-217]<br/>• mode Json/Python<br/>• by_alias<br/>• exclude_unset/defaults/none<br/>• round_trip<br/>• fallback<br/>• context"]
        
        SER_STATE --> EXTRA
    end
    
    subgraph Output["Output Formats"]
        TO_PY["to_python<br/>Python objects"]
        TO_JSON["to_json<br/>JSON bytes"]
        JSONABLE["to_jsonable_python<br/>JSON-compatible Python"]
    end
    
    SS --> TO_PY
    SS --> TO_JSON
    COMBINED_SER --> TO_PY
    COMBINED_SER --> TO_JSON
    
    STANDALONE --> TO_JSON
    STANDALONE --> JSONABLE
    
    SER_STATE --> INFER_TO_PY
    SER_STATE --> INFER_SER
    SER_STATE --> COMBINED_SER
```

Sources: [src/serializers/mod.rs:40-295](), [src/serializers/infer.rs:32-477](), [src/serializers/extra.rs:25-217](), [src/serializers/ob_type.rs](), [python/pydantic_core/core_schema.py:263-472]()

## Summary

Pydantic-core's architecture provides a powerful combination of:
- **Performance**: Critical paths implemented in Rust
- **Usability**: Pythonic API design
- **Flexibility**: Rich schema system
- **Robustness**: Comprehensive error reporting

The hybrid Python/Rust architecture allows users to benefit from Rust's performance while working with a familiar Python API, making pydantic-core both powerful and accessible for data validation and serialization tasks.

---

# Page: Three-Layer Architecture

# Three-Layer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [README.md](README.md)
- [build.rs](build.rs)
- [pyproject.toml](pyproject.toml)
- [python/pydantic_core/__init__.py](python/pydantic_core/__init__.py)
- [python/pydantic_core/_pydantic_core.pyi](python/pydantic_core/_pydantic_core.pyi)
- [python/pydantic_core/core_schema.py](python/pydantic_core/core_schema.py)
- [src/lib.rs](src/lib.rs)
- [src/serializers/config.rs](src/serializers/config.rs)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents the three-layer architecture of pydantic-core, which separates concerns into distinct layers: a Python API for user interaction, a Rust Core for high-performance execution, and a Build & Distribution layer for packaging. Understanding this architecture is essential for comprehending how the codebase bridges Python's ease of use with Rust's performance.

For details about the validation pipeline specifically, see [Data Flow](#2.3). For information about the schema compilation process, see [Schema Compilation](#3.3). For build system details including CI/CD, see [CI/CD Pipeline](#8.3).

---

## Overview of the Three Layers

The architecture consists of three distinct layers that work together to provide fast validation and serialization capabilities to Python users:

```mermaid
graph TB
    subgraph Layer1["Layer 1: Python API Layer"]
        CORE_SCHEMA["core_schema.py<br/>Schema Definition Functions"]
        INIT_PY["__init__.py<br/>Public API Exports"]
        TYPE_STUBS["_pydantic_core.pyi<br/>Type Annotations"]
    end
    
    subgraph Layer2["Layer 2: Rust Core Layer"]
        LIB_RS["lib.rs<br/>PyO3 Module"]
        VALIDATORS["validators/<br/>Validation Engine"]
        SERIALIZERS["serializers/<br/>Serialization Engine"]
        INPUT["input/<br/>Input Abstraction"]
        ERRORS["errors/<br/>Error Handling"]
    end
    
    subgraph Layer3["Layer 3: Build & Distribution Layer"]
        PYPROJECT["pyproject.toml<br/>Maturin Backend"]
        CARGO["Cargo.toml<br/>Rust Dependencies"]
        BUILD_RS["build.rs<br/>PyO3 Config"]
        MAKEFILE["Makefile<br/>Build Targets"]
    end
    
    CORE_SCHEMA -->|"defines schemas for"| LIB_RS
    INIT_PY -->|"imports from"| LIB_RS
    TYPE_STUBS -->|"provides types for"| LIB_RS
    
    LIB_RS --> VALIDATORS
    LIB_RS --> SERIALIZERS
    VALIDATORS --> INPUT
    VALIDATORS --> ERRORS
    
    PYPROJECT -->|"configures"| CARGO
    BUILD_RS -->|"compiles"| LIB_RS
    MAKEFILE -->|"invokes"| PYPROJECT
    
    style Layer1 fill:#f9f9f9
    style Layer2 fill:#f0f0f0
    style Layer3 fill:#e8e8e8
```

**Architecture Overview**

Sources: [Diagram 1 from provided context](), [src/lib.rs](), [python/pydantic_core/__init__.py](), [pyproject.toml]()

---

## Layer 1: Python API Layer

The Python API Layer provides the user-facing interface for defining validation schemas and interacting with the compiled validators. This layer consists entirely of Python code and serves as the bridge between user code and the Rust implementation.

### Schema Definition DSL

The core component of this layer is `core_schema.py`, which provides a declarative Domain-Specific Language (DSL) for defining validation schemas.

```mermaid
graph LR
    subgraph "core_schema.py"
        FUNCTIONS["Schema Builder Functions<br/>int_schema()<br/>str_schema()<br/>model_schema()<br/>union_schema()"]
        TYPEDDICT["CoreSchema TypedDicts<br/>IntSchema<br/>StrSchema<br/>ModelSchema<br/>UnionSchema"]
        CONFIG["CoreConfig TypedDict<br/>Configuration Options"]
    end
    
    FUNCTIONS -->|"returns"| TYPEDDICT
    TYPEDDICT -->|"contains"| CONFIG
    
    TYPEDDICT -->|"passed to"| SCHEMA_VALIDATOR["SchemaValidator.__new__()"]
    TYPEDDICT -->|"passed to"| SCHEMA_SERIALIZER["SchemaSerializer.__new__()"]
```

**Schema Definition DSL Components**

The schema DSL includes:
- **80+ schema builder functions** like `int_schema()`, `str_schema()`, `typed_dict_schema()` [python/pydantic_core/core_schema.py:628-673]()
- **TypedDict definitions** that define the structure of each schema type [python/pydantic_core/core_schema.py:615-625]()
- **CoreConfig** for global configuration options like strict mode, extra field behavior [python/pydantic_core/core_schema.py:43-124]()
- **SerSchema** types for custom serialization behavior [python/pydantic_core/core_schema.py:263-472]()

Sources: [python/pydantic_core/core_schema.py:1-600](), [python/pydantic_core/core_schema.py:615-813]()

### Public API Exports

The `__init__.py` module serves as the public API entry point, re-exporting classes and functions from both the Rust extension module and the Python schema module.

| Export Category | Key Symbols | Source Module |
|----------------|-------------|---------------|
| Validators | `SchemaValidator` | `_pydantic_core` (Rust) |
| Serializers | `SchemaSerializer`, `to_json()`, `to_jsonable_python()` | `_pydantic_core` (Rust) |
| Schema DSL | `CoreSchema`, `CoreConfig` | `core_schema` (Python) |
| Errors | `ValidationError`, `PydanticCustomError`, `SchemaError` | `_pydantic_core` (Rust) |
| Special Values | `PydanticUndefined`, `Some`, `MISSING` | `_pydantic_core` (Rust) |
| URL Types | `Url`, `MultiHostUrl` | `_pydantic_core` (Rust) |

Sources: [python/pydantic_core/__init__.py:1-172]()

### Type Stubs

The `_pydantic_core.pyi` file provides complete type annotations for the Rust extension module, enabling IDE support and static type checking.

```mermaid
graph TB
    subgraph "Type Stub Structure"
        VALIDATOR_STUBS["SchemaValidator stubs<br/>validate_python()<br/>validate_json()<br/>validate_strings()<br/>validate_assignment()"]
        SERIALIZER_STUBS["SchemaSerializer stubs<br/>to_python()<br/>to_json()"]
        ERROR_STUBS["Error class stubs<br/>ValidationError<br/>PydanticCustomError"]
        PROTOCOL_STUBS["Protocol definitions<br/>ValidationInfo<br/>SerializationInfo"]
    end
    
    VALIDATOR_STUBS -->|"IDE autocomplete"| USER["User Code"]
    SERIALIZER_STUBS -->|"IDE autocomplete"| USER
    PROTOCOL_STUBS -->|"type checking"| USER
```

**Type Stub Coverage**

Key stub definitions include:
- `SchemaValidator` class with all validation methods [python/pydantic_core/_pydantic_core.pyi:67-287]()
- `SchemaSerializer` class with serialization methods [python/pydantic_core/_pydantic_core.pyi:294-406]()
- Standalone functions `to_json()`, `from_json()`, `to_jsonable_python()` [python/pydantic_core/_pydantic_core.pyi:408-514]()
- Protocol definitions for `ValidationInfo` and `SerializationInfo` [python/pydantic_core/core_schema.py:205-235]()

Sources: [python/pydantic_core/_pydantic_core.pyi:1-700](), [python/pydantic_core/core_schema.py:131-204]()

---

## Layer 2: Rust Core Layer

The Rust Core Layer implements the high-performance validation and serialization logic. This layer is compiled to native machine code and exposed to Python via PyO3 bindings.

### Module Structure

```mermaid
graph TB
    LIB["lib.rs<br/>@pymodule _pydantic_core"]
    
    subgraph "Validation Subsystem"
        VALIDATORS_MOD["validators/mod.rs<br/>SchemaValidator"]
        VALIDATOR_TRAIT["Validator trait<br/>validate()"]
        COMBINED["CombinedValidator enum<br/>enum_dispatch"]
        INPUT_MOD["input/mod.rs<br/>Input trait"]
        VAL_STATE["validation_state.rs<br/>ValidationState"]
    end
    
    subgraph "Serialization Subsystem"
        SERIALIZERS_MOD["serializers/mod.rs<br/>SchemaSerializer"]
        SER_TRAIT["Serializer trait<br/>serialize()"]
        COMBINED_SER["CombinedSerializer enum"]
        INFER["infer.rs<br/>Type inference"]
    end
    
    subgraph "Support Subsystems"
        BUILD_TOOLS["build_tools/<br/>Schema compilation"]
        ERRORS_MOD["errors/<br/>Error types"]
        DEFINITIONS["definitions.rs<br/>Recursive refs"]
    end
    
    LIB --> VALIDATORS_MOD
    LIB --> SERIALIZERS_MOD
    LIB --> BUILD_TOOLS
    
    VALIDATORS_MOD --> COMBINED
    COMBINED --> VALIDATOR_TRAIT
    VALIDATOR_TRAIT --> INPUT_MOD
    VALIDATOR_TRAIT --> VAL_STATE
    VALIDATOR_TRAIT --> ERRORS_MOD
    
    SERIALIZERS_MOD --> COMBINED_SER
    COMBINED_SER --> SER_TRAIT
    SER_TRAIT --> INFER
    
    BUILD_TOOLS --> DEFINITIONS
```

**Rust Module Organization**

Sources: [src/lib.rs:1-132]()

### PyO3 Module Definition

The `lib.rs` file defines the Python extension module using PyO3's `#[pymodule]` macro:

```rust
#[pymodule(gil_used = false)]
pub mod _pydantic_core {
    #[pymodule_export]
    use crate::{
        SchemaValidator, SchemaSerializer, ValidationError,
        to_json, to_jsonable_python, from_json, ...
    };
    
    #[pymodule_init]
    fn module_init(m: &Bound<'_, PyModule>) -> PyResult<()> {
        m.add("__version__", get_pydantic_core_version())?;
        m.add("_recursion_limit", RECURSION_GUARD_LIMIT)?;
        ...
    }
}
```

Key exports from `lib.rs`:
- `SchemaValidator` - Main validation entry point [src/lib.rs:42]()
- `SchemaSerializer` - Main serialization entry point [src/lib.rs:38-40]()
- `ValidationError`, `PydanticCustomError`, `PydanticKnownError` [src/lib.rs:35-37]()
- `from_json()` - Fast JSON parsing [src/lib.rs:46-69]()
- `to_json()`, `to_jsonable_python()` - Standalone serialization [src/lib.rs:38-40]()

Sources: [src/lib.rs:109-131](), [src/lib.rs:35-42]()

### Core Dependencies

The Rust layer relies on carefully selected external dependencies:

| Dependency | Purpose | Usage |
|-----------|---------|-------|
| `pyo3` v0.26 | Python-Rust FFI | Bindings, Python object handling |
| `jiter` v0.11 | JSON parsing | Fast JSON validation with `from_json()` |
| `serde` v1.0 | Serialization framework | JSON serialization via `to_json()` |
| `serde_json` v1.0 | JSON value types | Arbitrary precision numbers |
| `enum_dispatch` v0.3 | Zero-cost dispatch | `CombinedValidator`/`CombinedSerializer` |
| `speedate` v0.17 | Date/time parsing | ISO 8601 parsing |
| `regex` v1.12 | Pattern matching | String validation |
| `ahash` v0.8 | Hash algorithm | Fast, non-cryptographic hashing |
| `smallvec` v1.15 | Stack allocation | Small vector optimization |
| `url` v2.5 | URL parsing | URL validation |
| `uuid` v1.18 | UUID handling | UUID validation |

Sources: [Cargo.toml:27-49]()

### Validation Engine Entry Point

The validation engine is accessed through `SchemaValidator`, which compiles a schema into a validator tree:

```mermaid
graph LR
    SCHEMA_DICT["CoreSchema<br/>(Python dict)"]
    
    SCHEMA_DICT -->|"SchemaValidator.__new__()"| BUILD["build_validator_base()"]
    BUILD -->|"validator_match! macro"| DISPATCH["Schema type dispatch"]
    
    DISPATCH -->|"BuildValidator trait"| COMBINED["CombinedValidator tree"]
    
    COMBINED -->|"validate_python()"| VALIDATE["Validator::validate()"]
    COMBINED -->|"validate_json()"| VALIDATE
    COMBINED -->|"validate_strings()"| VALIDATE
    
    VALIDATE -->|"success"| OUTPUT["Validated output"]
    VALIDATE -->|"failure"| ERROR["ValidationError"]
```

**Validation Flow**

Sources: [Diagram 2 from provided context](), [src/validators/]()

### Serialization Engine Entry Point

The serialization engine provides both schema-based and inference-based serialization:

```mermaid
graph TB
    subgraph "Schema-Based Path"
        SCHEMA_SER["SchemaSerializer"]
        SER_SCHEMA["SerSchema definitions"]
        COMBINED_SER_A["CombinedSerializer tree"]
    end
    
    subgraph "Inference-Based Path"
        STANDALONE["to_json()<br/>to_jsonable_python()"]
        OBTYPE["ObType enum<br/>Type detection"]
        INFER_TO_PY["infer_to_python()"]
        INFER_SER["infer_serialize()"]
    end
    
    SCHEMA_SER --> COMBINED_SER_A
    SER_SCHEMA --> COMBINED_SER_A
    
    STANDALONE --> OBTYPE
    OBTYPE --> INFER_TO_PY
    OBTYPE --> INFER_SER
    
    COMBINED_SER_A -->|"to_python()"| PY_OUTPUT["Python objects"]
    COMBINED_SER_A -->|"to_json()"| JSON_OUTPUT["JSON bytes"]
    
    INFER_TO_PY --> JSONABLE["JSON-compatible Python"]
    INFER_SER --> JSON_OUTPUT
```

**Serialization Paths**

Sources: [Diagram 4 from provided context](), [src/serializers/mod.rs]()

---

## Layer 3: Build & Distribution Layer

The Build & Distribution Layer bridges Rust and Python ecosystems, enabling hybrid package distribution with native performance.

### Maturin Build System

Maturin serves as the PEP 517 build backend, coordinating Rust compilation with Python packaging.

```mermaid
graph TB
    subgraph "Build Configuration Files"
        PYPROJECT["pyproject.toml<br/>[build-system]<br/>requires = maturin"]
        CARGO["Cargo.toml<br/>[package]<br/>crate-type = cdylib"]
        BUILD_RS["build.rs<br/>PyO3 configuration"]
    end
    
    subgraph "Build Process"
        MATURIN["maturin develop / build"]
        CARGO_BUILD["cargo build<br/>Rust compiler"]
        PYO3_BUILD["pyo3-build-config"]
    end
    
    subgraph "Outputs"
        SO_FILE["_pydantic_core.so<br/>Extension module"]
        WHEEL["Platform wheel<br/>.whl file"]
    end
    
    PYPROJECT -->|"configures"| MATURIN
    CARGO -->|"dependencies"| CARGO_BUILD
    BUILD_RS -->|"compile-time"| PYO3_BUILD
    
    MATURIN -->|"invokes"| CARGO_BUILD
    PYO3_BUILD -->|"sets up"| CARGO_BUILD
    
    CARGO_BUILD -->|"produces"| SO_FILE
    MATURIN -->|"packages"| WHEEL
    SO_FILE -->|"included in"| WHEEL
```

**Maturin Build Configuration**

The `pyproject.toml` configures maturin as the build backend:

```toml
[build-system]
requires = ['maturin>=1.9.4,<2']
build-backend = 'maturin'

[tool.maturin]
python-source = "python"
module-name = "pydantic_core._pydantic_core"
bindings = 'pyo3'
```

Sources: [pyproject.toml:1-100]()

Key configuration elements:
- `python-source = "python"` - Locates pure Python modules [pyproject.toml:97]()
- `module-name = "pydantic_core._pydantic_core"` - Extension module name [pyproject.toml:98]()
- `bindings = 'pyo3'` - Uses PyO3 for Rust-Python bindings [pyproject.toml:99]()

Sources: [pyproject.toml:96-99]()

### Build Variants

The Makefile defines multiple build configurations for different use cases:

| Build Target | Command | Optimization | Use Case |
|-------------|---------|--------------|----------|
| `build-dev` | `maturin develop --uv` | Debug | Fast iteration |
| `build-prod` | `maturin develop --uv --release` | Release (`lto = "fat"`) | Production testing |
| `build-profiling` | `maturin develop --uv --profile profiling` | Release + symbols | Performance profiling |
| `build-coverage` | `RUSTFLAGS='-C instrument-coverage'` | Instrumented | Code coverage |
| `build-pgo` | Two-phase PGO compilation | Profile-guided | Maximum performance |

Sources: [Makefile:35-64](), [Cargo.toml:55-69]()

### PyO3 Integration

PyO3 provides the FFI layer between Rust and Python. The `build.rs` script configures PyO3 at compile time:

```rust
fn main() {
    pyo3_build_config::use_pyo3_cfgs();
    
    // Enable coverage attributes if supported
    if let Some(true) = version_check::supports_feature("coverage_attribute") {
        println!("cargo:rustc-cfg=has_coverage_attribute");
    }
    
    // Detect PGO builds
    if std::env::var("RUSTFLAGS")
        .unwrap_or_default()
        .contains("-Cprofile-use=")
    {
        println!("cargo:rustc-cfg=specified_profile_use");
    }
}
```

Sources: [build.rs:1-17]()

The `Cargo.toml` specifies PyO3 with required features:

```toml
[dependencies]
pyo3 = { version = "0.26", features = [
    "generate-import-lib",  # Windows import library generation
    "num-bigint",           # Arbitrary precision integer support
    "py-clone"              # Python object cloning (with care)
]}

[lib]
name = "_pydantic_core"
crate-type = ["cdylib", "rlib"]  # cdylib for Python, rlib for tests
```

Sources: [Cargo.toml:27-53]()

### Dependency Management

The build layer manages dependencies across both ecosystems:

**Python Dependencies:**
- Managed by `uv` (fast Python package installer)
- Defined in `pyproject.toml` dependency groups
- `typing-extensions>=4.14.1` is the only runtime dependency [pyproject.toml:42]()

**Rust Dependencies:**
- Managed by `cargo`
- Defined in `Cargo.toml` [dependencies] section
- 20+ crates for validation, serialization, and Python interop [Cargo.toml:27-49]()

```mermaid
graph LR
    subgraph "Python Ecosystem"
        UV["uv package manager"]
        PYPI["PyPI registry"]
        PY_DEPS["typing-extensions<br/>pytest<br/>mypy<br/>ruff"]
    end
    
    subgraph "Rust Ecosystem"
        CARGO["cargo package manager"]
        CRATES_IO["crates.io registry"]
        RUST_DEPS["pyo3<br/>jiter<br/>serde<br/>regex<br/>speedate"]
    end
    
    UV -->|"resolves"| PYPI
    PYPI -->|"installs"| PY_DEPS
    
    CARGO -->|"resolves"| CRATES_IO
    CRATES_IO -->|"builds"| RUST_DEPS
    
    MATURIN_BUILD["maturin build"]
    CARGO -->|"invoked by"| MATURIN_BUILD
    UV -->|"installs"| MATURIN_BUILD
```

**Dependency Management Flow**

Sources: [pyproject.toml:42-94](), [Cargo.toml:27-49](), [Makefile:13-24]()

---

## Integration Between Layers

The three layers integrate through well-defined interfaces that maintain separation of concerns while enabling efficient data flow.

### Python-to-Rust Interface

Python code interacts with Rust through PyO3-generated bindings:

```mermaid
graph TB
    subgraph "Python Layer"
        USER_CODE["User code:<br/>validator.validate_python(data)"]
        SCHEMA_DEF["Schema: core_schema.int_schema()"]
    end
    
    subgraph "PyO3 FFI Boundary"
        PY_OBJECTS["Bound<PyAny><br/>Python objects"]
        RUST_TYPES["Rust types"]
        CONVERSION["FromPyObject /<br/>IntoPyObject traits"]
    end
    
    subgraph "Rust Layer"
        VALIDATOR["SchemaValidator struct"]
        VALIDATE_METHOD["validate_python() method"]
        VALIDATOR_TREE["CombinedValidator tree"]
    end
    
    USER_CODE -->|"calls"| PY_OBJECTS
    SCHEMA_DEF -->|"dict"| PY_OBJECTS
    
    PY_OBJECTS -->|"PyO3"| CONVERSION
    CONVERSION -->|"converts"| RUST_TYPES
    
    RUST_TYPES -->|"input to"| VALIDATE_METHOD
    VALIDATE_METHOD -->|"uses"| VALIDATOR_TREE
    
    VALIDATOR_TREE -->|"returns"| RUST_TYPES
    RUST_TYPES -->|"converts"| CONVERSION
    CONVERSION -->|"PyO3"| PY_OBJECTS
    PY_OBJECTS -->|"returns to"| USER_CODE
```

**Data Conversion Flow**

Key conversion mechanisms:
1. **Schema compilation**: Python dict → Rust `CombinedValidator` via `SchemaValidator::__new__()` [src/validators/]()
2. **Input conversion**: Python objects → `Input` trait implementations [src/input/mod.rs]()
3. **Output conversion**: Validated Rust values → Python objects via `IntoPyObject` [pyo3 traits]
4. **Error conversion**: Rust `ValError` → Python `ValidationError` [src/errors/]()

Sources: [src/lib.rs:42](), [src/validators/](), [src/input/]()

### Build-Time Integration

The build process coordinates compilation and packaging:

```mermaid
graph TB
    DEV["Developer runs:<br/>make build-dev"]
    
    DEV -->|"invokes"| UV["uv run maturin develop"]
    
    UV -->|"reads"| PYPROJECT["pyproject.toml<br/>maturin config"]
    UV -->|"executes"| MATURIN["maturin"]
    
    MATURIN -->|"reads"| CARGO_TOML["Cargo.toml<br/>Rust config"]
    MATURIN -->|"runs"| BUILD_SCRIPT["build.rs"]
    BUILD_SCRIPT -->|"configures"| PYO3_CFG["pyo3-build-config"]
    
    PYO3_CFG -->|"generates"| FFI_DEFS["FFI definitions"]
    MATURIN -->|"invokes"| CARGO_BUILD["cargo build"]
    
    FFI_DEFS -->|"used by"| CARGO_BUILD
    CARGO_BUILD -->|"compiles"| LIB_RS["src/lib.rs"]
    LIB_RS -->|"produces"| SO["_pydantic_core.so"]
    
    MATURIN -->|"copies"| PY_FILES["python/pydantic_core/*.py"]
    MATURIN -->|"places"| SO
    
    SO -->|"in"| SITE_PKG["site-packages/pydantic_core/"]
    PY_FILES -->|"in"| SITE_PKG
```

**Build Process Flow**

The build process involves:
1. **Configuration reading**: maturin reads `pyproject.toml` and `Cargo.toml` [pyproject.toml:96-99]()
2. **PyO3 setup**: `build.rs` configures FFI bindings [build.rs:1-17]()
3. **Rust compilation**: cargo builds the extension module to `.so`/`.pyd` [Cargo.toml:51-53]()
4. **Python integration**: maturin combines Rust extension with Python source files [pyproject.toml:97]()
5. **Installation**: outputs placed in `site-packages/pydantic_core/` [Makefile:35-48]()

Sources: [Makefile:35-48](), [pyproject.toml:1-99](), [Cargo.toml:51-53](), [build.rs:1-17]()

### Runtime Integration

At runtime, the Python layer delegates to Rust for performance-critical operations:

| Operation | Python Entry Point | Rust Implementation | Performance Benefit |
|-----------|-------------------|---------------------|---------------------|
| Schema validation | `SchemaValidator.validate_python()` | `Validator::validate()` trait | ~10-100x faster than pure Python |
| JSON parsing | `SchemaValidator.validate_json()` | `jiter::PythonParse` + validation | Bypasses `json.loads()` overhead |
| JSON serialization | `to_json()` | `serde_json` serializer | Optimized byte generation |
| Type inference | `to_jsonable_python()` | `infer_to_python()` | Fast type dispatch |

The key insight is that expensive operations (validation, serialization, JSON parsing) happen entirely in Rust, while simple API orchestration remains in Python for ease of development.

Sources: [src/lib.rs:46-69](), [python/pydantic_core/_pydantic_core.pyi:90-130](), [python/pydantic_core/_pydantic_core.pyi:309-356]()

---

## Summary

The three-layer architecture achieves a clear separation of concerns:

- **Layer 1 (Python API)**: Provides user-friendly schema definition and type safety
- **Layer 2 (Rust Core)**: Delivers high-performance validation and serialization  
- **Layer 3 (Build & Distribution)**: Bridges the ecosystems with maturin and PyO3

This architecture enables pydantic-core to provide a Pythonic API while achieving native-code performance for critical operations. The use of established tools (PyO3, maturin, cargo, uv) ensures maintainability and leverages ecosystem best practices.

Sources: [All diagrams from provided context](), [src/lib.rs](), [python/pydantic_core/](), [pyproject.toml](), [Cargo.toml]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/errors/types.rs](src/errors/types.rs)
- [src/errors/validation_exception.rs](src/errors/validation_exception.rs)
- [src/input/input_abstract.rs](src/input/input_abstract.rs)
- [src/input/input_json.rs](src/input/input_json.rs)
- [src/input/input_python.rs](src/input/input_python.rs)
- [src/input/input_string.rs](src/input/input_string.rs)
- [src/input/mod.rs](src/input/mod.rs)
- [src/input/return_enums.rs](src/input/return_enums.rs)
- [src/lib.rs](src/lib.rs)
- [src/serializers/extra.rs](src/serializers/extra.rs)
- [src/serializers/infer.rs](src/serializers/infer.rs)
- [src/serializers/mod.rs](src/serializers/mod.rs)
- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/mod.rs](src/validators/mod.rs)
- [tests/test_errors.py](tests/test_errors.py)

</details>



This page documents the main Rust modules in pydantic-core and their responsibilities. The codebase is organized around five primary modules: validators, input system, serializers, errors, and supporting utilities. Each module has distinct responsibilities and interacts with the others to provide high-performance validation and serialization.

## Module Organization

The Rust implementation is organized into focused modules that separate concerns:

**Rust Module Structure**

```mermaid
graph TD
    lib["lib.rs<br/>Module exports"]
    
    validators["validators/mod.rs<br/>Validation engine"]
    input["input/mod.rs<br/>Input abstraction"]
    serializers["serializers/mod.rs<br/>Serialization engine"]
    errors["errors/mod.rs<br/>Error handling"]
    
    build_tools["build_tools<br/>Schema compilation"]
    definitions["definitions<br/>Recursive references"]
    recursion_guard["recursion_guard<br/>Stack overflow prevention"]
    tools["tools<br/>Utilities"]
    url["url<br/>URL types"]
    
    lib --> validators
    lib --> serializers
    lib --> errors
    
    validators --> input
    validators --> errors
    validators --> build_tools
    validators --> definitions
    validators --> recursion_guard
    
    serializers --> errors
    serializers --> input
    serializers --> definitions
    
    validators --> tools
    serializers --> tools
    errors --> tools
    
    validators --> url
    serializers --> url
```

Sources: [src/lib.rs:18-28](), [src/validators/mod.rs:1-886](), [src/input/mod.rs:1-37](), [src/serializers/mod.rs:1-260](), [src/errors/validation_exception.rs:1-667]()

## 1. Validators Module

The validators module implements the core validation engine. It contains the `SchemaValidator` struct (the main entry point from Python) and the `CombinedValidator` enum which dispatches to specific validator implementations.

**Core Validator Architecture**

```mermaid
graph TD
    SchemaValidator["SchemaValidator<br/>(struct)"]
    CombinedValidator["CombinedValidator<br/>(enum with 60+ variants)"]
    Validator["Validator trait<br/>validate(), get_name()"]
    
    SchemaValidator --> |"contains"| CombinedValidator
    SchemaValidator --> |"contains"| Definitions
    
    CombinedValidator --> |"implements"| Validator
    
    CombinedValidator --> TypedDict["TypedDictValidator"]
    CombinedValidator --> Union["UnionValidator"]
    CombinedValidator --> Model["ModelValidator"]
    CombinedValidator --> Int["IntValidator"]
    CombinedValidator --> Str["StrValidator"]
    CombinedValidator --> List["ListValidator"]
    CombinedValidator --> Dict["DictValidator"]
    CombinedValidator --> Function["FunctionBeforeValidator<br/>FunctionAfterValidator<br/>FunctionWrapValidator"]
    
    TypedDict -.-> |"implements"| Validator
    Union -.-> |"implements"| Validator
    Model -.-> |"implements"| Validator
    Int -.-> |"implements"| Validator
    Str -.-> |"implements"| Validator
```

Sources: [src/validators/mod.rs:108-168](), [src/validators/mod.rs:745-844](), [src/validators/mod.rs:847-886]()

### SchemaValidator

`SchemaValidator` is a Python-exposed struct that holds a compiled validator tree. It provides multiple validation entry points:

| Method | Purpose | Input Type |
|--------|---------|------------|
| `validate_python()` | Validates Python objects | `Bound<PyAny>` |
| `validate_json()` | Validates JSON strings/bytes | `Bound<PyAny>` (bytes/str) |
| `validate_strings()` | Validates URL query strings | `StringMapping` |
| `validate_assignment()` | Validates field assignment | `Bound<PyAny>` |
| `isinstance_python()` | Type checking without exceptions | `Bound<PyAny>` |
| `get_default_value()` | Retrieves default values | None |

Sources: [src/validators/mod.rs:108-168](), [src/validators/mod.rs:171-495]()

### CombinedValidator Enum

The `CombinedValidator` enum is the central dispatch mechanism. It uses `enum_dispatch` for zero-cost abstraction, allowing dynamic dispatch without vtable overhead. Each variant represents a specific validator type:

**Validator Categories:**

| Category | Validators |
|----------|------------|
| **Primitives** | `Int`, `ConstrainedInt`, `Float`, `Str`, `Bool`, `Bytes`, `Decimal` |
| **Collections** | `List`, `Tuple`, `Set`, `FrozenSet`, `Dict` |
| **Structured** | `TypedDict`, `Model`, `ModelFields`, `Dataclass` |
| **Logic** | `Union`, `TaggedUnion`, `Nullable`, `Chain`, `WithDefault` |
| **Functions** | `FunctionBefore`, `FunctionAfter`, `FunctionPlain`, `FunctionWrap` |
| **Temporal** | `Date`, `Time`, `Datetime`, `Timedelta` |
| **Other** | `Literal`, `Enum`, `Uuid`, `Url`, `Json`, `Any` |

Sources: [src/validators/mod.rs:745-844]()

### Validator Trait

All validators implement the `Validator` trait which defines the core validation interface:

```rust
pub trait Validator: Send + Sync + Debug {
    fn validate<'py>(
        &self,
        py: Python<'py>,
        input: &(impl Input<'py> + ?Sized),
        state: &mut ValidationState<'_, 'py>,
    ) -> ValResult<Py<PyAny>>;
    
    fn validate_assignment<'py>(...) -> ValResult<Py<PyAny>>;
    fn default_value<'py>(...) -> ValResult<Option<Py<PyAny>>>;
    fn get_name(&self) -> &str;
}
```

Sources: [src/validators/mod.rs:847-886]()

### ValidationState

`ValidationState` maintains context during validation, including:
- `Extra` - immutable configuration (strict mode, from_attributes, context, etc.)
- Recursion tracking via `RecursionState`
- Exactness tracking for union disambiguation
- Field tracking (fields_set_count)
- Partial validation mode

Sources: [src/validators/mod.rs:667-724]()

### BuildValidator Trait

The `BuildValidator` trait defines how validators are constructed from schemas:

```rust
pub trait BuildValidator: Sized {
    const EXPECTED_TYPE: &'static str;
    
    fn build(
        schema: &Bound<'_, PyDict>,
        config: Option<&Bound<'_, PyDict>>,
        definitions: &mut DefinitionsBuilder<Arc<CombinedValidator>>,
    ) -> PyResult<Arc<CombinedValidator>>;
}
```

The `validator_match!` macro dispatches schema types to their corresponding `BuildValidator` implementations.

Sources: [src/validators/mod.rs:497-531](), [src/validators/mod.rs:569-665]()

## 2. Input System

The input system abstracts over different input sources (Python objects, JSON, strings) through the `Input` trait. This allows validators to work uniformly regardless of input type.

**Input Trait Architecture**

```mermaid
graph TD
    Input["Input trait<br/>Generic validation interface"]
    
    PyAny["Bound&lt;PyAny&gt;<br/>Python objects"]
    JsonValue["JsonValue<br/>Parsed JSON"]
    StringMapping["StringMapping<br/>URL query strings"]
    
    Input --> |"implemented by"| PyAny
    Input --> |"implemented by"| JsonValue
    Input --> |"implemented by"| StringMapping
    
    PyAny --> PyDict["PyDict"]
    PyAny --> PyList["PyList"]
    PyAny --> PyStr["PyString"]
    PyAny --> PyInt["PyInt"]
    PyAny --> Other["Other Python types"]
    
    JsonValue --> JsonObject["JsonObject"]
    JsonValue --> JsonArray["JsonArray"]
    JsonValue --> JsonStr["Str"]
    JsonValue --> JsonInt["Int/BigInt"]
    JsonValue --> JsonNull["Null"]
```

Sources: [src/input/input_abstract.rs:58-183](), [src/input/input_python.rs:94-693](), [src/input/input_json.rs:47-438]()

### Input Trait

The `Input` trait defines a common interface for all input types with methods for type checking and conversion:

**Key Input Methods:**

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `validate_str()` | Extract/convert to string | `ValidationMatch<EitherString>` |
| `validate_int()` | Extract/convert to integer | `ValidationMatch<EitherInt>` |
| `validate_float()` | Extract/convert to float | `ValidationMatch<EitherFloat>` |
| `validate_bool()` | Extract/convert to boolean | `ValidationMatch<bool>` |
| `validate_dict()` | Extract dictionary/mapping | `ValidatedDict` |
| `validate_list()` | Extract list/sequence | `ValidatedList` |
| `validate_datetime()` | Extract/parse datetime | `ValidationMatch<EitherDateTime>` |
| `validate_bytes()` | Extract/decode bytes | `ValidationMatch<EitherBytes>` |

Sources: [src/input/input_abstract.rs:58-183]()

### ValidationMatch

`ValidationMatch<T>` wraps a validated value with an `Exactness` indicator that tracks how closely the input matched the expected type:

- `Exact`: Input is exactly the expected type (e.g., `PyInt` for int validator)
- `Strict`: Input is a compatible type (e.g., `int` subclass)
- `Lax`: Input was coerced to the expected type (e.g., string "123" → int)

This is used for union disambiguation - exact matches are preferred over strict, which are preferred over lax.

Sources: [src/input/return_enums.rs:29-60]()

### Implementations

**Python Input (Bound<PyAny>):**
- Handles Python objects using PyO3 bindings
- Supports strict and lax modes with type coercion
- Extracts from attributes with `from_attributes` flag
- Special handling for enums, decimals, fractions

Sources: [src/input/input_python.rs:94-693]()

**JSON Input (JsonValue):**
- Uses `jiter` library for fast JSON parsing
- Always strict mode (JSON has no type ambiguity)
- Converts to Python objects on demand
- Efficient string caching via `StringCacheMode`

Sources: [src/input/input_json.rs:47-438]()

**String Input (StringMapping):**
- Used for URL query parameters
- Always strict string validation
- Limited to string, int, float, bool, and datetime parsing
- Supports dict-like mapping for structured strings

Sources: [src/input/input_string.rs:65-256]()

## 3. Serializers Module

The serializers module provides two approaches to serialization: schema-based (using `SchemaSerializer` and `CombinedSerializer`) and inference-based (using `infer_to_python` and `infer_serialize`).

**Serializer Architecture**

```mermaid
graph TD
    SchemaSerializer["SchemaSerializer<br/>(struct)"]
    CombinedSerializer["CombinedSerializer<br/>(enum with variants)"]
    
    SchemaSerializer --> |"contains"| CombinedSerializer
    SchemaSerializer --> |"contains"| Definitions
    
    CombinedSerializer --> TypeSerializer["TypeSerializer<br/>(individual serializers)"]
    CombinedSerializer --> FormatSerializer["FormatSerializer"]
    CombinedSerializer --> FunctionSerializer["FunctionSerializer"]
    
    InferPath["Inference path<br/>infer_to_python()<br/>infer_serialize()"]
    ObType["ObType enum<br/>Type detection"]
    ObTypeLookup["ObTypeLookup<br/>Cached type checks"]
    
    InferPath --> ObTypeLookup
    ObTypeLookup --> ObType
    ObType --> TypeHandlers["Type-specific handlers"]
```

Sources: [src/serializers/mod.rs:38-198](), [src/serializers/infer.rs:32-477]()

### SchemaSerializer

`SchemaSerializer` is the Python-exposed struct for schema-based serialization:

| Method | Purpose | Output |
|--------|---------|--------|
| `to_python()` | Serialize to Python objects | `Py<PyAny>` |
| `to_json()` | Serialize to JSON bytes | `Py<PyBytes>` |

Both methods support extensive configuration:
- `mode`: Output mode (Python vs JSON)
- `by_alias`: Use field aliases
- `exclude_unset`, `exclude_defaults`, `exclude_none`: Filter fields
- `include`/`exclude`: Fine-grained field control
- `round_trip`: Preserve exact types for re-validation
- `fallback`: Custom fallback function
- `context`: User-provided context

Sources: [src/serializers/mod.rs:38-198]()

### Inference-Based Serialization

When no schema is available, the serialization system uses type inference via `ObType` enum:

**ObType Variants:**
- `None`, `Bool`, `Int`, `IntSubclass`, `Float`, `FloatSubclass`
- `Str`, `StrSubclass`, `Bytes`, `Bytearray`
- `Tuple`, `List`, `Set`, `Frozenset`, `Dict`
- `Datetime`, `Date`, `Time`, `Timedelta`, `Decimal`
- `Url`, `MultiHostUrl`, `Uuid`, `Path`
- `PydanticSerializable` - objects with `__pydantic_serializer__`
- `Dataclass`, `Enum`, `Generator`, `Pattern`, `Complex`
- `Unknown` - requires fallback handler

The `ObTypeLookup` struct caches type checks for performance, using Python's type system.

Sources: [src/serializers/infer.rs:32-477](), [src/serializers/ob_type.rs:1-200]()

### SerializationState

`SerializationState` tracks context during serialization:

**State Components:**

| Component | Purpose |
|-----------|---------|
| `config` | `SerializationConfig` (temporal modes, bytes mode, inf/nan handling) |
| `extra` | `Extra` struct (mode, alias settings, exclude flags) |
| `warnings` | `CollectWarnings` for fallback warnings |
| `rec_guard` | `RecursionState` for cycle detection |
| `model` | Current model being serialized |
| `field_name` | Current field name |
| `include_exclude` | Include/exclude filters |

Sources: [src/serializers/extra.rs:25-162]()

## 4. Error System

The error system converts internal validation failures into user-friendly Python exceptions. It consists of several layers that progressively transform error information.

**Error Flow Architecture**

```mermaid
graph LR
    ValidationFailure["Validation failure"] --> ValError["ValError enum"]
    
    ValError --> LineErrors["LineErrors variant<br/>Vec&lt;ValLineError&gt;"]
    ValError --> InternalErr["InternalErr<br/>PyErr"]
    ValError --> Omit["Omit<br/>Skip field"]
    ValError --> UseDefault["UseDefault<br/>Use default value"]
    
    LineErrors --> ValLineError["ValLineError struct<br/>error_type + location + input"]
    
    ValLineError --> ErrorType["ErrorType enum<br/>80+ variants"]
    ValLineError --> Location["Location<br/>Path to error"]
    ValLineError --> InputValue["InputValue<br/>What was validated"]
    
    ErrorType --> Context["Context dict<br/>Error-specific data"]
    
    ValError --> |"from_val_error()"| PyLineError["PyLineError<br/>Python-exposed"]
    PyLineError --> ValidationError["ValidationError<br/>Python exception"]
```

Sources: [src/errors/validation_exception.rs:31-667](), [src/errors/types.rs:1-600]()

### ValError Enum

`ValError` is the internal Rust representation of validation errors:

```rust
pub enum ValError {
    LineErrors(Vec<ValLineError>),  // One or more validation errors
    InternalErr(PyErr),              // Python exception
    Omit,                            // Field should be omitted
    UseDefault,                      // Use default value
}
```

`LineErrors` is the most common variant, containing a vector of individual `ValLineError` instances.

Sources: [src/errors/mod.rs:1-100]()

### ValLineError

`ValLineError` represents a single validation error with three components:

| Field | Type | Purpose |
|-------|------|---------|
| `error_type` | `ErrorType` | Specific error kind (80+ variants) |
| `location` | `Location` | Path through nested structure |
| `input_value` | `InputValue` | The value that failed validation |

Sources: [src/errors/line_error.rs:1-200]()

### ErrorType Enum

The `ErrorType` enum defines all possible validation errors. Examples include:

**Common ErrorType Variants:**

| Category | Examples |
|----------|----------|
| **Type Errors** | `IntType`, `StringType`, `DictType`, `BoolType` |
| **Parsing Errors** | `IntParsing`, `FloatParsing`, `DateParsing` |
| **Constraint Errors** | `GreaterThan`, `LessThan`, `TooLong`, `TooShort` |
| **Model Errors** | `ModelType`, `Missing`, `FrozenField`, `ExtraForbidden` |
| **Custom Errors** | `CustomError`, `ValueError`, `AssertionError` |

Each variant can carry context data (e.g., `GreaterThan { gt: i64 }`).

Sources: [src/errors/types.rs:90-450]()

### ValidationError

`ValidationError` is the Python exception raised when validation fails. It exposes several methods:

| Method | Purpose | Returns |
|--------|---------|---------|
| `errors()` | Get error details | `List[Dict]` |
| `json()` | Serialize errors to JSON | `str` |
| `error_count()` | Count of errors | `int` |
| `title` | Schema title | Property |

The error dictionaries contain:
- `type`: Error type string
- `loc`: Location tuple (e.g., `('field', 0, 'nested')`)
- `msg`: Human-readable message
- `input`: The invalid input (optional)
- `ctx`: Context dictionary (optional)
- `url`: Documentation URL (optional)

Sources: [src/errors/validation_exception.rs:31-667]()

### Error Configuration

Error behavior can be configured:
- `hide_input_in_errors`: Don't include input values in error messages
- `validation_error_cause`: Add Python exception causes (3.11+)
- `PYDANTIC_ERRORS_INCLUDE_URL`: Environment variable to control URL inclusion

Sources: [src/errors/validation_exception.rs:199-245]()

## Utility Components

### TzInfo

`TzInfo` is a timezone implementation used for handling datetime objects with timezone information.

Sources: [tests/test_tzinfo.py:76-214]()

### URL and MultiHostUrl

- `Url`: Represents a URL, implemented using the Rust `url` crate
- `MultiHostUrl`: Extends URL handling to support multiple hosts (commonly used in database connection strings)

Sources: [python/pydantic_core/_pydantic_core.pyi:519-600]()

## Conclusion

The core components of pydantic-core work together to provide a high-performance validation and serialization system. The Python interface offers a user-friendly API, while the Rust implementation delivers speed and efficiency. The schema-based approach allows for flexible and composable validation rules, making pydantic-core adaptable to a wide range of use cases.

Sources: [src/lib.rs:1-132](), [python/pydantic_core/__init__.py:1-145]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/errors/types.rs](src/errors/types.rs)
- [src/errors/validation_exception.rs](src/errors/validation_exception.rs)
- [src/input/input_abstract.rs](src/input/input_abstract.rs)
- [src/input/input_json.rs](src/input/input_json.rs)
- [src/input/input_python.rs](src/input/input_python.rs)
- [src/input/input_string.rs](src/input/input_string.rs)
- [src/input/mod.rs](src/input/mod.rs)
- [src/input/return_enums.rs](src/input/return_enums.rs)
- [src/serializers/extra.rs](src/serializers/extra.rs)
- [src/serializers/infer.rs](src/serializers/infer.rs)
- [src/serializers/mod.rs](src/serializers/mod.rs)
- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/mod.rs](src/validators/mod.rs)
- [tests/test_errors.py](tests/test_errors.py)

</details>



This document traces how data flows through pydantic-core's validation and serialization pipelines. It covers the complete journey from input sources (Python objects, JSON, strings) through processing to final output or error handling.

## Overview

Pydantic-core processes data through two primary pipelines:

1. **Validation Pipeline**: Converts raw input → validated Python objects
2. **Serialization Pipeline**: Converts Python objects → output format (Python/JSON)

Both pipelines share common architectural patterns: input abstraction, schema-driven processing, and structured error handling.

## Data Flow Through Validation Pipeline

### Title: Complete Validation Data Flow

```mermaid
graph LR
    subgraph "Input Sources"
        PyObj["Bound&lt;PyAny&gt;<br/>Python objects"]
        JsonData["JsonValue<br/>JSON data"]
        StrData["StringMapping<br/>String mappings"]
    end
    
    subgraph "Input Abstraction"
        InputTrait["Input trait<br/>validate_str()<br/>validate_int()<br/>validate_dict()"]
        ValMatch["ValidationMatch&lt;T&gt;<br/>tracks Exactness"]
    end
    
    subgraph "Schema Validation"
        SchemaValidator["SchemaValidator<br/>validate_python()<br/>validate_json()<br/>validate_strings()"]
        CombinedValidator["CombinedValidator enum<br/>80+ validator types"]
        ValidationState["ValidationState<br/>Extra + recursion_guard"]
    end
    
    subgraph "Output"
        Success["Py&lt;PyAny&gt;<br/>validated output"]
        ValError["ValError<br/>LineErrors"]
        PyValidationError["ValidationError<br/>Python exception"]
    end
    
    PyObj --> InputTrait
    JsonData --> InputTrait
    StrData --> InputTrait
    
    InputTrait --> ValMatch
    ValMatch --> SchemaValidator
    
    SchemaValidator --> CombinedValidator
    ValidationState --> CombinedValidator
    
    CombinedValidator --> Success
    CombinedValidator --> ValError
    ValError --> PyValidationError
```

Sources:
- [src/validators/mod.rs:108-495]()
- [src/input/input_abstract.rs:58-183]()
- [src/input/return_enums.rs:29-60]()

### Input Sources

Three input source implementations exist, all implementing the `Input` trait:

| Input Type | Rust Type | Source File | Primary Use |
|------------|-----------|-------------|-------------|
| Python Objects | `Bound<'py, PyAny>` | [src/input/input_python.rs]() | Standard Python validation |
| JSON Data | `JsonValue<'data>` | [src/input/input_json.rs]() | JSON string validation |
| String Mappings | `StringMapping<'py>` | [src/input/input_string.rs]() | URL/query string validation |

Each implementation provides type-specific conversion logic through methods like `validate_str()`, `validate_int()`, `validate_dict()`, etc.

Sources:
- [src/input/input_python.rs:94-693]()
- [src/input/input_json.rs:47-525]()
- [src/input/input_string.rs:65-256]()

### Validation Entry Points

The `SchemaValidator` struct provides entry points for different input types:

| Method | Input Type | Purpose |
|--------|-----------|---------|
| `validate_python()` | `Bound<PyAny>` | Validate Python objects |
| `validate_json()` | `Bound<PyAny>` (bytes/str) | Parse and validate JSON |
| `validate_strings()` | `StringMapping` | Validate URL/query strings |
| `validate_assignment()` | `Bound<PyAny>` | Validate field assignment |
| `isinstance_python()` | `Bound<PyAny>` | Type checking without coercion |

All methods funnel through internal `_validate()` or `_validate_json()` methods.

Sources:
- [src/validators/mod.rs:171-203]()
- [src/validators/mod.rs:247-280]()
- [src/validators/mod.rs:284-318]()
- [src/validators/mod.rs:322-358]()

### Validation Context

The `ValidationState` struct carries context through the validation pipeline:

**Key Fields:**
- `extra: Extra` - Configuration (strict mode, from_attributes, context, field_name)
- `recursion_guard: RecursionState` - Prevents infinite recursion
- `allow_partial: PartialMode` - Supports partial JSON parsing
- `exactness: Exactness` - Tracks conversion quality (Exact/Strict/Lax)

The `Extra` struct [src/validators/mod.rs:669-722]() contains:
- `input_type: InputType` - Source type (Python/Json/String)
- `strict: Option<bool>` - Validation mode
- `from_attributes: Option<bool>` - Enable attribute-based validation
- `field_name: Option<PyString>` - Current field for error messages
- `context: Option<PyAny>` - User-provided validation context
- `self_instance: Option<PyAny>` - Model instance during `__init__`
- `cache_str: StringCacheMode` - String caching strategy

Sources:
- [src/validators/mod.rs:669-722]()
- [src/validators/validation_state.rs]()

### Input Trait Abstraction

The `Input` trait [src/input/input_abstract.rs:58-183]() provides a uniform interface for all input types:

**Core Methods:**
```
- validate_str(strict, coerce_numbers) → ValMatch<EitherString>
- validate_int(strict) → ValMatch<EitherInt>
- validate_bool(strict) → ValMatch<bool>
- validate_float(strict) → ValMatch<EitherFloat>
- validate_dict(strict) → ValResult<Self::Dict>
- validate_list(strict) → ValMatch<Self::List>
- validate_date/time/datetime(strict, ...) → ValMatch<...>
```

Each method returns a `ValidationMatch<T>` wrapping the converted value with an `Exactness` marker indicating conversion quality.

Sources:
- [src/input/input_abstract.rs:58-183]()
- [src/input/return_enums.rs:29-60]()

### ValidationMatch and Exactness

The `ValidationMatch<T>` wrapper [src/input/return_enums.rs:29-60]() tracks conversion quality:

| Exactness Level | Meaning | Example |
|----------------|---------|---------|
| `Exact` | No conversion needed | Python `int` for int schema |
| `Strict` | Subclass or equivalent | `bool` (subclass of int) for int |
| `Lax` | Required type conversion | String `"42"` → int in lax mode |

This tracking enables union validators to select the most precise match when multiple schemas could succeed. The `unpack()` method [src/input/return_enums.rs:52-55]() updates the `ValidationState.exactness` field as validation progresses.

Sources:
- [src/input/return_enums.rs:29-60]()
- [src/validators/validation_state.rs]()

### Validator Dispatch

The `CombinedValidator` enum [src/validators/mod.rs:744-844]() uses `enum_dispatch` for zero-cost polymorphism across 80+ validator types:

**Major Validator Categories:**
- Primitives: `Int`, `Str`, `Bool`, `Float`, `Bytes`, `Decimal`
- Collections: `List`, `Dict`, `Set`, `Tuple`, `FrozenSet`
- Structures: `TypedDict`, `Model`, `Dataclass`, `ModelFields`
- Logic: `Union`, `TaggedUnion`, `Chain`, `Nullable`, `WithDefault`
- Functions: `FunctionBefore`, `FunctionAfter`, `FunctionWrap`, `FunctionPlain`
- Special: `DefinitionRef`, `Literal`, `Enum`, `Any`

The `Validator` trait [src/validators/mod.rs:848-885]() defines:
```rust
fn validate(py, input: &impl Input, state: &mut ValidationState) → ValResult<Py<PyAny>>
fn validate_assignment(py, obj, field_name, field_value, state) → ValResult<Py<PyAny>>
fn default_value(py, outer_loc, state) → ValResult<Option<Py<PyAny>>>
fn get_name() → &str
```

Sources:
- [src/validators/mod.rs:744-844]()
- [src/validators/mod.rs:848-885]()
- [src/validators/mod.rs:535-665]()

### Validation Execution Flow

#### Title: Validation Recursive Descent

```mermaid
graph TB
    SchemaValidator["SchemaValidator._validate()"] --> State["Create ValidationState"]
    State --> RootValidator["CombinedValidator.validate()"]
    
    RootValidator --> CheckType{"Validator Type?"}
    
    CheckType -->|"Primitive"| DirectConv["input.validate_int()<br/>input.validate_str()<br/>etc."]
    CheckType -->|"Collection"| IterValidate["Iterate elements<br/>recursive validate()"]
    CheckType -->|"Structure"| FieldValidate["Validate each field<br/>recursive validate()"]
    CheckType -->|"Union"| TryBranches["Try each branch<br/>select by exactness"]
    CheckType -->|"Function"| CallPython["Call Python function<br/>convert_err()"]
    
    DirectConv --> Success["Return Py&lt;PyAny&gt;"]
    IterValidate --> Success
    FieldValidate --> Success
    TryBranches --> Success
    CallPython --> Success
    
    DirectConv --> Error["Return ValError"]
    IterValidate --> Error
    FieldValidate --> Error
    TryBranches --> Error
    CallPython --> Error
```

The validation process uses recursive descent through the validator tree. Each validator calls `validate()` on child validators, accumulating results or errors.

Sources:
- [src/validators/mod.rs:418-449]()
- [src/validators/mod.rs:451-482]()

### Function Validator Integration

Function validators integrate Python code into the validation pipeline via `convert_err()` [src/validators/function.rs:507-528]():

| Validator Type | Execution Order | Code Reference |
|---------------|----------------|----------------|
| `FunctionBeforeValidator` | function → inner validator | [src/validators/function.rs:84-156]() |
| `FunctionAfterValidator` | inner validator → function | [src/validators/function.rs:158-230]() |
| `FunctionPlainValidator` | function only | [src/validators/function.rs:232-292]() |
| `FunctionWrapValidator` | function controls validator call | [src/validators/function.rs:294-417]() |

Python exceptions are converted to `ValError`:
- `ValueError`/`PydanticCustomError` → validation error
- `AssertionError` → assertion error
- `PydanticOmit` → `ValError::Omit`
- `PydanticUseDefault` → `ValError::UseDefault`
- Other exceptions → `ValError::InternalErr`

Sources:
- [src/validators/function.rs:84-417]()
- [src/validators/function.rs:507-528]()

### Error Flow

#### Title: Error Conversion Pipeline

```mermaid
graph LR
    subgraph "Rust Error Types"
        ValError["ValError enum"]
        LineErrors["LineErrors(Vec&lt;ValLineError&gt;)"]
        InternalErr["InternalErr(PyErr)"]
        Omit["Omit signal"]
        UseDefault["UseDefault signal"]
    end
    
    subgraph "Python Error Type"
        ValLineError["ValLineError<br/>- ErrorType<br/>- Location<br/>- InputValue"]
        PyLineError["PyLineError<br/>Python-facing"]
        ValidationError["ValidationError<br/>- line_errors: Vec&lt;PyLineError&gt;<br/>- title<br/>- input_type"]
    end
    
    subgraph "Output Formats"
        ErrorsDict[".errors() → List[Dict]"]
        ErrorsJson[".json() → str"]
        ErrorsStr[".__str__() → formatted"]
    end
    
    ValError --> LineErrors
    ValError --> InternalErr
    ValError --> Omit
    ValError --> UseDefault
    
    LineErrors --> ValLineError
    ValLineError --> PyLineError
    PyLineError --> ValidationError
    
    ValidationError --> ErrorsDict
    ValidationError --> ErrorsJson
    ValidationError --> ErrorsStr
```

The `ValidationError.from_val_error()` [src/errors/validation_exception.rs:51-94]() converts Rust errors to Python:
1. `ValError::LineErrors` → collect into `Vec<PyLineError>`
2. Create `ValidationError` with title, input_type, hide_input
3. Optionally add exception cause chain (Python 3.11+)
4. Return as `PyErr`

Sources:
- [src/errors/validation_exception.rs:31-252]()
- [src/validators/mod.rs:484-494]()

## Putting It All Together

The complete validation flow combines these components into a cohesive process:

```mermaid
sequenceDiagram
    participant Client
    participant SchemaValidator
    participant Input as Input System
    participant Validator as CombinedValidator
    participant ValidationState
    
    Client->>SchemaValidator: validate_python/json/strings(input)
    SchemaValidator->>ValidationState: create state with extra, recursion_guard
    SchemaValidator->>Input: pass input to _validate()
    Input->>Validator: validate(input, state)
    
    alt Complex validator (e.g., Model)
        Validator->>Validator: recursive validation
    else Function validator
        Validator->>Validator: call Python function
    else Simple validator
        Validator->>Input: type conversion
    end
    
    alt Success
        Validator-->>SchemaValidator: return validated value
        SchemaValidator-->>Client: return Python object
    else Error
        Validator-->>SchemaValidator: return ValError
        SchemaValidator-->>Client: raise ValidationError
    end
```

This integrated flow enables the flexible, powerful validation system that underpins pydantic's capabilities, allowing for strict type validation with configurable leniency, complex nested validation, and custom validation logic.

Sources:
- [src/validators/mod.rs:386-414]() - `_validate` method
- [src/validators/mod.rs:417-445]() - `_validate_json` method

## Summary

The validation flow in pydantic-core is a sophisticated system that:

1. Receives input through one of several entry points
2. Processes it through the abstracted input system
3. Maintains validation state throughout the process
4. Dispatches to appropriate validators based on schema
5. Handles special cases like models and function validators
6. Manages errors and provides detailed feedback
7. Returns validated data in the expected format

This architecture enables pydantic's powerful validation capabilities while maintaining high performance through its Rust implementation.

---

# Page: Schema System

# Schema System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pydantic_core/__init__.py](python/pydantic_core/__init__.py)
- [python/pydantic_core/_pydantic_core.pyi](python/pydantic_core/_pydantic_core.pyi)
- [python/pydantic_core/core_schema.py](python/pydantic_core/core_schema.py)
- [src/serializers/config.rs](src/serializers/config.rs)
- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/mod.rs](src/validators/mod.rs)
- [tests/benchmarks/test_micro_benchmarks.py](tests/benchmarks/test_micro_benchmarks.py)
- [tests/test_schema_functions.py](tests/test_schema_functions.py)

</details>



The schema system is pydantic-core's declarative specification language for defining validation and serialization rules. Schemas are defined as nested Python dictionaries (TypedDicts) and compiled into optimized Rust validators. This system provides the foundation for Pydantic v2+ models, enabling users to specify data validation rules programmatically that are then transformed into high-performance validation code.

For details on the Python DSL for defining schemas, see [Schema Definition](#3.1). For a catalog of all available schema types, see [Schema Types](#3.2). For the internal compilation process, see [Schema Compilation](#3.3).

## Schema Representations

Schemas exist in two distinct forms within the system:

**Python Layer**: Schemas are `CoreSchema` TypedDict instances defined in [python/pydantic_core/core_schema.py](). A `CoreSchema` is a discriminated union of 80+ specific schema types (e.g., `IntSchema`, `StrSchema`, `ModelSchema`), each with a required `type` field that acts as the discriminator. These TypedDicts are plain Python dictionaries that describe validation requirements declaratively.

**Rust Layer**: During instantiation of `SchemaValidator`, Python schemas are compiled into a tree of `CombinedValidator` enum instances in [src/validators/mod.rs:745-844](). Each variant of `CombinedValidator` corresponds to a schema type and implements the `Validator` trait. This compiled representation enables zero-cost dispatch via `enum_dispatch` and recursive validation through the validator tree.

```mermaid
graph LR
    subgraph "Python Layer"
        CS["CoreSchema<br/>(TypedDict)"]
        FUNCS["core_schema functions<br/>int_schema(), str_schema(),<br/>model_schema(), etc."]
    end
    
    subgraph "Rust Layer"
        CV["CombinedValidator<br/>(enum)"]
        VARIANTS["Validator variants<br/>Int, Str, Model,<br/>TypedDict, Union, etc."]
    end
    
    FUNCS --> CS
    CS -->|"SchemaValidator.__new__"| CV
    CV --> VARIANTS
    
    style CS fill:#e1f5ff
    style CV fill:#e1ffe1
```

**Sources**: [python/pydantic_core/core_schema.py:1-200](), [src/validators/mod.rs:745-844]()

## Schema Lifecycle

The schema system operates in three distinct phases:

```mermaid
graph TB
    subgraph "Phase 1: Definition"
        USER["User Code"]
        SCHEMA_FUNC["core_schema.int_schema()<br/>core_schema.model_schema()<br/>core_schema.union_schema()"]
        TYPED_DICT["CoreSchema TypedDict<br/>{'type': 'int', 'gt': 0}"]
        
        USER --> SCHEMA_FUNC
        SCHEMA_FUNC --> TYPED_DICT
    end
    
    subgraph "Phase 2: Compilation"
        SV_NEW["SchemaValidator.__new__()"]
        BUILD_BASE["build_validator_base()"]
        VALIDATOR_MATCH["validator_match! macro"]
        BUILD_TRAIT["BuildValidator::build()"]
        DEF_BUILDER["DefinitionsBuilder"]
        CV_TREE["CombinedValidator tree"]
        DEFS_MAP["Definitions map"]
        
        TYPED_DICT --> SV_NEW
        SV_NEW --> BUILD_BASE
        BUILD_BASE --> VALIDATOR_MATCH
        VALIDATOR_MATCH --> BUILD_TRAIT
        BUILD_TRAIT --> DEF_BUILDER
        DEF_BUILDER --> CV_TREE
        DEF_BUILDER --> DEFS_MAP
    end
    
    subgraph "Phase 3: Runtime"
        SV["SchemaValidator instance"]
        VAL_PY["validate_python()"]
        VAL_JSON["validate_json()"]
        VAL_STR["validate_strings()"]
        VAL_ASSIGN["validate_assignment()"]
        
        CV_TREE --> SV
        DEFS_MAP --> SV
        SV --> VAL_PY
        SV --> VAL_JSON
        SV --> VAL_STR
        SV --> VAL_ASSIGN
    end
    
    style TYPED_DICT fill:#e1f5ff
    style CV_TREE fill:#e1ffe1
    style SV fill:#ffe1e1
```

**Sources**: [python/pydantic_core/core_schema.py:1-100](), [src/validators/mod.rs:133-168](), [src/validators/mod.rs:535-665]()

### Phase 1: Definition

Users construct schemas by calling functions from the `core_schema` module, such as `int_schema()`, `str_schema()`, or `model_schema()`. Each function returns a TypedDict with a `type` discriminator field and type-specific configuration:

```python
# Example schema definitions
int_schema(gt=0, le=100)
# Returns: {'type': 'int', 'gt': 0, 'le': 100}

model_schema(
    cls=MyModel,
    schema=model_fields_schema(fields={...})
)
# Returns: {'type': 'model', 'cls': MyModel, 'schema': {...}}
```

Schemas can be nested arbitrarily, creating tree structures that represent complex validation requirements.

**Sources**: [python/pydantic_core/core_schema.py:628-673](), [tests/test_schema_functions.py:49-315]()

### Phase 2: Compilation

When `SchemaValidator(schema)` is instantiated, the compilation process begins:

1. **Entry Point**: `SchemaValidator.__new__()` [src/validators/mod.rs:133-168]() receives the Python schema dictionary
2. **Base Builder**: Calls `build_validator_base()` [src/validators/mod.rs:535-541]() with a fresh `DefinitionsBuilder`
3. **Type Dispatch**: The `validator_match!` macro [src/validators/mod.rs:521-531]() matches on the `type` field and dispatches to the appropriate validator builder
4. **Specific Builder**: Each schema type has a `BuildValidator` implementation that constructs the appropriate `CombinedValidator` variant
5. **Recursion Handling**: `DefinitionsBuilder` manages recursive schemas by tracking refs and deferring resolution
6. **Tree Construction**: The result is a `Arc<CombinedValidator>` tree ready for validation

```mermaid
graph TD
    DICT["Schema Dict<br/>{'type': 'model', 'schema': {...}}"]
    GET_TYPE["Extract 'type' field"]
    DISPATCH["validator_match! macro"]
    
    BUILD_MODEL["ModelValidator::build()"]
    BUILD_INT["IntValidator::build()"]
    BUILD_STR["StrValidator::build()"]
    BUILD_OTHER["...other validators..."]
    
    COMBINED["Arc&lt;CombinedValidator&gt;"]
    
    DICT --> GET_TYPE
    GET_TYPE --> DISPATCH
    DISPATCH --> BUILD_MODEL
    DISPATCH --> BUILD_INT
    DISPATCH --> BUILD_STR
    DISPATCH --> BUILD_OTHER
    
    BUILD_MODEL --> COMBINED
    BUILD_INT --> COMBINED
    BUILD_STR --> COMBINED
    BUILD_OTHER --> COMBINED
    
    style DICT fill:#e1f5ff
    style COMBINED fill:#e1ffe1
```

**Sources**: [src/validators/mod.rs:497-665]()

### Phase 3: Runtime

The compiled `SchemaValidator` provides multiple entry points for validation:

- `validate_python(input)` - Validate Python objects [src/validators/mod.rs:172-204]()
- `validate_json(input)` - Validate JSON strings directly [src/validators/mod.rs:248-281]()
- `validate_strings(input)` - Validate string-based inputs (e.g., URL parameters) [src/validators/mod.rs:285-319]()
- `validate_assignment(obj, field_name, field_value)` - Validate field assignment on existing instances [src/validators/mod.rs:323-359]()

All methods traverse the `CombinedValidator` tree, calling `Validator::validate()` recursively on child validators while maintaining state in `ValidationState`.

**Sources**: [src/validators/mod.rs:172-359]()

## Core Components

### SchemaValidator

The `SchemaValidator` class is the main public API for validation [src/validators/mod.rs:108-415](). It contains:

| Field | Type | Purpose |
|-------|------|---------|
| `validator` | `Arc<CombinedValidator>` | Root of the compiled validator tree |
| `definitions` | `Definitions<Arc<CombinedValidator>>` | Map of named schema references for recursive schemas |
| `py_schema` | `Py<PyAny>` | Original Python schema (for pickling) |
| `py_config` | `Option<Py<PyDict>>` | Configuration dictionary |
| `title` | `Py<PyAny>` | Schema title for error messages |
| `hide_input_in_errors` | `bool` | Config flag |
| `validation_error_cause` | `bool` | Config flag |
| `cache_str` | `StringCacheMode` | String caching mode |

**Sources**: [src/validators/mod.rs:108-122]()

### BuildValidator Trait

The `BuildValidator` trait defines the interface for converting Python schema dictionaries into Rust validators [src/validators/mod.rs:497-507]():

```rust
pub trait BuildValidator: Sized {
    const EXPECTED_TYPE: &'static str;
    
    fn build(
        schema: &Bound<'_, PyDict>,
        config: Option<&Bound<'_, PyDict>>,
        definitions: &mut DefinitionsBuilder<Arc<CombinedValidator>>,
    ) -> PyResult<Arc<CombinedValidator>>;
}
```

Each validator type (e.g., `IntValidator`, `ModelValidator`) implements this trait. The `EXPECTED_TYPE` constant matches the schema's `type` field.

**Sources**: [src/validators/mod.rs:497-507]()

### CombinedValidator Enum

The `CombinedValidator` enum [src/validators/mod.rs:745-844]() is a large enum containing all 80+ validator types. It uses `enum_dispatch` for zero-cost abstraction, enabling all validators to implement the `Validator` trait without vtable overhead:

```rust
#[derive(Debug)]
#[enum_dispatch(PyGcTraverse)]
pub enum CombinedValidator {
    TypedDict(typed_dict::TypedDictValidator),
    Union(union::UnionValidator),
    Model(model::ModelValidator),
    Int(int::IntValidator),
    Str(string::StrValidator),
    // ... 75+ more variants
}
```

**Sources**: [src/validators/mod.rs:745-844]()

### Validator Trait

All validators must implement the `Validator` trait [src/validators/mod.rs:849-885]():

```rust
pub trait Validator: Send + Sync + Debug {
    fn validate<'py>(
        &self,
        py: Python<'py>,
        input: &(impl Input<'py> + ?Sized),
        state: &mut ValidationState<'_, 'py>,
    ) -> ValResult<Py<PyAny>>;
    
    fn default_value<'py>(...) -> ValResult<Option<Py<PyAny>>> { ... }
    fn validate_assignment<'py>(...) -> ValResult<Py<PyAny>> { ... }
    fn get_name(&self) -> &str;
}
```

**Sources**: [src/validators/mod.rs:849-885]()

### DefinitionsBuilder

The `DefinitionsBuilder` manages recursive schema definitions. When a schema contains `definition_reference_schema(schema_ref='MyModel')`, the builder:

1. Tracks the reference by name
2. Defers building the referenced schema until needed
3. Builds the `Definitions` map that the validator uses to resolve references at runtime

This enables self-referential schemas like recursive tree structures. The builder is passed through the entire compilation process via mutable reference to all `BuildValidator::build()` calls.

**Sources**: [src/validators/mod.rs:14](), [src/validators/mod.rs:136-139]()

## Schema Type Categories

Schemas are organized into several logical categories:

| Category | Examples | Description |
|----------|----------|-------------|
| **Primitives** | `int`, `str`, `bool`, `float`, `bytes`, `none` | Basic scalar types with constraints |
| **Collections** | `list`, `dict`, `set`, `tuple`, `frozenset` | Container types with item schemas |
| **Structures** | `typed_dict`, `model`, `model_fields`, `dataclass` | Complex object structures with named fields |
| **Logic** | `union`, `nullable`, `chain`, `with_default` | Combinators and control flow |
| **Functions** | `function-before`, `function-after`, `function-wrap`, `function-plain` | Custom validation functions |
| **Recursive** | `definitions`, `definition-ref` | Self-referential schemas |
| **Temporal** | `date`, `time`, `datetime`, `timedelta` | Date and time types |
| **Special** | `literal`, `enum`, `is-instance`, `callable`, `url`, `uuid` | Specialized validators |

For a complete catalog, see [Schema Types](#3.2).

**Sources**: [python/pydantic_core/core_schema.py:523-2000](), [src/validators/mod.rs:569-663]()

## Function Validators

Function validators enable custom validation logic by wrapping Python callables. Four types are available [src/validators/function.rs:1-587]():

```mermaid
graph LR
    subgraph "function-before"
        FB_IN["input"]
        FB_FUNC["Python function"]
        FB_VAL["Inner validator"]
        FB_OUT["output"]
        
        FB_IN --> FB_FUNC
        FB_FUNC --> FB_VAL
        FB_VAL --> FB_OUT
    end
    
    subgraph "function-after"
        FA_IN["input"]
        FA_VAL["Inner validator"]
        FA_FUNC["Python function"]
        FA_OUT["output"]
        
        FA_IN --> FA_VAL
        FA_VAL --> FA_FUNC
        FA_FUNC --> FA_OUT
    end
    
    subgraph "function-wrap"
        FW_IN["input"]
        FW_FUNC["Python function<br/>(with handler)"]
        FW_OUT["output"]
        
        FW_IN --> FW_FUNC
        FW_FUNC --> FW_OUT
    end
    
    subgraph "function-plain"
        FP_IN["input"]
        FP_FUNC["Python function"]
        FP_OUT["output"]
        
        FP_IN --> FP_FUNC
        FP_FUNC --> FP_OUT
    end
```

- **function-before**: Transform input before validation [src/validators/function.rs:84-156]()
- **function-after**: Transform output after validation [src/validators/function.rs:158-230]()
- **function-wrap**: Full control with access to inner validator via handler [src/validators/function.rs:294-417]()
- **function-plain**: Replace validation entirely [src/validators/function.rs:232-292]()

Each function can optionally receive a `ValidationInfo` parameter containing context, config, field_name, and mode [src/validators/function.rs:530-565]().

**Sources**: [src/validators/function.rs:1-587](), [python/pydantic_core/core_schema.py:114-145]()

## Configuration

Schema behavior is controlled by `CoreConfig` [python/pydantic_core/core_schema.py:43-124](), a TypedDict with configuration options:

| Config Key | Default | Purpose |
|------------|---------|---------|
| `strict` | `False` | Enable strict type checking |
| `extra_fields_behavior` | - | How to handle extra fields: `'allow'`, `'forbid'`, `'ignore'` |
| `from_attributes` | `False` | Validate objects by extracting attributes |
| `validate_default` | `False` | Validate default values |
| `revalidate_instances` | `'never'` | When to revalidate model instances |
| `str_strip_whitespace` | - | Strip whitespace from strings |
| `str_to_lower`/`str_to_upper` | - | Case transformation |
| `allow_inf_nan` | `True` | Allow infinity/NaN in floats |
| `cache_strings` | `True` | Cache strings during validation |
| `regex_engine` | `'rust-regex'` | Regex engine: `'rust-regex'` or `'python-re'` |

Configuration is passed to `SchemaValidator(schema, config=...)` and affects all validators in the tree.

**Sources**: [python/pydantic_core/core_schema.py:43-124]()

## Related Pages

- [Schema Definition](#3.1) - The Python `core_schema` module and its functions
- [Schema Types](#3.2) - Complete catalog of all 80+ schema types with examples
- [Schema Compilation](#3.3) - Internal details of the compilation process, `BuildValidator` implementations, and `DefinitionsBuilder`

For information about how compiled validators execute at runtime, see [Validators](#5). For serialization schemas, see [Custom Serializers](#7.4).

---

# Page: Schema Definition

# Schema Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pydantic_core/__init__.py](python/pydantic_core/__init__.py)
- [python/pydantic_core/_pydantic_core.pyi](python/pydantic_core/_pydantic_core.pyi)
- [python/pydantic_core/core_schema.py](python/pydantic_core/core_schema.py)
- [src/serializers/config.rs](src/serializers/config.rs)
- [tests/benchmarks/test_micro_benchmarks.py](tests/benchmarks/test_micro_benchmarks.py)
- [tests/test_schema_functions.py](tests/test_schema_functions.py)

</details>



This page documents the `core_schema` Python module and its functions for defining validation schemas programmatically. The schema definition layer provides a declarative API for constructing schemas that are later compiled into Rust validators (see [Schema Compilation](#3.3)). For a complete catalog of available schema types, see [Schema Types](#3.2).

**Related Pages:**
- For information about how schemas are compiled into validators, see [Schema Compilation](#3.3)
- For the complete catalog of 80+ schema types, see [Schema Types](#3.2)
- For details about the validation execution, see [Validators](#5)

## Schema Structure

Schemas in pydantic-core are defined as TypedDict objects with a `'type'` discriminator field. This design allows schemas to be constructed in pure Python and passed to Rust for compilation without requiring Rust-specific types in the Python API.

```mermaid
graph TB
    subgraph "Schema Definition (Python)"
        USER["User Code"]
        FACTORY["Schema Factory Functions<br/>int_schema()<br/>str_schema()<br/>model_schema()"]
        TYPEDDICT["CoreSchema TypedDict<br/>{'type': 'int', 'strict': True, ...}"]
        VALIDATOR["SchemaValidator(schema)"]
    end
    
    subgraph "Common Schema Fields"
        TYPE["'type': Required[Literal[...]]<br/>Discriminator field"]
        REF["'ref': str<br/>Unique identifier for definitions"]
        METADATA["'metadata': dict[str, Any]<br/>User-defined data"]
        SER["'serialization': SerSchema<br/>Custom serialization behavior"]
        STRICT["'strict': bool<br/>Type-specific constraints"]
    end
    
    USER --> FACTORY
    FACTORY --> TYPEDDICT
    TYPEDDICT --> VALIDATOR
    
    TYPEDDICT -.contains.-> TYPE
    TYPEDDICT -.contains.-> REF
    TYPEDDICT -.contains.-> METADATA
    TYPEDDICT -.contains.-> SER
    TYPEDDICT -.contains.-> STRICT
    
    style TYPEDDICT fill:#e1f5ff
    style TYPE fill:#ffe1e1
```

**Schema Structure - TypedDict Design**

**Sources:** [python/pydantic_core/core_schema.py:523-579]()

### Core Schema Fields

All schema types share a common structure with optional fields:

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `Required[Literal[...]]` | Discriminator identifying the schema type (e.g., `'int'`, `'str'`, `'model'`) |
| `ref` | `str` | Optional unique identifier for referencing this schema in definitions |
| `metadata` | `dict[str, Any]` | User-defined metadata, not used by pydantic-core |
| `serialization` | `SerSchema` | Optional custom serialization behavior |
| `strict` | `bool` | Type-specific strict mode override |

Additional fields vary by schema type. For example, `IntSchema` includes constraint fields like `multiple_of`, `le`, `ge`, `lt`, `gt`.

**Sources:** [python/pydantic_core/core_schema.py:523-579](), [python/pydantic_core/core_schema.py:615-673]()

## Schema Factory Functions

The `core_schema` module provides factory functions for constructing schema TypedDicts. These functions follow a consistent pattern: they accept type-specific parameters and optional common parameters, returning a properly structured TypedDict.

```mermaid
graph LR
    subgraph "Factory Function Pattern"
        PARAMS["Function Parameters<br/>• Type-specific constraints<br/>• strict: bool | None<br/>• ref: str | None<br/>• metadata: dict | None<br/>• serialization: SerSchema | None"]
        IMPL["_dict_not_none() helper<br/>Filters out None values"]
        SCHEMA["CoreSchema TypedDict<br/>{'type': '...', ...}"]
    end
    
    PARAMS --> IMPL
    IMPL --> SCHEMA
    
    subgraph "Example Functions"
        INT["int_schema(multiple_of, le, ge, lt, gt, strict, ref, metadata, serialization)"]
        STR["str_schema(pattern, max_length, min_length, strip_whitespace, to_lower, to_upper, regex_engine, strict, coerce_numbers_to_str, ref, metadata, serialization)"]
        LIST["list_schema(items_schema, min_length, max_length, strict, ref, metadata, serialization)"]
        MODEL["model_schema(cls, schema, config, custom_init, root_model, post_init, revalidate_instances, ser_json_schema_str, frozen, slots, ref, metadata, serialization)"]
    end
    
    INT --> PARAMS
    STR --> PARAMS
    LIST --> PARAMS
    MODEL --> PARAMS
    
    style SCHEMA fill:#e1ffe1
```

**Schema Factory Functions - Creation Pattern**

**Sources:** [python/pydantic_core/core_schema.py:628-673](), [python/pydantic_core/core_schema.py:873-932](), [python/pydantic_core/core_schema.py:1734-1761]()

### Example: Creating Schemas

```python
# Simple type schemas
int_schema = core_schema.int_schema(ge=0, le=100)
# Returns: {'type': 'int', 'ge': 0, 'le': 100}

str_schema = core_schema.str_schema(min_length=1, max_length=50, strip_whitespace=True)
# Returns: {'type': 'str', 'min_length': 1, 'max_length': 50, 'strip_whitespace': True}

# Collection schemas
list_schema = core_schema.list_schema(
    items_schema=core_schema.int_schema(),
    min_length=1
)
# Returns: {'type': 'list', 'items_schema': {'type': 'int'}, 'min_length': 1}

# Model schemas
class MyModel:
    __slots__ = '__dict__', '__pydantic_fields_set__', '__pydantic_extra__', '__pydantic_private__'

model_schema = core_schema.model_schema(
    cls=MyModel,
    schema=core_schema.model_fields_schema(
        fields={
            'name': core_schema.model_field(schema=core_schema.str_schema()),
            'age': core_schema.model_field(schema=core_schema.int_schema(ge=0))
        }
    )
)
```

**Sources:** [python/pydantic_core/core_schema.py:628-673](), [python/pydantic_core/core_schema.py:1734-1761](), [tests/benchmarks/test_micro_benchmarks.py:46-64]()

### Helper Function: `_dict_not_none`

The internal `_dict_not_none()` helper function filters out `None` values from schema dictionaries, ensuring only explicitly set parameters are included in the schema. This reduces schema size and leverages Rust-side defaults.

**Sources:** [python/pydantic_core/core_schema.py:334-341]()

## Configuration System

Configuration in pydantic-core operates at two levels: global configuration via `CoreConfig` and schema-specific overrides.

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        GLOBAL["CoreConfig TypedDict<br/>Global validation/serialization settings"]
        SCHEMA["Schema-level overrides<br/>e.g., strict: bool in IntSchema"]
        RUNTIME["Runtime overrides<br/>validate_python(strict=True)"]
    end
    
    subgraph "CoreConfig Fields"
        VALIDATION["Validation Settings<br/>• strict: bool<br/>• extra_fields_behavior<br/>• from_attributes<br/>• validate_default<br/>• revalidate_instances"]
        STRING["String Settings<br/>• str_max_length<br/>• str_min_length<br/>• str_strip_whitespace<br/>• str_to_lower/upper<br/>• cache_strings<br/>• regex_engine"]
        SERIALIZATION["Serialization Settings<br/>• ser_json_timedelta<br/>• ser_json_bytes<br/>• ser_json_inf_nan<br/>• serialize_by_alias<br/>• ser_json_temporal"]
        VALIDATION_EXTRA["Validation Extras<br/>• validation_error_cause<br/>• hide_input_in_errors<br/>• coerce_numbers_to_str<br/>• allow_inf_nan<br/>• validate_by_alias/name"]
    end
    
    GLOBAL --> SCHEMA
    SCHEMA --> RUNTIME
    
    GLOBAL -.contains.-> VALIDATION
    GLOBAL -.contains.-> STRING
    GLOBAL -.contains.-> SERIALIZATION
    GLOBAL -.contains.-> VALIDATION_EXTRA
    
    style GLOBAL fill:#e1f5ff
    style RUNTIME fill:#ffe1e1
```

**Configuration System - Hierarchy and Options**

**Sources:** [python/pydantic_core/core_schema.py:43-123]()

### CoreConfig Structure

`CoreConfig` is a TypedDict with optional fields controlling validation and serialization behavior:

| Category | Fields | Description |
|----------|--------|-------------|
| **Validation Mode** | `strict`, `revalidate_instances` | Control type coercion and instance revalidation |
| **Extra Fields** | `extra_fields_behavior`, `typed_dict_total` | Handle extra fields in models/typed dicts |
| **Attributes** | `from_attributes`, `loc_by_alias` | Control attribute extraction and error location |
| **String Processing** | `str_max_length`, `str_min_length`, `str_strip_whitespace`, `str_to_lower`, `str_to_upper` | Global string constraints and transformations |
| **Serialization** | `ser_json_timedelta`, `ser_json_bytes`, `ser_json_inf_nan`, `serialize_by_alias`, `ser_json_temporal` | Control JSON serialization formats |
| **Validation Extras** | `validate_default`, `validation_error_cause`, `hide_input_in_errors`, `coerce_numbers_to_str`, `cache_strings`, `regex_engine`, `validate_by_alias`, `validate_by_name`, `url_preserve_empty_path` | Additional validation behaviors |
| **Float Handling** | `allow_inf_nan` | Control infinity and NaN handling |

**Sources:** [python/pydantic_core/core_schema.py:43-123]()

### Configuration Usage Example

```python
from pydantic_core import SchemaValidator, core_schema

# Global configuration
config = {
    'strict': True,
    'extra_fields_behavior': 'forbid',
    'str_strip_whitespace': True,
    'ser_json_timedelta': 'float'
}

schema = core_schema.model_schema(
    cls=MyModel,
    schema=core_schema.model_fields_schema(fields={...})
)

# Config applies to entire validator
validator = SchemaValidator(schema, config=config)

# Runtime override
result = validator.validate_python(data, strict=False)
```

**Sources:** [python/pydantic_core/_pydantic_core.pyi:76-83](), [python/pydantic_core/_pydantic_core.pyi:90-130]()

## Serialization Schemas

Serialization schemas (`SerSchema`) customize how validated data is serialized. They are attached to core schemas via the `serialization` field.

```mermaid
graph TB
    subgraph "SerSchema Types"
        SIMPLE["SimpleSerSchema<br/>{'type': 'int' | 'str' | ...}<br/>Type hint for inference"]
        PLAIN["PlainSerializerFunctionSerSchema<br/>{'type': 'function-plain'}<br/>Custom function"]
        WRAP["WrapSerializerFunctionSerSchema<br/>{'type': 'function-wrap'}<br/>Wrap default serialization"]
        FORMAT["FormatSerSchema<br/>{'type': 'format'}<br/>Python format string"]
        TOSTRING["ToStringSerSchema<br/>{'type': 'to-string'}<br/>Use __str__()"]
        MODEL["ModelSerSchema<br/>{'type': 'model'}<br/>Model dict serialization"]
    end
    
    subgraph "WhenUsed Modes"
        ALWAYS["'always'<br/>Always apply"]
        UNLESS_NONE["'unless-none'<br/>Skip if None"]
        JSON["'json'<br/>JSON mode only"]
        JSON_UNLESS_NONE["'json-unless-none'<br/>JSON mode unless None"]
    end
    
    PLAIN -.has.-> ALWAYS
    WRAP -.has.-> ALWAYS
    FORMAT -.has.-> JSON_UNLESS_NONE
    TOSTRING -.has.-> JSON_UNLESS_NONE
    
    style PLAIN fill:#e1ffe1
    style WRAP fill:#ffe1e1
    style MODEL fill:#e1f5ff
```

**Serialization Schema Types and When-Used Modes**

**Sources:** [python/pydantic_core/core_schema.py:263-472]()

### SerSchema Types Overview

| Type | Purpose | Key Fields |
|------|---------|-----------|
| `SimpleSerSchema` | Type hint for inference-based serialization | `type: ExpectedSerializationTypes` |
| `PlainSerializerFunctionSerSchema` | Custom serialization function | `function`, `is_field_serializer`, `info_arg`, `return_schema`, `when_used` |
| `WrapSerializerFunctionSerSchema` | Wrap default serialization with custom logic | `function`, `schema`, `return_schema`, `when_used` |
| `FormatSerSchema` | Use Python's `format()` method | `formatting_string`, `when_used` |
| `ToStringSerSchema` | Use `__str__()` method | `when_used` |
| `ModelSerSchema` | Serialize model using schema | `cls`, `schema` |

**Sources:** [python/pydantic_core/core_schema.py:263-472]()

### WhenUsed Modes

The `when_used` field controls when serialization functions are applied:

- `'always'`: Always apply the serializer
- `'unless-none'`: Apply unless the value is `None`
- `'json'`: Apply only when serializing to JSON
- `'json-unless-none'`: Apply when serializing to JSON and value is not `None`

**Sources:** [python/pydantic_core/core_schema.py:292-300]()

### Serialization Example

```python
def custom_serializer(value: int) -> str:
    return f"Value: {value}"

schema = core_schema.int_schema(
    serialization=core_schema.plain_serializer_function_ser_schema(
        custom_serializer,
        return_schema=core_schema.str_schema(),
        when_used='json'
    )
)
```

**Sources:** [python/pydantic_core/core_schema.py:312-341]()

## Helper Types and Protocols

The `core_schema` module defines several protocol types used during validation and serialization to provide context and metadata.

```mermaid
graph TB
    subgraph "Validation Context"
        VALINFO["ValidationInfo Protocol<br/>• context: Any<br/>• config: CoreConfig | None<br/>• mode: Literal['python', 'json']<br/>• data: dict[str, Any]<br/>• field_name: str | None"]
    end
    
    subgraph "Serialization Context"
        SERINFO["SerializationInfo Protocol<br/>• include: IncExCall<br/>• exclude: IncExCall<br/>• context: Any<br/>• mode: Literal['python', 'json']<br/>• by_alias: bool<br/>• exclude_unset: bool<br/>• exclude_defaults: bool<br/>• exclude_none: bool<br/>• exclude_computed_fields: bool<br/>• serialize_as_any: bool<br/>• round_trip: bool"]
        FIELDSERINFO["FieldSerializationInfo Protocol<br/>Extends SerializationInfo<br/>• field_name: str"]
    end
    
    subgraph "Usage"
        VALIDATORS["Validator Functions<br/>with_info_plain_validator_function<br/>with_info_before_validator_function<br/>with_info_after_validator_function<br/>with_info_wrap_validator_function"]
        SERIALIZERS["Serializer Functions<br/>PlainSerializerFunctionSerSchema<br/>WrapSerializerFunctionSerSchema"]
    end
    
    VALIDATORS -.receives.-> VALINFO
    SERIALIZERS -.receives.-> SERINFO
    SERIALIZERS -.receives.-> FIELDSERINFO
    
    SERINFO --> FIELDSERINFO
    
    style VALINFO fill:#e1f5ff
    style SERINFO fill:#ffe1e1
```

**Helper Types - Validation and Serialization Context**

**Sources:** [python/pydantic_core/core_schema.py:131-234]()

### ValidationInfo Protocol

Provides context during validation:

| Property | Type | Description |
|----------|------|-------------|
| `context` | `Any` | User-provided validation context |
| `config` | `CoreConfig \| None` | Active configuration |
| `mode` | `Literal['python', 'json']` | Input type being validated |
| `data` | `dict[str, Any]` | Data being validated for the model |
| `field_name` | `str \| None` | Current field name if in a model field |

**Sources:** [python/pydantic_core/core_schema.py:205-234]()

### SerializationInfo Protocol

Provides context during serialization:

| Property | Type | Description |
|----------|------|-------------|
| `include` | `IncExCall` | Fields to include in output |
| `exclude` | `IncExCall` | Fields to exclude from output |
| `context` | `Any` | User-provided serialization context |
| `mode` | `Literal['python', 'json'] \| str` | Serialization mode |
| `by_alias` | `bool` | Use field aliases |
| `exclude_unset` | `bool` | Exclude unset fields |
| `exclude_defaults` | `bool` | Exclude fields with default values |
| `exclude_none` | `bool` | Exclude fields with `None` values |
| `exclude_computed_fields` | `bool` | Exclude computed fields |
| `serialize_as_any` | `bool` | Duck-typing serialization |
| `round_trip` | `bool` | Enable round-trip support |

**Sources:** [python/pydantic_core/core_schema.py:131-193]()

### FieldSerializationInfo Protocol

Extends `SerializationInfo` with field-specific information:

| Property | Type | Description |
|----------|------|-------------|
| `field_name` | `str` | Name of the current field being serialized |

**Sources:** [python/pydantic_core/core_schema.py:196-202]()

## Schema Reference System

Schemas can reference other schemas using the `ref` field and `definition_reference_schema()`. This enables recursive and reusable schema definitions.

```mermaid
graph TB
    subgraph "Definition System"
        DEFSCHEMA["definitions_schema(schema, definitions)"]
        DEFREF["definition_reference_schema(schema_ref)"]
        DEFINITIONS["definitions: list[CoreSchema]<br/>Each with 'ref' field"]
    end
    
    subgraph "Example: Recursive Tree"
        TREE_DEF["TreeNode Definition<br/>{'type': 'model', 'ref': 'TreeNode', ...}"]
        TREE_REF["definition_reference_schema('TreeNode')"]
        CHILDREN["children field uses TreeNode reference"]
    end
    
    DEFSCHEMA --> DEFINITIONS
    DEFINITIONS --> DEFREF
    
    TREE_DEF -.referenced by.-> TREE_REF
    TREE_REF --> CHILDREN
    
    style DEFSCHEMA fill:#e1f5ff
    style TREE_DEF fill:#ffe1e1
```

**Schema Reference System - Definitions and References**

**Sources:** [python/pydantic_core/core_schema.py:3747-3779](), [tests/benchmarks/test_micro_benchmarks.py:287-319]()

### Reference System Example

```python
# Define a recursive schema
branch_schema = core_schema.model_schema(
    cls=Branch,
    schema=core_schema.model_fields_schema({
        'width': core_schema.model_field(core_schema.int_schema()),
        'branch': core_schema.model_field(
            core_schema.with_default_schema(
                core_schema.nullable_schema(
                    core_schema.definition_reference_schema('Branch')
                ),
                default=None
            )
        )
    }),
    ref='Branch'  # This is the reference identifier
)

# Wrap in definitions schema
validator = SchemaValidator(
    core_schema.definitions_schema(
        schema=core_schema.definition_reference_schema('Branch'),
        definitions=[branch_schema]
    )
)
```

**Sources:** [tests/benchmarks/test_micro_benchmarks.py:295-318]()

## Common Schema Patterns

### Nullable and Default Values

```python
# Nullable schema
nullable_int = core_schema.nullable_schema(core_schema.int_schema())
# Allows: int or None

# With default value
with_default = core_schema.with_default_schema(
    core_schema.int_schema(),
    default=42
)

# With default factory
def make_list():
    return []

with_factory = core_schema.with_default_schema(
    core_schema.list_schema(),
    default_factory=make_list
)
```

**Sources:** [python/pydantic_core/core_schema.py:2437-2514]()

### Union Schemas

```python
# Regular union (tries all options)
union_schema = core_schema.union_schema([
    core_schema.int_schema(),
    core_schema.str_schema(),
    core_schema.bool_schema()
])

# Tagged union (uses discriminator field)
tagged_union = core_schema.tagged_union_schema(
    choices={
        'dog': core_schema.typed_dict_schema({...}),
        'cat': core_schema.typed_dict_schema({...})
    },
    discriminator='type'
)
```

**Sources:** [python/pydantic_core/core_schema.py:2517-2638]()

### Function Validators

```python
def validate_positive(value, info):
    if value <= 0:
        raise ValueError('must be positive')
    return value

# Before validator (runs before type validation)
before_schema = core_schema.with_info_before_validator_function(
    validate_positive,
    core_schema.int_schema()
)

# After validator (runs after type validation)
after_schema = core_schema.with_info_after_validator_function(
    validate_positive,
    core_schema.int_schema()
)

# Wrap validator (wraps the entire validation)
def wrap_validator(value, handler, info):
    result = handler(value)
    return validate_positive(result, info)

wrap_schema = core_schema.with_info_wrap_validator_function(
    wrap_validator,
    core_schema.int_schema()
)
```

**Sources:** [python/pydantic_core/core_schema.py:2163-2353]()

## Schema Construction Workflow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Factory as "core_schema.X_schema()"
    participant Helper as "_dict_not_none()"
    participant TypedDict as "CoreSchema TypedDict"
    participant Validator as "SchemaValidator"
    participant Rust as "Rust Compiler"
    
    User->>Factory: Call with parameters
    Factory->>Helper: Pass schema dict with None values
    Helper->>TypedDict: Return filtered dict
    TypedDict->>User: Schema ready for use
    
    User->>Validator: SchemaValidator(schema, config)
    Validator->>Rust: Compile schema to CombinedValidator
    Rust-->>Validator: Compiled validator
    Validator-->>User: Ready to validate
```

**Schema Construction and Validation Workflow**

**Sources:** [python/pydantic_core/core_schema.py:334-341](), [python/pydantic_core/_pydantic_core.pyi:67-84]()

---

# Page: Schema Types

# Schema Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pydantic_core/__init__.py](python/pydantic_core/__init__.py)
- [python/pydantic_core/_pydantic_core.pyi](python/pydantic_core/_pydantic_core.pyi)
- [python/pydantic_core/core_schema.py](python/pydantic_core/core_schema.py)
- [src/serializers/config.rs](src/serializers/config.rs)
- [tests/benchmarks/test_micro_benchmarks.py](tests/benchmarks/test_micro_benchmarks.py)
- [tests/test_schema_functions.py](tests/test_schema_functions.py)

</details>



This page catalogs all schema types available in pydantic-core's schema definition system. These schema types are the building blocks used to define validation and serialization behavior. Each schema type is represented as a TypedDict in Python and compiled into a Rust validator during schema compilation.

For information about how to use these schema types to build schemas programmatically, see [Schema Definition](#3.1). For details on how schemas are compiled into validators, see [Schema Compilation](#3.3).

## Overview

pydantic-core provides 80+ schema types organized into logical categories. Each schema type is created using a corresponding factory function from the `core_schema` module and produces a TypedDict structure with a `type` discriminator field.

**Sources:** [python/pydantic_core/core_schema.py:1-5000]()

## Schema Type Architecture

```mermaid
graph TB
    subgraph "Core Schema Categories"
        PRIMITIVES["Primitive Types<br/>any, none, bool, int,<br/>float, str, bytes, etc."]
        TEMPORAL["Date/Time Types<br/>date, time, datetime,<br/>timedelta"]
        COLLECTIONS["Collection Types<br/>list, dict, set,<br/>tuple, frozenset"]
        STRUCTURES["Structured Types<br/>typed-dict, model,<br/>dataclass, model-fields"]
        LOGIC["Logic Combinators<br/>union, tagged-union,<br/>chain, nullable"]
        FUNCTIONS["Function Validators<br/>before, after,<br/>wrap, plain"]
        SPECIAL["Special Types<br/>literal, enum, uuid,<br/>url, callable"]
    end
    
    subgraph "Schema Creation Flow"
        USER["User Code"] --> FUNC["core_schema Functions"]
        FUNC --> TYPEDDICT["CoreSchema TypedDict"]
        TYPEDDICT --> TYPE_FIELD["'type' discriminator"]
    end
    
    subgraph "Schema Organization"
        DEFS["definitions_schema"]
        DEFREF["definition_reference_schema"]
        DEFS --> DEFREF
    end
    
    PRIMITIVES --> TYPEDDICT
    TEMPORAL --> TYPEDDICT
    COLLECTIONS --> TYPEDDICT
    STRUCTURES --> TYPEDDICT
    LOGIC --> TYPEDDICT
    FUNCTIONS --> TYPEDDICT
    SPECIAL --> TYPEDDICT
    
    TYPEDDICT --> DEFS
```

**Sources:** [python/pydantic_core/core_schema.py:1-5000](), Diagram 3 from high-level architecture

## Primitive Types

Primitive types handle basic Python data types with optional constraints and strict/lax validation modes.

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `AnySchema` | `any_schema()` | `type: 'any'` | Matches any value without validation |
| `NoneSchema` | `none_schema()` | `type: 'none'` | Matches only `None` |
| `BoolSchema` | `bool_schema()` | `type: 'bool'`, `strict` | Boolean validation with coercion support |
| `IntSchema` | `int_schema()` | `type: 'int'`, `multiple_of`, `le`, `ge`, `lt`, `gt`, `strict` | Integer validation with numeric constraints |
| `FloatSchema` | `float_schema()` | `type: 'float'`, `allow_inf_nan`, `multiple_of`, `le`, `ge`, `lt`, `gt`, `strict` | Float validation with constraints |
| `DecimalSchema` | `decimal_schema()` | `type: 'decimal'`, `allow_inf_nan`, `max_digits`, `decimal_places`, `strict` | Decimal validation with precision control |
| `ComplexSchema` | `complex_schema()` | `type: 'complex'`, `strict` | Complex number validation |
| `StringSchema` | `str_schema()` | `type: 'str'`, `pattern`, `max_length`, `min_length`, `strip_whitespace`, `to_lower`, `to_upper`, `regex_engine`, `coerce_numbers_to_str`, `strict` | String validation with pattern matching and transformations |
| `BytesSchema` | `bytes_schema()` | `type: 'bytes'`, `max_length`, `min_length`, `strict` | Bytes validation |

**Example Usage:**

```python
# Integer with constraints
int_schema(multiple_of=5, ge=0, le=100)
# Output: {'type': 'int', 'multiple_of': 5, 'ge': 0, 'le': 100}

# String with pattern and length constraints
str_schema(pattern=r'^[a-z]+$', min_length=2, max_length=10)
# Output: {'type': 'str', 'pattern': '^[a-z]+$', 'min_length': 2, 'max_length': 10}
```

**Sources:** [python/pydantic_core/core_schema.py:523-982](), [tests/benchmarks/test_micro_benchmarks.py:124-221]()

## Date/Time Types

Date and time types handle temporal data with optional constraints on past/future values and microsecond precision control.

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `DateSchema` | `date_schema()` | `type: 'date'`, `strict`, `le`, `ge`, `lt`, `gt`, `now_op`, `now_utc_offset` | Date validation with comparison constraints |
| `TimeSchema` | `time_schema()` | `type: 'time'`, `strict`, `le`, `ge`, `lt`, `gt`, `microseconds_precision` | Time validation with microsecond handling |
| `DateTimeSchema` | `datetime_schema()` | `type: 'datetime'`, `strict`, `le`, `ge`, `lt`, `gt`, `tz_constraint`, `microseconds_precision` | DateTime validation with timezone support |
| `TimeDeltaSchema` | `timedelta_schema()` | `type: 'timedelta'`, `strict`, `le`, `ge`, `lt`, `gt`, `microseconds_precision` | TimeDelta validation |

**Key Features:**
- **Microsecond Precision**: Control via `microseconds_precision: 'truncate' | 'error'`
- **Now Operations**: Use `now_op: 'past' | 'future'` for relative time constraints
- **Timezone Handling**: `tz_constraint: 'aware' | 'naive'` for datetime

**Sources:** [python/pydantic_core/core_schema.py:984-1149](), [tests/benchmarks/test_micro_benchmarks.py:568-663](), [tests/test_schema_functions.py:64-83]()

## Collection Types

Collection types validate sequences and mappings with optional item schemas and length constraints.

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `ListSchema` | `list_schema()` | `type: 'list'`, `items_schema`, `min_length`, `max_length`, `strict` | List/sequence validation |
| `TupleSchema` | `tuple_schema()` | `type: 'tuple'`, `items_schema`, `variadic_item_index`, `extra_schema`, `strict` | Tuple validation (positional or variadic) |
| `SetSchema` | `set_schema()` | `type: 'set'`, `items_schema`, `min_length`, `max_length`, `strict` | Set validation with uniqueness |
| `FrozenSetSchema` | `frozenset_schema()` | `type: 'frozenset'`, `items_schema`, `min_length`, `max_length`, `strict` | Immutable set validation |
| `GeneratorSchema` | `generator_schema()` | `type: 'generator'`, `items_schema` | Generator/iterator validation |
| `DictSchema` | `dict_schema()` | `type: 'dict'`, `keys_schema`, `values_schema`, `min_length`, `max_length`, `strict` | Dictionary validation |

**Example Usage:**

```python
# List of integers with length constraints
list_schema(items_schema=int_schema(), min_length=1, max_length=100)

# Dictionary with string keys and float values
dict_schema(keys_schema=str_schema(), values_schema=float_schema())

# Positional tuple with specific types
tuple_schema(items_schema=[int_schema(), str_schema(), bool_schema()])

# Variadic tuple (like Tuple[int, ...])
tuple_schema(items_schema=[int_schema()], variadic_item_index=0)
```

**Sources:** [python/pydantic_core/core_schema.py:1151-1363](), [tests/benchmarks/test_micro_benchmarks.py:336-510](), [tests/test_schema_functions.py:93-112]()

## Structured Types

Structured types define complex objects with named fields, including TypedDicts, models, and dataclasses.

```mermaid
graph LR
    subgraph "Structured Type Hierarchy"
        TD["TypedDictSchema<br/>typed_dict_schema()"]
        TDF["TypedDictField<br/>typed_dict_field()"]
        
        MFS["ModelFieldsSchema<br/>model_fields_schema()"]
        MF["ModelField<br/>model_field()"]
        MS["ModelSchema<br/>model_schema()"]
        
        DAS["DataclassArgsSchema<br/>dataclass_args_schema()"]
        DF["DataclassField<br/>dataclass_field()"]
        DS["DataclassSchema<br/>dataclass_schema()"]
        
        TD --> TDF
        MS --> MFS
        MFS --> MF
        DS --> DAS
        DAS --> DF
    end
    
    subgraph "Field Features"
        VALIDATION["validation_alias<br/>serialization_alias"]
        METADATA["metadata<br/>frozen"]
        DEFAULTS["default<br/>default_factory"]
        
        MF --> VALIDATION
        MF --> METADATA
        TDF -.-> DEFAULTS
    end
```

### TypedDict

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `TypedDictSchema` | `typed_dict_schema()` | `type: 'typed-dict'`, `fields`, `extra_behavior`, `total`, `strict`, `return_fields_set` | Dictionary with typed fields |
| `TypedDictField` | `typed_dict_field()` | `type: 'typed-dict-field'`, `schema`, `required`, `alias`, `metadata` | Field definition for TypedDict |

### Model

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `ModelSchema` | `model_schema()` | `type: 'model'`, `cls`, `schema`, `root_model`, `revalidate_instances`, `strict` | Model class validation |
| `ModelFieldsSchema` | `model_fields_schema()` | `type: 'model-fields'`, `fields`, `model_name`, `extra_behavior` | Field-based model validation |
| `ModelField` | `model_field()` | `type: 'model-field'`, `schema`, `validation_alias`, `serialization_alias`, `frozen`, `metadata` | Field definition for models |

### Dataclass

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `DataclassSchema` | `dataclass_schema()` | `type: 'dataclass'`, `cls`, `schema`, `fields`, `slots` | Dataclass validation |
| `DataclassArgsSchema` | `dataclass_args_schema()` | `type: 'dataclass-args'`, `dataclass_name`, `fields` | Dataclass constructor arguments |
| `DataclassField` | `dataclass_field()` | `type: 'dataclass-field'`, `name`, `schema`, `kw_only`, `init`, `metadata` | Field definition for dataclasses |

**Sources:** [python/pydantic_core/core_schema.py:1679-2170](), [tests/benchmarks/test_micro_benchmarks.py:40-171](), [tests/test_schema_functions.py:187-309]()

## Logic Combinators

Logic combinators compose multiple schemas to create complex validation logic.

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `UnionSchema` | `union_schema()` | `type: 'union'`, `choices`, `mode`, `custom_error_type`, `custom_error_message` | Union of multiple schemas (smart or left-to-right) |
| `TaggedUnionSchema` | `tagged_union_schema()` | `type: 'tagged-union'`, `choices`, `discriminator` | Discriminated union with tag field |
| `ChainSchema` | `chain_schema()` | `type: 'chain'`, `steps` | Sequential validation through multiple steps |
| `NullableSchema` | `nullable_schema()` | `type: 'nullable'`, `schema` | Makes a schema accept `None` |
| `LaxOrStrictSchema` | `lax_or_strict_schema()` | `type: 'lax-or-strict'`, `lax_schema`, `strict_schema` | Different behavior for lax vs strict mode |
| `JsonOrPythonSchema` | `json_or_python_schema()` | `type: 'json-or-python'`, `json_schema`, `python_schema` | Different schemas for JSON vs Python input |

**Union Modes:**
- `'smart'` (default): Tries to match based on type exactness
- `'left_to_right'`: Tries each choice in order until one succeeds

**Example Usage:**

```python
# Smart union that disambiguates by type
union_schema([bool_schema(), int_schema(), str_schema()])

# Tagged union with discriminator field
tagged_union_schema(
    {'dog': typed_dict_schema({'type': ..., 'bark': ...}),
     'cat': typed_dict_schema({'type': ..., 'meow': ...})},
    discriminator='type'
)

# Chain validation (parse then validate)
chain_schema([str_schema(), int_schema()])

# Optional type (T | None)
nullable_schema(int_schema())
```

**Sources:** [python/pydantic_core/core_schema.py:1443-1678](), [tests/benchmarks/test_micro_benchmarks.py:666-711](), [tests/test_schema_functions.py:162-185]()

## Function Validators

Function validators allow custom validation logic through Python functions at different stages of the validation pipeline.

```mermaid
graph LR
    subgraph "Validation Pipeline"
        INPUT["Input Value"]
        BEFORE["FunctionBeforeSchema<br/>Runs before validation"]
        SCHEMA["Core Schema<br/>Validation"]
        AFTER["FunctionAfterSchema<br/>Runs after validation"]
        WRAP["FunctionWrapSchema<br/>Controls validation"]
        OUTPUT["Validated Output"]
        
        INPUT --> BEFORE
        BEFORE --> SCHEMA
        SCHEMA --> AFTER
        AFTER --> OUTPUT
        
        INPUT -.wrap.-> WRAP
        WRAP -.calls.-> SCHEMA
        WRAP -.-> OUTPUT
    end
    
    subgraph "Function Types"
        PLAIN["FunctionPlainSchema<br/>Complete custom validation"]
        INFO["with_info / no_info<br/>Function wrappers"]
        
        PLAIN -.no schema.-> OUTPUT
    end
```

| Schema Type | Function | Key Fields | Description |
|------------|----------|-------------|
| `FunctionBeforeSchema` | `with_info_before_validator_function()`<br/>`no_info_before_validator_function()` | `type: 'function-before'`, `function`, `schema` | Transform input before validation |
| `FunctionAfterSchema` | `with_info_after_validator_function()`<br/>`no_info_after_validator_function()` | `type: 'function-after'`, `function`, `schema` | Transform output after validation |
| `FunctionWrapSchema` | `with_info_wrap_validator_function()`<br/>`no_info_wrap_validator_function()` | `type: 'function-wrap'`, `function`, `schema` | Wrap validation with custom logic |
| `FunctionPlainSchema` | `with_info_plain_validator_function()`<br/>`no_info_plain_validator_function()` | `type: 'function-plain'`, `function` | Complete custom validation |

**Function Signatures:**
- **with_info**: `function(value, info: ValidationInfo) -> validated_value`
- **no_info**: `function(value) -> validated_value`
- **wrap**: `function(value, handler, [info]) -> validated_value` where handler is called to continue validation

**Sources:** [python/pydantic_core/core_schema.py:1365-1442](), [tests/benchmarks/test_micro_benchmarks.py:819-875](), [tests/test_schema_functions.py:114-144]()

## Default & Optional Values

Schemas for handling default values and optional fields.

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `WithDefaultSchema` | `with_default_schema()` | `type: 'default'`, `schema`, `default`, `default_factory`, `on_error`, `validate_default` | Provides default value if field missing |
| `MissingSentinelSchema` | `missing_sentinel_schema()` | `type: 'missing-sentinel'` | Matches the `MISSING` sentinel value |

**Default Value Modes:**
- `default`: Static value
- `default_factory`: Callable that generates value
- `on_error`: Controls whether default is used on validation errors

**Sources:** [python/pydantic_core/core_schema.py:1443-1478](), [tests/benchmarks/test_micro_benchmarks.py:937-956](), [tests/test_schema_functions.py:146-159]()

## Special Types

Special-purpose schema types for specific validation needs.

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `LiteralSchema` | `literal_schema()` | `type: 'literal'`, `expected` | Matches exact literal values |
| `EnumSchema` | `enum_schema()` | `type: 'enum'`, `cls`, `members`, `sub_type` | Enum validation |
| `UuidSchema` | `uuid_schema()` | `type: 'uuid'` | UUID validation |
| `UrlSchema` | `url_schema()` | `type: 'url'`, `max_length`, `allowed_schemes`, `host_required`, `default_host`, `default_port` | URL validation |
| `MultiHostUrlSchema` | `multi_host_url_schema()` | `type: 'multi-host-url'`, `max_length`, `allowed_schemes`, `host_required` | Multi-host URL (e.g., database DSNs) |
| `IsInstanceSchema` | `is_instance_schema()` | `type: 'is-instance'`, `cls`, `cls_repr` | `isinstance()` check |
| `IsSubclassSchema` | `is_subclass_schema()` | `type: 'is-subclass'`, `cls`, `cls_repr` | `issubclass()` check |
| `CallableSchema` | `callable_schema()` | `type: 'callable'` | Validates callable objects |

**Example Usage:**

```python
# Literal type
literal_schema(['red', 'green', 'blue'])

# Enum
from enum import Enum
class Color(Enum):
    RED = 1
    GREEN = 2
enum_schema(Color, list(Color.__members__.values()))

# URL with constraints
url_schema(max_length=2048, allowed_schemes=['http', 'https'])

# Type checking
is_instance_schema(int)
```

**Sources:** [python/pydantic_core/core_schema.py:1151-1279](), [python/pydantic_core/core_schema.py:2171-2463](), [tests/benchmarks/test_micro_benchmarks.py:713-817](), [tests/test_schema_functions.py:84-92]()

## Call & Arguments

Schemas for function calls and argument validation.

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `ArgumentsSchema` | `arguments_schema()` | `type: 'arguments'`, `arguments_schema`, `var_args_schema`, `var_kwargs_schema` | Function arguments validation (legacy) |
| `ArgumentsParameter` | `arguments_parameter()` | `name`, `schema`, `mode`, `alias` | Parameter definition for ArgumentsSchema |
| `ArgumentsV3Schema` | `arguments_v3_schema()` | `type: 'arguments-v3'`, `arguments_schema`, `var_args_schema`, `var_kwargs_schema` | Function arguments validation (v3) |
| `ArgumentsV3Parameter` | `arguments_v3_parameter()` | `name`, `schema`, `mode`, `alias` | Parameter definition for ArgumentsV3Schema |
| `CallSchema` | `call_schema()` | `type: 'call'`, `arguments_schema`, `function`, `return_schema` | Function call validation |

**Parameter Modes:**
- `'positional_only'`: Position-only parameter
- `'positional_or_keyword'`: Can be passed by position or keyword
- `'keyword_only'`: Keyword-only parameter

**Sources:** [python/pydantic_core/core_schema.py:2464-2733](), [tests/benchmarks/test_micro_benchmarks.py:919-935](), [tests/test_schema_functions.py:211-256]()

## Validation Helpers

Additional schemas for controlling validation behavior.

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `CustomErrorSchema` | `custom_error_schema()` | `type: 'custom-error'`, `schema`, `custom_error_type`, `custom_error_message`, `custom_error_context` | Override error messages |
| `JsonSchema` | `json_schema()` | `type: 'json'`, `schema` | Parse JSON string then validate |

**Sources:** [python/pydantic_core/core_schema.py:2734-2788](), [tests/test_schema_functions.py:258-266]()

## Schema Organization

Schemas for managing recursive and reference-based schemas.

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `DefinitionsSchema` | `definitions_schema()` | `type: 'definitions'`, `schema`, `definitions` | Container for recursive schema definitions |
| `DefinitionReferenceSchema` | `definition_reference_schema()` | `type: 'definition-ref'`, `schema_ref` | Reference to a definition |

**Usage Pattern for Recursive Types:**

```python
definitions_schema(
    # Root schema that references a definition
    definition_reference_schema(schema_ref='Node'),
    # List of definitions
    [
        model_schema(
            Node,
            model_fields_schema({
                'value': model_field(int_schema()),
                'children': model_field(
                    list_schema(definition_reference_schema(schema_ref='Node'))
                )
            }),
            ref='Node'  # This is the schema_ref
        )
    ]
)
```

**Sources:** [python/pydantic_core/core_schema.py:2789-2890](), [tests/benchmarks/test_micro_benchmarks.py:287-320](), [tests/test_schema_functions.py:282-289]()

## Special Schema Types

### ComputedField

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `ComputedField` | `computed_field()` | `type: 'computed-field'`, `property_name`, `return_schema`, `alias` | Defines a computed property for serialization |

Computed fields are properties of models/dataclasses that are included in serialization but not validation.

### InvalidSchema

| Schema Type | Function | Key Fields | Description |
|------------|----------|------------|-------------|
| `InvalidSchema` | `invalid_schema()` | `type: 'invalid'` | Marks a schema as explicitly invalid (raises SchemaError during compilation) |

**Sources:** [python/pydantic_core/core_schema.py:475-521](), [tests/test_schema_functions.py:384-387]()

## Schema Common Fields

All schema types support optional common fields:

| Field | Type | Description |
|-------|------|-------------|
| `ref` | `str` | Unique identifier for the schema (used with `definitions`) |
| `metadata` | `dict[str, Any]` | Custom metadata (not used by pydantic-core) |
| `serialization` | `SerSchema` | Custom serialization behavior |

**Serialization Schema Types** (used in `serialization` field):
- `SimpleSerSchema`: Simple type override (e.g., `simple_ser_schema('str')`)
- `PlainSerializerFunctionSerSchema`: Custom serializer function
- `WrapSerializerFunctionSerSchema`: Wrap serializer function
- `FormatSerSchema`: Format string serialization
- `ToStringSerSchema`: Convert to string via `__str__()`
- `ModelSerSchema`: Model-specific serialization

**Sources:** [python/pydantic_core/core_schema.py:237-472]()

## Schema Type Mapping

```mermaid
graph TB
    subgraph "Python Types to Schema Types"
        PYNONE["None"] --> SNONE["NoneSchema"]
        PYBOOL["bool"] --> SBOOL["BoolSchema"]
        PYINT["int"] --> SINT["IntSchema"]
        PYFLOAT["float"] --> SFLOAT["FloatSchema"]
        PYSTR["str"] --> SSTR["StringSchema"]
        PYBYTES["bytes"] --> SBYTES["BytesSchema"]
        
        PYLIST["list, List"] --> SLIST["ListSchema"]
        PYSET["set, Set"] --> SSET["SetSchema"]
        PYDICT["dict, Dict"] --> SDICT["DictSchema"]
        PYTUPLE["tuple, Tuple"] --> STUPLE["TupleSchema"]
        
        PYTD["TypedDict"] --> STD["TypedDictSchema"]
        PYDC["dataclass"] --> SDC["DataclassSchema"]
        PYMODEL["BaseModel"] --> SMODEL["ModelSchema"]
        
        PYUNION["Union, |"] --> SUNION["UnionSchema"]
        PYOPT["Optional"] --> SNULL["NullableSchema"]
        PLIT["Literal"] --> SLIT["LiteralSchema"]
    end
    
    subgraph "Factory Functions"
        SNONE -.created by.-> F1["none_schema()"]
        SBOOL -.created by.-> F2["bool_schema()"]
        SINT -.created by.-> F3["int_schema()"]
        SLIST -.created by.-> F4["list_schema()"]
        STD -.created by.-> F5["typed_dict_schema()"]
        SUNION -.created by.-> F6["union_schema()"]
    end
```

**Sources:** [python/pydantic_core/core_schema.py:1-5000]()

## Complete Schema Type List

For reference, here is the complete list of all schema types grouped by category:

**Primitives (9):** any, none, bool, int, float, decimal, complex, str, bytes

**Temporal (4):** date, time, datetime, timedelta

**Collections (6):** list, tuple, set, frozenset, dict, generator

**Structures (9):** typed-dict, typed-dict-field, model, model-fields, model-field, dataclass, dataclass-args, dataclass-field, computed-field

**Logic (6):** union, tagged-union, chain, nullable, lax-or-strict, json-or-python

**Functions (4):** function-before, function-after, function-wrap, function-plain

**Special (9):** literal, enum, uuid, url, multi-host-url, is-instance, is-subclass, callable, missing-sentinel

**Arguments (5):** arguments, arguments-v3, call

**Helpers (2):** custom-error, json

**Organization (2):** definitions, definition-ref

**Invalid (1):** invalid

**Total: 58 distinct schema types** (some with variations via parameters)

**Sources:** [python/pydantic_core/core_schema.py:1-5000](), [tests/test_schema_functions.py:336-351]()

---

# Page: Schema Compilation

# Schema Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/mod.rs](src/validators/mod.rs)

</details>



## Purpose and Scope

This document explains how Python schema definitions are compiled into Rust validator instances. This compilation process bridges the Python API layer with the high-performance Rust validation engine, transforming declarative schema dictionaries into optimized validator trees.

For information about defining schemas in Python, see [Schema Definition](#3.1). For details about specific schema types, see [Schema Types](#3.2). For runtime validation execution, see [Validator Architecture](#5.1).

---

## Compilation Pipeline Overview

The schema compilation process transforms Python `CoreSchema` dictionaries into Rust `CombinedValidator` instances through a multi-stage pipeline:

```mermaid
graph TD
    PY_SCHEMA["Python: CoreSchema TypedDict<br/>{'type': 'model', 'cls': MyClass, ...}"]
    PY_NEW["SchemaValidator.__new__<br/>(schema, config)"]
    DEF_BUILDER["DefinitionsBuilder<br/>Tracks recursive references"]
    BUILD_BASE["build_validator_base<br/>(schema, config, definitions)"]
    BUILD_INNER["build_validator_inner<br/>Extract 'type' field"]
    VALIDATOR_MATCH["validator_match! macro<br/>Dispatch on schema type"]
    BUILD_SPECIFIC["build_specific_validator<br/>Call BuildValidator::build"]
    TRAIT_IMPL["Specific BuildValidator impl<br/>e.g., ModelValidator::build"]
    COMBINED["Arc<CombinedValidator><br/>Compiled validator instance"]
    DEF_FINISH["definitions.finish()<br/>Resolve all references"]
    SCHEMA_VAL["SchemaValidator instance<br/>Ready for validation"]
    
    PY_SCHEMA --> PY_NEW
    PY_NEW --> DEF_BUILDER
    PY_NEW --> BUILD_BASE
    BUILD_BASE --> BUILD_INNER
    BUILD_INNER --> VALIDATOR_MATCH
    VALIDATOR_MATCH --> BUILD_SPECIFIC
    BUILD_SPECIFIC --> TRAIT_IMPL
    TRAIT_IMPL --> COMBINED
    DEF_BUILDER --> TRAIT_IMPL
    TRAIT_IMPL -.recursive calls.-> BUILD_INNER
    COMBINED --> DEF_FINISH
    DEF_FINISH --> SCHEMA_VAL
```

**Sources:** [src/validators/mod.rs:133-168](), [src/validators/mod.rs:535-549]()

---

## Entry Point: SchemaValidator.__new__

The `SchemaValidator.__new__` method is the primary entry point for schema compilation, exposed to Python via PyO3:

```mermaid
graph LR
    INPUT["Python call:<br/>SchemaValidator(schema, config)"]
    NEW["py_new method<br/>[mod.rs:133-168]"]
    CREATE_BUILDER["DefinitionsBuilder::new()"]
    BUILD["build_validator_base(...)"]
    FINISH["definitions_builder.finish()"]
    EXTRACT["Extract config:<br/>title, hide_input_in_errors,<br/>validation_error_cause,<br/>cache_strings"]
    RETURN["Return SchemaValidator"]
    
    INPUT --> NEW
    NEW --> CREATE_BUILDER
    NEW --> BUILD
    NEW --> FINISH
    NEW --> EXTRACT
    NEW --> RETURN
```

The method performs these steps:

1. **Initialize DefinitionsBuilder**: Creates a new `DefinitionsBuilder` to track recursive schema references
2. **Build validator**: Calls `build_validator_base` to compile the schema into a validator tree
3. **Finalize definitions**: Calls `definitions_builder.finish()` to resolve all forward references
4. **Extract configuration**: Reads validation configuration from the config dict (title, error behavior, string caching)
5. **Construct instance**: Creates the `SchemaValidator` with compiled validator and definitions

**Key Fields:**
- `validator: Arc<CombinedValidator>` - The root of the compiled validator tree
- `definitions: Definitions<Arc<CombinedValidator>>` - Map of named definitions for recursive schemas
- `py_schema: Py<PyAny>` - Original schema (for pickle support)
- `py_config: Option<Py<PyDict>>` - Original config (for pickle support)

**Sources:** [src/validators/mod.rs:133-168]()

---

## Build Process

### build_validator_base vs build_validator

Two entry points exist for building validators:

| Function | Use Case | Prebuilt Check | Location |
|----------|----------|----------------|----------|
| `build_validator_base` | Initial schema compilation from `SchemaValidator.__new__` | Disabled | [mod.rs:535-541]() |
| `build_validator` | Recursive calls during compilation | Enabled | [mod.rs:543-549]() |

The distinction prevents reusing `SchemaValidator` instances when unpickling, ensuring fresh compilation.

### build_validator_inner

The core compilation logic in `build_validator_inner` follows this flow:

```mermaid
graph TD
    START["build_validator_inner<br/>(schema, config, definitions, use_prebuilt)"]
    DOWNCAST["schema.downcast::<PyDict>()?"]
    EXTRACT["Extract 'type' field<br/>dict.get_as_req('type')"]
    PREBUILT{"use_prebuilt<br/>&&<br/>prebuilt exists?"}
    GET_PREBUILT["PrebuiltValidator::try_get_from_schema"]
    MATCH["validator_match! macro"]
    RETURN_PREBUILT["Return Arc<CombinedValidator::Prebuilt>"]
    RETURN_BUILT["Return Arc<CombinedValidator>"]
    
    START --> DOWNCAST
    DOWNCAST --> EXTRACT
    EXTRACT --> PREBUILT
    PREBUILT -->|Yes| GET_PREBUILT
    PREBUILT -->|No| MATCH
    GET_PREBUILT --> RETURN_PREBUILT
    MATCH --> RETURN_BUILT
```

**Schema Dictionary Structure:**

Every schema dictionary must contain a `type` field that identifies the validator to build:

```python
# Example schema structure
{
    'type': 'model',           # Required: identifies validator type
    'cls': MyModelClass,       # Type-specific fields
    'schema': {...},           # Nested schema definitions
    'config': {...}            # Optional: overrides for this validator
}
```

**Sources:** [src/validators/mod.rs:551-565]()

---

## Validator Dispatch: validator_match! Macro

The `validator_match!` macro provides type-based dispatch to specific `BuildValidator` implementations:

```mermaid
graph TD
    MACRO["validator_match!(type_, dict, config, definitions, ...)"]
    MATCH["match type_ string"]
    TYPED_DICT["'typed-dict' →<br/>TypedDictValidator"]
    UNION["'union' →<br/>UnionValidator"]
    MODEL["'model' →<br/>ModelValidator"]
    INT["'int' →<br/>IntValidator"]
    STR["'str' →<br/>StrValidator"]
    FUNC_BEFORE["'function-before' →<br/>FunctionBeforeValidator"]
    DEF_REF["'definition-ref' →<br/>DefinitionRefValidator"]
    ELLIPSIS["... 80+ total types ..."]
    INVALID["'invalid' →<br/>Error"]
    UNKNOWN["Unknown →<br/>Error"]
    BUILD["build_specific_validator<br/><T: BuildValidator>"]
    
    MACRO --> MATCH
    MATCH --> TYPED_DICT
    MATCH --> UNION
    MATCH --> MODEL
    MATCH --> INT
    MATCH --> STR
    MATCH --> FUNC_BEFORE
    MATCH --> DEF_REF
    MATCH --> ELLIPSIS
    MATCH --> INVALID
    MATCH --> UNKNOWN
    
    TYPED_DICT --> BUILD
    UNION --> BUILD
    MODEL --> BUILD
    INT --> BUILD
    STR --> BUILD
    FUNC_BEFORE --> BUILD
    DEF_REF --> BUILD
```

**Macro Implementation:**

The macro expands to a `match` statement that maps each schema type string to its corresponding `BuildValidator` implementation:

```rust
match $type {
    // For each validator type:
    "typed-dict" => build_specific_validator::<TypedDictValidator>(...),
    "union" => build_specific_validator::<UnionValidator>(...),
    "model" => build_specific_validator::<ModelValidator>(...),
    // ... 80+ total mappings ...
    "invalid" => return py_schema_err!("Cannot construct schema with InvalidSchema"),
    _ => return py_schema_err!("Unknown schema type: {}", $type),
}
```

**Complete Type Mapping:**

The macro includes mappings for all validator types (see [mod.rs:569-664]() for the complete list):
- **Structures**: `typed-dict`, `model`, `model-fields`, `dataclass`, `dataclass-args`
- **Primitives**: `int`, `str`, `bool`, `float`, `decimal`, `bytes`, `none`
- **Collections**: `list`, `dict`, `set`, `tuple`, `frozenset`
- **Logic**: `union`, `tagged-union`, `nullable`, `chain`, `lax-or-strict`
- **Functions**: `function-before`, `function-after`, `function-plain`, `function-wrap`
- **Temporal**: `date`, `time`, `datetime`, `timedelta`
- **Special**: `literal`, `enum`, `any`, `uuid`, `url`, `json`, `definitions`, `definition-ref`

**Sources:** [src/validators/mod.rs:521-531](), [src/validators/mod.rs:569-664]()

---

## BuildValidator Trait

The `BuildValidator` trait defines the interface that all validator types must implement for compilation:

```rust
pub trait BuildValidator: Sized {
    const EXPECTED_TYPE: &'static str;
    
    fn build(
        schema: &Bound<'_, PyDict>,
        config: Option<&Bound<'_, PyDict>>,
        definitions: &mut DefinitionsBuilder<Arc<CombinedValidator>>,
    ) -> PyResult<Arc<CombinedValidator>>;
}
```

**Trait Components:**

| Component | Purpose | Example |
|-----------|---------|---------|
| `EXPECTED_TYPE` | Schema type string this builder handles | `"function-before"` |
| `build()` | Constructs validator from schema dict | Extracts fields, builds child validators, returns `Arc<CombinedValidator>` |

**build_specific_validator Helper:**

The `build_specific_validator` function wraps `BuildValidator::build` calls with error context:

```mermaid
graph LR
    INPUT["build_specific_validator<T>(val_type, schema_dict, config, definitions)"]
    CALL["T::build(schema_dict, config, definitions)"]
    ERROR_WRAP["Map error with context:<br/>'Error building {val_type} validator'"]
    RETURN["Return Arc<CombinedValidator>"]
    
    INPUT --> CALL
    CALL --> ERROR_WRAP
    ERROR_WRAP --> RETURN
```

This ensures that schema validation errors include the validator type being built for better debugging.

**Sources:** [src/validators/mod.rs:497-518]()

---

## Specific Validator Builders

Each validator type implements `BuildValidator` with logic specific to its schema structure. Here are representative examples:

### FunctionBeforeValidator Builder

The function validator builders demonstrate a common pattern of extracting function metadata, building child validators, and constructing the validator instance:

```mermaid
graph TD
    BUILD["FunctionBeforeValidator::build"]
    EXTRACT_SCHEMA["Extract 'schema' field<br/>build_validator(child_schema)"]
    EXTRACT_FUNC["destructure_function_schema<br/>Extract function, field_name, info_arg"]
    EXTRACT_CONFIG["Clone config or use py.None()"]
    NAME["Construct name:<br/>'function-before[func_name(), child_name]'"]
    CONSTRUCT["Construct FunctionBeforeValidator<br/>with all fields"]
    WRAP["Wrap in Arc<CombinedValidator>"]
    
    BUILD --> EXTRACT_SCHEMA
    BUILD --> EXTRACT_FUNC
    BUILD --> EXTRACT_CONFIG
    EXTRACT_SCHEMA --> NAME
    EXTRACT_FUNC --> NAME
    NAME --> CONSTRUCT
    CONSTRUCT --> WRAP
```

**Key Pattern:**
1. Extract nested `schema` field and recursively build child validator via `build_validator`
2. Extract function-specific metadata from `function` sub-dict
3. Construct display name combining validator type, function name, and child name
4. Create validator instance with all extracted data
5. Wrap in `Arc<CombinedValidator>` enum variant

**Recursive Compilation:**

The call to `build_validator(&schema.get_as_req(intern!(py, "schema"))?, config, definitions)` at line [src/validators/function.rs:57]() triggers recursive compilation, building the entire validator tree depth-first.

**Sources:** [src/validators/function.rs:47-81]()

### Common Builder Patterns

| Pattern | Validators Using It | Description |
|---------|---------------------|-------------|
| **Single child** | `nullable`, `with_default`, `custom_error` | Extract one nested schema, build child validator |
| **Multiple children** | `union`, `chain`, `typed_dict` fields | Build array of child validators from schema list |
| **No children** | `int`, `str`, `bool`, `literal` | Extract constraints/config directly, no recursion |
| **Deferred building** | `definitions`, `definition-ref` | Register with `DefinitionsBuilder`, build lazily |

---

## DefinitionsBuilder and Recursive Schemas

The `DefinitionsBuilder` enables recursive and forward-referencing schemas by deferring validator construction:

```mermaid
graph TD
    START["Schema with recursive ref:<br/>{'type': 'definitions', 'definitions': [...], 'schema': {...}}"]
    DEF_BUILDER["DefinitionsBuilder::new()"]
    BUILD_DEF["DefinitionsValidatorBuilder::build<br/>Registers definitions but doesn't build yet"]
    BUILD_MAIN["Build main schema<br/>May contain definition-ref"]
    ENCOUNTER_REF["DefinitionRefValidator::build<br/>Records reference to definition name"]
    FINISH["definitions_builder.finish()<br/>Build all deferred definitions"]
    RESOLVE["Fill in Arc<CombinedValidator><br/>for each reference"]
    COMPLETE["Fully compiled validator tree<br/>with resolved references"]
    
    START --> DEF_BUILDER
    DEF_BUILDER --> BUILD_DEF
    BUILD_DEF --> BUILD_MAIN
    BUILD_MAIN --> ENCOUNTER_REF
    ENCOUNTER_REF --> FINISH
    FINISH --> RESOLVE
    RESOLVE --> COMPLETE
```

**How It Works:**

1. **Registration Phase**: `definitions` schema registers named validators with `DefinitionsBuilder` but doesn't build them yet
2. **Reference Recording**: `definition-ref` schemas record that they need a named definition
3. **Building Phase**: During `finish()`, all registered definitions are built
4. **Resolution Phase**: All `DefinitionRefValidator` instances receive `Arc` pointers to their target validators

**Example Schema:**

```python
{
    'type': 'definitions',
    'definitions': [
        {
            'type': 'typed-dict',
            'ref': 'Node',  # Name for this definition
            'fields': {
                'value': {'type': 'int'},
                'children': {
                    'type': 'list',
                    'items_schema': {'type': 'definition-ref', 'schema_ref': 'Node'}
                }
            }
        }
    ],
    'schema': {'type': 'definition-ref', 'schema_ref': 'Node'}
}
```

This creates a recursive tree structure where `Node` can contain a list of `Node` children.

**Sources:** [src/validators/mod.rs:136-139](), [src/validators/definitions.rs]() (referenced but not provided)

---

## CombinedValidator Enum

The `CombinedValidator` enum unifies all validator types into a single type, enabling polymorphic validator trees with zero-cost dispatch via `enum_dispatch`:

```mermaid
graph TD
    COMBINED["CombinedValidator enum<br/>80+ variants"]
    
    STRUCTURES["Structures:<br/>TypedDict, Model, ModelFields,<br/>Dataclass, DataclassArgs"]
    PRIMITIVES["Primitives:<br/>Int, ConstrainedInt, Str, StrConstrained,<br/>Bool, Float, ConstrainedFloat, Decimal,<br/>Bytes, ConstrainedBytes, None"]
    COLLECTIONS["Collections:<br/>List, Dict, Set, Tuple, FrozenSet"]
    FUNCTIONS["Functions:<br/>FunctionBefore, FunctionAfter,<br/>FunctionPlain, FunctionWrap, FunctionCall"]
    LOGIC["Logic:<br/>Union, TaggedUnion, Nullable,<br/>WithDefault, Chain, LaxOrStrict"]
    TEMPORAL["Temporal:<br/>Date, Time, Datetime, Timedelta"]
    SPECIAL["Special:<br/>Literal, Enum variants, Any, Uuid,<br/>Url, MultiHostUrl, Json, JsonOrPython,<br/>Complex, DefinitionRef, Prebuilt"]
    
    COMBINED --> STRUCTURES
    COMBINED --> PRIMITIVES
    COMBINED --> COLLECTIONS
    COMBINED --> FUNCTIONS
    COMBINED --> LOGIC
    COMBINED --> TEMPORAL
    COMBINED --> SPECIAL
```

**enum_dispatch Optimization:**

The `#[enum_dispatch(PyGcTraverse)]` and `#[enum_dispatch(CombinedValidator)]` attributes on the enum enable static dispatch for trait methods, eliminating vtable overhead:

```rust
// Instead of dynamic dispatch:
validator.validate(...)  // Direct static dispatch to the specific variant

// Without overhead of:
Box<dyn Validator>      // Would require vtable lookup
```

**Trait Implementation:**

The `Validator` trait is automatically implemented for `CombinedValidator` by `enum_dispatch`, forwarding calls to the appropriate variant:

| Method | Purpose | Default Behavior |
|--------|---------|------------------|
| `validate()` | Perform validation | Required - each variant implements |
| `default_value()` | Get default value | Optional - returns `Ok(None)` |
| `validate_assignment()` | Validate field assignment | Optional - returns error |
| `get_name()` | Get validator name | Required - for error messages |

**Sources:** [src/validators/mod.rs:743-844](), [src/validators/mod.rs:848-885]()

---

## Compilation Example: Function Validator

Here's a complete trace of compiling a function-before validator:

```mermaid
sequenceDiagram
    participant Python
    participant SchemaValidator
    participant build_validator_base
    participant validator_match
    participant FunctionBeforeValidator
    participant build_validator
    participant IntValidator
    
    Python->>SchemaValidator: __new__(schema={'type':'function-before',...})
    SchemaValidator->>build_validator_base: build(schema, config, definitions)
    build_validator_base->>validator_match: type='function-before'
    validator_match->>FunctionBeforeValidator: build(schema, config, definitions)
    
    Note over FunctionBeforeValidator: Extract 'schema' field
    FunctionBeforeValidator->>build_validator: build(child_schema={'type':'int'})
    build_validator->>validator_match: type='int'
    validator_match->>IntValidator: build(schema, config, definitions)
    IntValidator-->>FunctionBeforeValidator: Arc<CombinedValidator::Int>
    
    Note over FunctionBeforeValidator: Extract function, construct name
    FunctionBeforeValidator-->>validator_match: Arc<CombinedValidator::FunctionBefore>
    validator_match-->>build_validator_base: Arc<CombinedValidator>
    build_validator_base-->>SchemaValidator: validator
    
    Note over SchemaValidator: Create SchemaValidator instance
    SchemaValidator-->>Python: SchemaValidator object
```

**Step-by-Step:**

1. Python calls `SchemaValidator.__new__` with schema `{'type': 'function-before', 'function': {...}, 'schema': {'type': 'int'}}`
2. `build_validator_base` extracts `type='function-before'`
3. `validator_match!` macro dispatches to `FunctionBeforeValidator::build`
4. `FunctionBeforeValidator::build`:
   - Extracts nested schema `{'type': 'int'}`
   - Recursively calls `build_validator` to build the integer validator
   - Extracts function metadata (function object, field_name, info_arg)
   - Constructs name like `"function-before[my_func(), int]"`
   - Creates `FunctionBeforeValidator` instance with all fields
   - Wraps in `Arc<CombinedValidator::FunctionBefore(...)>`
5. Returns up the call stack to `SchemaValidator.__new__`
6. `SchemaValidator` stores the compiled validator and returns to Python

**Resulting Validator Tree:**

```
Arc<CombinedValidator::FunctionBefore>
└── validator: Arc<CombinedValidator::Int>
```

**Sources:** [src/validators/mod.rs:133-168](), [src/validators/function.rs:47-81]()

---

## Error Handling During Compilation

Schema compilation errors are converted to Python exceptions with detailed context:

```mermaid
graph LR
    ERROR["Compilation error<br/>in T::build()"]
    WRAPPER["build_specific_validator<br/>wraps with py_schema_error_type!"]
    CONTEXT["Add context:<br/>'Error building \"type\" validator:\\n  {error}'"]
    PYERR["PyErr raised to Python"]
    
    ERROR --> WRAPPER
    WRAPPER --> CONTEXT
    CONTEXT --> PYERR
```

**Common Error Cases:**

| Error Type | Cause | Example |
|------------|-------|---------|
| Missing field | Required schema key absent | `Missing 'cls' in model schema` |
| Invalid type | Schema field has wrong type | `'strict' must be bool, got str` |
| Unknown type | Unrecognized schema type | `Unknown schema type: "my-custom-type"` |
| Recursive error | Error in nested schema | `Error building "union" validator: Error building "int" validator: invalid constraint` |

The error context chains show the full path through the validator tree where the error occurred.

**Sources:** [src/validators/mod.rs:510-518]()

---

## Performance Considerations

The compilation process is designed for one-time cost with optimal runtime performance:

**Compilation Time:**
- Happens once during `SchemaValidator` creation
- Recursive tree building is O(n) in schema nodes
- `Arc` wrapping enables cheap cloning of validators

**Runtime Benefits:**
- `enum_dispatch` provides zero-cost abstraction (static dispatch)
- `Arc<CombinedValidator>` enables shared ownership without runtime overhead
- Compiled validator tree is ready for immediate execution

**Memory:**
- Validators are immutable and shared via `Arc`
- Recursive schemas use `Arc` pointers, not duplicated subtrees
- `Definitions` map enables O(1) lookup of named validators

**Sources:** [src/validators/mod.rs:5]() (enum_dispatch import), [src/validators/mod.rs:111]() (Arc usage)

---

# Page: Input System

# Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/input/input_abstract.rs](src/input/input_abstract.rs)
- [src/input/input_json.rs](src/input/input_json.rs)
- [src/input/input_python.rs](src/input/input_python.rs)
- [src/input/input_string.rs](src/input/input_string.rs)
- [src/input/mod.rs](src/input/mod.rs)
- [src/input/return_enums.rs](src/input/return_enums.rs)

</details>



The Input System in pydantic-core provides a unified abstraction layer for handling different types of input data during validation. It allows validators to process Python objects, JSON data, and string inputs through a common interface, enabling consistent validation logic regardless of the input source.

## Purpose and Scope

The Input System serves as a bridge between raw data sources and the validation system, with the following key responsibilities:

1. Providing a uniform interface for multiple input types (Python objects, JSON, strings)
2. Handling type conversions with configurable strictness levels
3. Supporting validation with exactness awareness (exact match, compatible type, or type conversion)
4. Facilitating error reporting with rich context about the original input

The Input System is distinct from but works closely with the [Validator System](#3), which defines validation rules and executes them, and the [Schema System](#2.2), which defines the structure and constraints for data.

## Architecture Overview

```mermaid
graph TD
    subgraph "Input System"
        IT["Input&lt;'py&gt; Trait<br>(input_abstract.rs)"]
        VM["ValidationMatch&lt;T&gt;<br>(return_enums.rs)"]
        
        PInput["PyAny Implementation<br>(input_python.rs)"]
        JInput["JsonValue Implementation<br>(input_json.rs)"]
        SInput["StringMapping Implementation<br>(input_string.rs)"]
        
        ET["Either* Types<br>EitherString, EitherInt, etc."]
    end
    
    subgraph "External Systems"
        VS["Validator System"]
        ES["Error System"]
    end
    
    IT --> PInput
    IT --> JInput
    IT --> SInput
    
    PInput & JInput & SInput --> VM
    VM --> ET
    
    VS --"uses"--> IT
    IT --"provides context"--> ES
```

Sources: [src/input/mod.rs:1-37](), [src/input/input_abstract.rs:58-182](), [src/input/input_python.rs:77-667](), [src/input/input_json.rs:46-368](), [src/input/input_string.rs:65-253]()

## Core Components

### The Input Trait

The foundation of the Input System is the `Input<'py>` trait defined in `input_abstract.rs`. This trait specifies methods for validating different data types:

```mermaid
classDiagram
    class Input {
        <<trait>>
        +validate_str(strict, coerce_numbers) : ValidationMatch<EitherString>
        +validate_int(strict) : ValidationMatch<EitherInt>
        +validate_bool(strict) : ValidationMatch<bool>
        +validate_float(strict) : ValidationMatch<EitherFloat>
        +validate_dict(strict) : ValidationMatch<Dict>
        +validate_list(strict) : ValidationMatch<List>
        +validate_date(strict) : ValidationMatch<EitherDate>
        +validate_datetime(strict) : ValidationMatch<EitherDateTime>
        +as_error_value() : InputValue
    }
    
    class PyAny {
        +as_python() : Option<&PyAny>
        +is_none() : bool
        +downcast_python_input()
    }
    
    class JsonValue {
        +as_error_value() : InputValue
        +is_none() : bool
    }
    
    class StringMapping {
        +String(PyString)
        +Mapping(PyDict)
    }
    
    Input <|.. PyAny
    Input <|.. JsonValue
    Input <|.. StringMapping
```

Sources: [src/input/input_abstract.rs:58-182]()

Each validation method generally follows this pattern:
- Takes a `strict` parameter that controls whether type coercion is allowed
- May take additional parameters specific to the data type
- Returns a `ValidationMatch` that includes both the validated value and information about the "exactness" of the match

### ValidationMatch and Exactness Levels

The `ValidationMatch<T>` structure wraps a validated value with an "exactness" level:

```mermaid
graph TD
    subgraph "ValidationMatch&lt;T&gt;"
        Value["Value (T)"]
        Exactness["Exactness Level"]
    end
    
    Exactness --> Exact["Exact:<br>Type is exactly as expected"]
    Exactness --> Strict["Strict:<br>Type is compatible/subclass"]
    Exactness --> Lax["Lax:<br>Converted from different type"]
    
    Input["Input Value"] --> |"validate_*(strict)"| Validation["Validation Process"]
    Validation --> VM["ValidationMatch<T>"]
    VM --> |"match.unpack(state)"| ValidatedValue["Validated Value (T)"]
```

Sources: [src/input/return_enums.rs:30-61]()

These exactness levels help validators make decisions about which validation path to take, especially in union validations where multiple types might be valid.

### Either Types

The system uses "Either" types to abstract over different representations of values:

- `EitherString<'a>`: Either a Rust string or a Python string
- `EitherInt<'py>`: Can be an `i64`, `u64`, `BigInt`, or a Python integer
- `EitherFloat<'py>`: Either an `f64` or a Python float
- Plus similar types for dates, times, etc.

These types allow validators to work with both Rust and Python representations efficiently.

Sources: [src/input/return_enums.rs:479-666]()

## Input Implementations

### Python Input (PyAny)

The implementation for Python objects handles Python-specific behaviors:

```rust
impl<'py> Input<'py> for Bound<'py, PyAny> {
    fn validate_str(&self, strict: bool, coerce_numbers_to_str: bool) -> ValResult<ValidationMatch<EitherString<'_>>> {
        if let Ok(py_str) = self.downcast_exact::<PyString>() {
            return Ok(ValidationMatch::exact(py_str.clone().into()));
        } else if let Ok(py_str) = self.downcast::<PyString>() {
            return Ok(ValidationMatch::strict(py_string_str(py_str)?.into()));
        }
        
        // Lax conversion logic for non-strict mode
        // ...
    }
    
    // Other validation methods...
}
```

Key features:
- Type checking using Python's class hierarchy (`downcast_exact`, `downcast`, `is_instance_of`)
- Handling Python collections (lists, dicts, sets)
- Supporting Python-specific types (e.g., datetime objects)

Sources: [src/input/input_python.rs:77-667]()

### JSON Input (JsonValue)

The JSON implementation handles JSON data with its specific characteristics:

```rust
impl<'py, 'data> Input<'py> for JsonValue<'data> {
    fn validate_str(&self, strict: bool, coerce_numbers_to_str: bool) -> ValResult<ValidationMatch<EitherString<'_>>> {
        match self {
            JsonValue::Str(s) => Ok(ValidationMatch::strict(s.as_ref().into())),
            JsonValue::Int(i) if !strict && coerce_numbers_to_str => Ok(ValidationMatch::lax(i.to_string().into())),
            JsonValue::Float(f) if !strict && coerce_numbers_to_str => Ok(ValidationMatch::lax(f.to_string().into())),
            // ...
            _ => Err(ValError::new(ErrorTypeDefaults::StringType, self)),
        }
    }
    
    // Other validation methods...
}
```

Key features:
- Working with JSON's limited type system
- Converting between JSON and Python types
- Handling JSON-specific constraints

Sources: [src/input/input_json.rs:46-368]()

### String Input (StringMapping)

The String implementation provides specialized handling for string data and string-based mappings:

```rust
impl<'py> Input<'py> for StringMapping<'py> {
    fn validate_str(&self, _strict: bool, _coerce_numbers_to_str: bool) -> ValResult<ValidationMatch<EitherString<'_>>> {
        match self {
            Self::String(s) => Ok(ValidationMatch::strict(s.clone().into())),
            Self::Mapping(_) => Err(ValError::new(ErrorTypeDefaults::StringType, self)),
        }
    }
    
    // Other validation methods...
}
```

Sources: [src/input/input_string.rs:65-253]()

## Validation Process Flow

```mermaid
sequenceDiagram
    participant S as SchemaValidator
    participant V as CombinedValidator
    participant I as Input
    participant VM as ValidationMatch
    
    S->>V: validate(input, state)
    V->>I: validate_*(strict, ...)
    
    alt PyAny Input
        I->>I: Try exact type match
        I->>I: Try compatible type
        I->>I: Try conversion (if !strict)
    else JsonValue Input
        I->>I: Check JSON type
        I->>I: Try conversion (if !strict)
    else StringMapping Input
        I->>I: Check if String or Mapping
        I->>I: Apply appropriate validation
    end
    
    I->>VM: Create ValidationMatch with value and exactness
    VM->>V: Return validation result
    V->>S: Return validated value or error
```

Sources: [src/input/input_python.rs:149-189](), [src/input/input_json.rs:110-122](), [src/input/input_string.rs:104-114]()

## Type Conversion Rules

When `strict` is `false`, the Input System allows various type conversions:

| Source Type | Target Type | Conditions | Example |
|-------------|-------------|------------|---------|
| String | Integer | String contains valid integer | `"123"` → `123` |
| String | Float | String contains valid float | `"12.5"` → `12.5` |
| String | Boolean | String is "true"/"false" | `"true"` → `True` |
| Integer | String | `coerce_numbers_to_str=true` | `123` → `"123"` |
| Float | String | `coerce_numbers_to_str=true` | `12.5` → `"12.5"` |
| Integer | Boolean | Value is 0 or 1 | `1` → `True` |
| Float | Integer | Value is whole number | `5.0` → `5` |
| Bytes | String | Valid UTF-8 bytes | `b"hello"` → `"hello"` |
| String | Date/Time | Valid ISO format | `"2023-01-01"` → `date(2023,1,1)` |

Sources: [src/input/input_python.rs:149-189](), [src/input/input_json.rs:110-122](), [src/input/shared.rs]()

## Auxiliary Components

### BorrowInput Trait

The `BorrowInput` trait provides a way to borrow from input values:

```rust
pub trait BorrowInput<'py> {
    type Input: Input<'py> + ?Sized;
    fn borrow_input(&self) -> &Self::Input;
}
```

This trait is crucial for iterator-based validation, allowing iterators to yield values that can be validated.

Sources: [src/input/input_abstract.rs:189-192]()

### Validated Collections

The Input System defines traits for validated collections:

- `ValidatedDict<'py>`: For dictionary-like structures
- `ValidatedList<'py>`: For list-like structures
- `ValidatedTuple<'py>`: For tuple-like structures
- `ValidatedSet<'py>`: For set-like structures

These traits provide a common interface for working with different collection types during validation.

Sources: [src/input/input_abstract.rs:238-278]()

### Arguments Handling

The Input System includes specialized support for function arguments:

```rust
pub trait Arguments<'py> {
    type Args: PositionalArgs<'py> + ?Sized;
    type Kwargs: KeywordArgs<'py> + ?Sized;
    
    fn args(&self) -> Option<&Self::Args>;
    fn kwargs(&self) -> Option<&Self::Kwargs>;
}
```

This enables validators to handle function calls and method invocations uniformly.

Sources: [src/input/input_abstract.rs:201-227]()

## Error Handling Integration

When validation fails, the Input System provides context for error reporting:

```rust
fn as_error_value(&self) -> InputValue;
```

Each input implementation provides a method to convert itself into an error value that can be included in error messages. This helps users understand what input caused the validation to fail and why.

Sources: [src/input/input_python.rs:83-85](), [src/input/input_json.rs:52-55](), [src/input/input_string.rs:71-76]()

## Input Type Detection and Processing

```mermaid
flowchart TD
    Input["Input Value"] --> Detect["Detect Input Type"]
    
    Detect --> PyObj["Python Object<br>(PyAny)"]
    Detect --> JsonObj["JSON Data<br>(JsonValue)"]
    Detect --> StrObj["String Data<br>(StringMapping)"]
    
    PyObj --> |"input_python.rs"| PyVal["Python Validation"]
    JsonObj --> |"input_json.rs"| JsonVal["JSON Validation"]
    StrObj --> |"input_string.rs"| StrVal["String Validation"]
    
    PyVal & JsonVal & StrVal --> Result["ValidationMatch<T>"]
    
    Result --> Success["Success:<br>Validated Value"]
    Result --> Failure["Failure:<br>ValError with Context"]
```

Sources: [src/input/mod.rs:1-37](), [src/input/input_abstract.rs:58-182]()

## Summary

The Input System in pydantic-core provides a powerful abstraction for handling different types of input data during validation. By separating input processing from validation logic, it enables a clean and consistent validation API that works seamlessly with different data sources.

Key features of the Input System:

1. **Unified interface**: Common API for different input types
2. **Flexible type handling**: Support for strict and lax validation modes
3. **Exactness awareness**: Tracking how closely inputs match expected types
4. **Rich error context**: Detailed information for error reporting
5. **Efficient abstractions**: Type-specific implementations optimized for performance

Understanding the Input System is essential for comprehending how pydantic-core validates data and provides its powerful type conversion capabilities.

---

# Page: Input Trait

# Input Trait

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/input/input_abstract.rs](src/input/input_abstract.rs)
- [src/input/input_json.rs](src/input/input_json.rs)
- [src/input/input_python.rs](src/input/input_python.rs)
- [src/input/input_string.rs](src/input/input_string.rs)
- [src/input/mod.rs](src/input/mod.rs)
- [src/input/return_enums.rs](src/input/return_enums.rs)

</details>



## Purpose and Scope

The `Input` trait provides a unified abstraction layer for validating data from different input sources (Python objects, JSON, strings) through a consistent interface. This abstraction enables validators to operate generically across input types without knowing the concrete source. For information about the validation pipeline and how validators use this trait, see [Validator Architecture](#5.1). For type conversion rules and coercion behavior, see [Type Conversion](#4.2).

**Sources:** [src/input/input_abstract.rs:58-183](), [src/input/mod.rs:1-37]()

## Core Trait Definition

The `Input<'py>` trait is defined in [src/input/input_abstract.rs:58-183]() and provides methods to validate and extract various data types from input sources. It is generic over a lifetime `'py` which represents the Python GIL lifetime when interacting with PyO3 types.

### Trait Structure

```mermaid
graph TB
    subgraph "Input Trait Interface"
        INPUT["Input&lt;'py&gt;<br/>trait"]
        
        CONVERSION["Conversion Methods<br/>• py_converter<br/>• to_object<br/>• as_error_value<br/>• as_python<br/>• as_kwargs"]
        
        BASIC["Basic Type Validation<br/>• validate_str<br/>• validate_bytes<br/>• validate_bool<br/>• validate_int<br/>• validate_float<br/>• validate_decimal"]
        
        TEMPORAL["Temporal Type Validation<br/>• validate_date<br/>• validate_time<br/>• validate_datetime<br/>• validate_timedelta"]
        
        COLLECTION["Collection Validation<br/>• validate_dict<br/>• validate_list<br/>• validate_tuple<br/>• validate_set<br/>• validate_frozenset<br/>• validate_iter"]
        
        STRUCTURED["Structured Validation<br/>• validate_args<br/>• validate_args_v3<br/>• validate_dataclass_args<br/>• validate_model_fields"]
        
        INPUT --> CONVERSION
        INPUT --> BASIC
        INPUT --> TEMPORAL
        INPUT --> COLLECTION
        INPUT --> STRUCTURED
    end
    
    subgraph "Associated Types"
        DICT["Dict<'a>:<br/>ValidatedDict"]
        LIST["List<'a>:<br/>ValidatedList"]
        TUPLE["Tuple<'a>:<br/>ValidatedTuple"]
        SET["Set<'a>:<br/>ValidatedSet"]
        ARGS["Arguments<'a>"]
        
        COLLECTION --> DICT
        COLLECTION --> LIST
        COLLECTION --> TUPLE
        COLLECTION --> SET
        STRUCTURED --> ARGS
    end
```

**Sources:** [src/input/input_abstract.rs:58-183]()

### Key Method Categories

| Category | Methods | Return Type | Purpose |
|----------|---------|-------------|---------|
| **Type Checking** | `is_none()` | `bool` | Check if input represents None/null |
| **Conversion** | `py_converter()`, `to_object()` | Python object | Convert to PyO3 types |
| **Primitives** | `validate_str()`, `validate_int()`, `validate_bool()` | `ValMatch<T>` | Extract basic types with coercion |
| **Exact Matching** | `exact_int()`, `exact_str()` | `ValResult<T>` | Extract types without coercion |
| **Collections** | `validate_dict()`, `validate_list()` | `ValMatch<Self::Dict>` | Extract collection types |
| **Temporal** | `validate_date()`, `validate_datetime()` | `ValMatch<EitherDate>` | Parse date/time values |

**Sources:** [src/input/input_abstract.rs:58-183]()

## Three Input Implementations

The trait has three primary implementations for different input sources, organized in a module hierarchy.

```mermaid
graph LR
    subgraph "Input Sources"
        PY["Python Objects<br/>Bound&lt;PyAny&gt;"]
        JSON["JSON Values<br/>JsonValue&lt;'data&gt;"]
        STR["String Mappings<br/>StringMapping&lt;'py&gt;<br/>str"]
    end
    
    subgraph "Implementation Files"
        PY_IMPL["input_python.rs<br/>impl Input for Bound&lt;PyAny&gt;"]
        JSON_IMPL["input_json.rs<br/>impl Input for JsonValue<br/>impl Input for str"]
        STR_IMPL["input_string.rs<br/>impl Input for StringMapping"]
    end
    
    PY --> PY_IMPL
    JSON --> JSON_IMPL
    STR --> STR_IMPL
    
    subgraph "Validator Usage"
        VAL["CombinedValidator::validate<br/>(generic over Input)"]
    end
    
    PY_IMPL --> VAL
    JSON_IMPL --> VAL
    STR_IMPL --> VAL
```

**Sources:** [src/input/input_python.rs:94-693](), [src/input/input_json.rs:47-392](), [src/input/input_string.rs:65-256]()

### Bound\<PyAny\> Implementation

The Python implementation in [src/input/input_python.rs:94-693]() is the most feature-complete, supporting:

- **Type coercion:** In lax mode, converts between compatible types (e.g., int → str, float → int)
- **Subclass handling:** Distinguishes between exact instances and subclasses using `downcast_exact` vs `downcast`
- **Special Python types:** Enums, Decimal, Fraction, bytearray
- **Attribute access:** `from_attributes` support via `GenericPyMapping::GetAttr`

```mermaid
graph TB
    subgraph "Bound&lt;PyAny&gt; Validation Flow"
        INPUT["Input: Bound&lt;PyAny&gt;"]
        
        EXACT["Check Exact Type<br/>is_exact_instance_of"]
        SUBCLASS["Check Subclass<br/>is_instance_of"]
        COERCE["Lax Coercion<br/>str→int, float→int<br/>bytes→str, etc."]
        
        INPUT --> EXACT
        EXACT -->|"Success"| EXACT_MATCH["ValidationMatch::exact"]
        EXACT -->|"Fail"| SUBCLASS
        SUBCLASS -->|"Success"| STRICT_MATCH["ValidationMatch::strict"]
        SUBCLASS -->|"Fail & !strict"| COERCE
        COERCE -->|"Success"| LAX_MATCH["ValidationMatch::lax"]
        COERCE -->|"Fail"| ERROR["ValError"]
    end
```

**Example validation path for integers:**

[src/input/input_python.rs:267-307]() shows the integer validation logic:
1. Check `is_exact_instance_of::<PyInt>()` → `Exactness::Exact`
2. Check `is_instance_of::<PyInt>()` (but not bool) → `Exactness::Strict`
3. In lax mode, try coercion from string, float, decimal, fraction, enum → `Exactness::Lax`

**Sources:** [src/input/input_python.rs:94-693]()

### JsonValue Implementation

The JSON implementation in [src/input/input_json.rs:47-392]() handles data parsed by the `jiter` crate:

- **Strict type matching:** JSON types map directly (JSON string → strict string, JSON int → exact int)
- **Limited coercion:** Supports lax conversions like bool → int, int → float, str → parsed types
- **Array as multiple types:** JSON arrays can be validated as lists, tuples, sets, or frozensets
- **No attribute access:** Cannot use `from_attributes` since JSON has no object attributes

```mermaid
graph TB
    subgraph "JsonValue Type Mapping"
        JSON_NULL["JsonValue::Null"] --> NONE["is_none → true"]
        JSON_BOOL["JsonValue::Bool"] --> BOOL_EXACT["validate_bool<br/>→ Exact"]
        JSON_INT["JsonValue::Int"] --> INT_EXACT["validate_int<br/>→ Exact"]
        JSON_BIGINT["JsonValue::BigInt"] --> INT_EXACT
        JSON_FLOAT["JsonValue::Float"] --> FLOAT_EXACT["validate_float<br/>→ Exact"]
        JSON_STR["JsonValue::Str"] --> STR_STRICT["validate_str<br/>→ Strict"]
        JSON_ARRAY["JsonValue::Array"] --> LIST_EXACT["validate_list<br/>→ Exact"]
        JSON_ARRAY --> SET_STRICT["validate_set<br/>→ Strict"]
        JSON_OBJ["JsonValue::Object"] --> DICT["validate_dict"]
    end
```

**Note on exactness:** JSON strings return `Exactness::Strict` rather than `Exact` because strings in JSON can represent other types (UUID, date) more precisely. See [src/input/input_json.rs:133-145]() for the rationale.

**Sources:** [src/input/input_json.rs:47-392]()

### str and StringMapping Implementations

The string implementations support validating from URL query parameters and form data:

- **`str` implementation** [src/input/input_json.rs:395-546](): Parses primitive types from strings, always returns lax matches
- **`StringMapping` implementation** [src/input/input_string.rs:65-256](): Handles nested dicts where both keys and values are strings or dicts

The `StringMapping` enum distinguishes between:
```rust
pub enum StringMapping<'py> {
    String(Bound<'py, PyString>),
    Mapping(Bound<'py, PyDict>),
}
```

**Sources:** [src/input/input_json.rs:395-546](), [src/input/input_string.rs:25-256]()

## ValidationMatch and Exactness

The `ValidationMatch<T>` wrapper type tracks how precisely an input matched the expected type, which is critical for union disambiguation.

### ValidationMatch Structure

```mermaid
graph LR
    subgraph "ValidationMatch&lt;T&gt;"
        VM["ValidationMatch&lt;T&gt;(T, Exactness)"]
        
        CONSTRUCT["Construction<br/>• exact(T)<br/>• strict(T)<br/>• lax(T)"]
        
        CONSUME["Consumption<br/>• unpack(state)<br/>• require_exact()<br/>• into_inner()"]
        
        VM --> CONSTRUCT
        VM --> CONSUME
    end
    
    subgraph "Exactness Enum"
        EXACT["Exact:<br/>Type matches exactly"]
        STRICT["Strict:<br/>Compatible subtype"]
        LAX["Lax:<br/>Coerced/converted"]
        
        EXACT -->|"Highest priority"| PRIORITY["Union Selection"]
        STRICT --> PRIORITY
        LAX -->|"Lowest priority"| PRIORITY
    end
```

**Sources:** [src/input/return_enums.rs:29-60](), [src/validators/mod.rs]() (Exactness enum definition)

### Exactness Levels

| Level | Meaning | Examples | Union Priority |
|-------|---------|----------|----------------|
| **Exact** | Precise type match | `PyInt` (not subclass), JSON bool | Highest (1) |
| **Strict** | Compatible type | `PyInt` subclass, JSON string | Medium (2) |
| **Lax** | Coerced/converted | "123" → int, 1.0 → int | Lowest (3) |

The `ValidationState` tracks the minimum exactness encountered during validation via `floor_exactness()`, which is used by union validators to select the best matching alternative.

**Implementation:** [src/input/return_enums.rs:52-55]() shows how `unpack()` updates the validation state's exactness floor.

**Sources:** [src/input/return_enums.rs:29-60]()

## Associated Types and Traits

The `Input` trait uses associated types to represent validated collections, allowing different implementations to return different concrete types while maintaining a common interface.

### Associated Type Hierarchy

```mermaid
graph TB
    subgraph "Input Associated Types"
        INPUT["Input&lt;'py&gt;"]
        
        DICT["type Dict&lt;'a&gt;:<br/>ValidatedDict&lt;'py&gt;"]
        LIST["type List&lt;'a&gt;:<br/>ValidatedList&lt;'py&gt;"]
        TUPLE["type Tuple&lt;'a&gt;:<br/>ValidatedTuple&lt;'py&gt;"]
        SET["type Set&lt;'a&gt;:<br/>ValidatedSet&lt;'py&gt;"]
        ARGS["type Arguments&lt;'a&gt;"]
        
        INPUT --> DICT
        INPUT --> LIST
        INPUT --> TUPLE
        INPUT --> SET
        INPUT --> ARGS
    end
    
    subgraph "Concrete Implementations"
        PY_DICT["GenericPyMapping<br/>• Dict(&PyDict)<br/>• Mapping(&PyMapping)<br/>• GetAttr(PyAny, Option&lt;PyDict&gt;)"]
        
        JSON_DICT["&JsonObject"]
        
        PY_LIST["PySequenceIterable<br/>• List, Tuple, Set<br/>• FrozenSet, Iterator"]
        
        JSON_LIST["&JsonArray"]
        
        DICT --> PY_DICT
        DICT --> JSON_DICT
        LIST --> PY_LIST
        TUPLE --> PY_LIST
        SET --> PY_LIST
        LIST --> JSON_LIST
        TUPLE --> JSON_LIST
        SET --> JSON_LIST
    end
```

**Sources:** [src/input/input_abstract.rs:118-183](), [src/input/input_python.rs:844-903](), [src/input/input_json.rs:220-280]()

### ValidatedDict Trait

Defined in [src/input/input_abstract.rs:239-257](), this trait provides a uniform interface for dictionary-like inputs:

```rust
pub trait ValidatedDict<'py> {
    type Key<'a>: BorrowInput<'py> + Clone + Into<LocItem>;
    type Item<'a>: BorrowInput<'py>;
    
    fn get_item<'k>(&self, key: &'k LookupKey) 
        -> ValResult<Option<(&'k LookupPath, Self::Item<'_>)>>;
    fn iterate<'a, R>(&'a self, consumer: impl ConsumeIterator<...>) -> ValResult<R>;
    fn last_key(&self) -> Option<Self::Key<'_>>;
}
```

**Key implementations:**
- `GenericPyMapping` [src/input/input_python.rs:851-902](): Handles dicts, mappings, and attribute access
- `&JsonObject` [src/input/input_json.rs:573-598](): Iterates JSON object key-value pairs

**Sources:** [src/input/input_abstract.rs:239-257](), [src/input/input_python.rs:851-902](), [src/input/input_json.rs:573-598]()

### ValidatedList/Tuple/Set Traits

These traits [src/input/input_abstract.rs:260-279]() provide iteration over sequence types:

- **ValidatedList:** Returns length hint and iterates with `PyResult<Item>`
- **ValidatedTuple:** Similar to list but with `try_for_each` for early exit
- **ValidatedSet:** No length guarantee, just iteration

The `PySequenceIterable` enum [src/input/input_python.rs:907-975]() unifies Python sequence types:
```rust
pub enum PySequenceIterable<'a, 'py> {
    List(&'a Bound<'py, PyList>),
    Tuple(&'a Bound<'py, PyTuple>),
    Set(&'a Bound<'py, PySet>),
    FrozenSet(&'a Bound<'py, PyFrozenSet>),
    Iterator(Bound<'py, PyIterator>),
}
```

**Sources:** [src/input/input_abstract.rs:260-279](), [src/input/input_python.rs:907-975]()

## Type Conversion Methods

The `Input` trait provides methods for extracting and converting values with different strictness levels.

### Conversion Method Patterns

```mermaid
graph TB
    subgraph "Validation Methods"
        VALIDATE["validate_TYPE(strict: bool)<br/>→ ValMatch&lt;T&gt;"]
        EXACT["exact_TYPE()<br/>→ ValResult&lt;T&gt;"]
        
        VALIDATE -->|"strict=true"| STRICT_PATH["Strict Path<br/>No coercion"]
        VALIDATE -->|"strict=false"| LAX_PATH["Lax Path<br/>Allow coercion"]
        
        STRICT_PATH --> EXACT_OR_STRICT["Exact or Strict match"]
        LAX_PATH --> ANY_MATCH["Exact, Strict, or Lax"]
        
        EXACT --> REQUIRE_EXACT["Only Exact matches<br/>reject_subclasses"]
    end
```

**Sources:** [src/input/input_abstract.rs:88-116]()

### String Validation Example

The string validation demonstrates the three-tier matching system:

[src/input/input_python.rs:166-211]() shows:

1. **Exact match:** `downcast_exact::<PyString>()` returns `ValidationMatch::exact`
2. **Strict match:** `downcast::<PyString>()` (subclass) forces through rust string and returns `ValidationMatch::strict`
3. **Lax conversions** (if `!strict`):
   - `PyBytes` decoded as UTF-8
   - `PyByteArray` decoded as UTF-8
   - Numbers converted to string (if `coerce_numbers_to_str`)
   - Enum `.value` attribute
   
All lax conversions return `ValidationMatch::lax`.

**Sources:** [src/input/input_python.rs:166-211]()

### Integer Validation Example

Integer validation [src/input/input_python.rs:267-307]() follows a similar pattern but includes special handling for booleans:

```mermaid
graph TB
    INPUT["Input Value"]
    
    EXACT_INT["is_exact_instance_of<br/>PyInt?"]
    INSTANCE_INT["is_instance_of<br/>PyInt?"]
    BOOL_CHECK["is PyBool?"]
    
    INPUT --> EXACT_INT
    EXACT_INT -->|"Yes"| EXACT_RESULT["Exact match<br/>EitherInt::Py"]
    EXACT_INT -->|"No"| INSTANCE_INT
    
    INSTANCE_INT -->|"Yes"| BOOL_CHECK
    BOOL_CHECK -->|"Yes & strict"| ERROR["ValError"]
    BOOL_CHECK -->|"Yes & !strict"| LAX_BOOL["Lax match"]
    BOOL_CHECK -->|"No"| STRICT_RESULT["Strict match<br/>EitherInt::upcast"]
    
    INSTANCE_INT -->|"No & !strict"| LAX_CONV["Lax conversions<br/>• str_as_int<br/>• float_as_int<br/>• decimal_as_int<br/>• fraction_as_int"]
```

The `EitherInt` enum [src/input/return_enums.rs:562-641]() represents integers from different sources:
```rust
pub enum EitherInt<'py> {
    I64(i64),
    U64(u64),
    BigInt(BigInt),
    Py(Bound<'py, PyAny>),
}
```

**Sources:** [src/input/input_python.rs:267-307](), [src/input/return_enums.rs:562-641]()

## BorrowInput Trait

The `BorrowInput` trait [src/input/input_abstract.rs:190-200]() solves the problem that collection iterators may return owned or borrowed values, but validators need to borrow them uniformly.

```rust
pub trait BorrowInput<'py> {
    type Input: Input<'py> + ?Sized;
    fn borrow_input(&self) -> &Self::Input;
}
```

### Usage Pattern

When iterating collections, items may be owned or borrowed:

```mermaid
graph LR
    subgraph "Collection Iterator"
        ITER["iter.next()"]
        OWNED["Owned: JsonValue"]
        BORROWED["Borrowed: &Bound&lt;PyAny&gt;"]
        
        ITER --> OWNED
        ITER --> BORROWED
    end
    
    subgraph "BorrowInput Abstraction"
        BORROW["item.borrow_input()"]
        
        OWNED --> BORROW
        BORROWED --> BORROW
    end
    
    subgraph "Validator"
        VALIDATE["validator.validate(py, input, state)"]
        BORROW --> VALIDATE
    end
```

**Implementations:**
- `impl BorrowInput for &T` [src/input/input_abstract.rs:195-200](): Borrowed values borrow themselves
- `impl BorrowInput for Bound<PyAny>` [src/input/input_python.rs:695-700](): Owned Python objects borrow themselves
- `impl BorrowInput for JsonValue` [src/input/input_json.rs:562-567](): Owned JSON values borrow themselves

This abstraction is used extensively in collection validators like [src/input/return_enums.rs:121-164]() where `validate_iter_to_vec` accepts `impl BorrowInput<'py>`.

**Sources:** [src/input/input_abstract.rs:190-200](), [src/input/input_python.rs:695-707](), [src/input/input_json.rs:548-567]()

## Arguments and Keyword Handling

The `Arguments`, `PositionalArgs`, and `KeywordArgs` traits provide structured access to function call arguments.

### Arguments Trait Hierarchy

```mermaid
graph TB
    subgraph "Arguments Traits"
        ARGS["Arguments&lt;'py&gt;<br/>args() + kwargs()"]
        
        POS["PositionalArgs&lt;'py&gt;<br/>len() + get_item() + iter()"]
        KW["KeywordArgs&lt;'py&gt;<br/>len() + get_item() + iter()"]
        
        ARGS --> POS
        ARGS --> KW
    end
    
    subgraph "Python Implementation"
        PY_ARGS["PyArgs<br/>• PyPosArgs(PyTuple)<br/>• PyKwargs(PyDict)"]
        
        PY_ARGS --> POS
        PY_ARGS --> KW
    end
    
    subgraph "JSON Implementation"
        JSON_ARGS["JsonArgs<br/>• args: [JsonValue]<br/>• kwargs: JsonObject"]
        
        JSON_ARGS --> POS
        JSON_ARGS --> KW
    end
    
    subgraph "Usage"
        INIT["__init__ validator"]
        DC["Dataclass validator"]
        
        PY_ARGS --> INIT
        PY_ARGS --> DC
        JSON_ARGS --> INIT
        JSON_ARGS --> DC
    end
```

**Sources:** [src/input/input_abstract.rs:202-228](), [src/input/input_python.rs:766-842](), [src/input/input_json.rs:639-700]()

### Arguments Validation

The `validate_args()` method [src/input/input_python.rs:121-135]() accepts multiple input formats:

1. **PyDict:** Becomes kwargs only
2. **ArgsKwargs:** Extracted tuple and dict
3. **PyTuple/PyList:** Becomes args only

The `validate_dataclass_args()` method [src/input/input_python.rs:147-164]() has similar behavior but returns a dataclass-specific error if validation fails.

For JSON inputs [src/input/input_json.rs:99-126]():
- **JsonValue::Object** → kwargs only
- **JsonValue::Array** → args only

**Sources:** [src/input/input_python.rs:121-164](), [src/input/input_json.rs:99-126]()

## Input Type Identification

The `InputType` enum [src/input/input_abstract.rs:17-50]() distinguishes between input sources:

```rust
pub enum InputType {
    Python,
    Json,
    String,
}
```

This is used primarily for error messages and context tracking. The validators themselves are generic over the `Input` trait and don't need to know the concrete type.

**Sources:** [src/input/input_abstract.rs:17-50]()

## Never Type for Unsupported Operations

The `Never` enum [src/input/input_abstract.rs:283-380]() implements all associated traits but marks all methods as `unreachable!()`. This is used when an input type doesn't support certain operations:

- `str` implementation uses `Never` for `Dict`, `List`, `Tuple`, `Set` types
- Allows the trait to remain uniform while preventing impossible operations at compile time

**Sources:** [src/input/input_abstract.rs:283-380](), [src/input/input_json.rs:411-505]()

## Error Value Conversion

Every `Input` implementation must provide `as_error_value()` [src/input/input_abstract.rs:66]() which converts the input to an `InputValue` enum for error reporting:

```rust
pub enum InputValue {
    Python(Py<PyAny>),
    Json(Arc<JsonValue<'static>>),
}
```

This allows validation errors to capture and display the problematic input regardless of its source type.

**Sources:** [src/input/input_abstract.rs:66](), [src/input/input_python.rs:100-102](), [src/input/input_json.rs:53-56]()

---

# Page: Type Conversion

# Type Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/input/input_abstract.rs](src/input/input_abstract.rs)
- [src/input/input_json.rs](src/input/input_json.rs)
- [src/input/input_python.rs](src/input/input_python.rs)
- [src/input/input_string.rs](src/input/input_string.rs)
- [src/input/mod.rs](src/input/mod.rs)
- [src/input/return_enums.rs](src/input/return_enums.rs)

</details>



## Overview

Type conversion is the system by which pydantic-core transforms input values from various sources (Python objects, JSON, URL strings) into validated, typed output values. This system operates as a key component of the validation pipeline, determining which input types can be accepted for each target type and how they should be converted.

The type conversion system implements both **strict** and **lax** validation modes, tracks conversion **exactness** for union disambiguation, and uses specialized **Either\*** enum types to efficiently represent values that may originate from different input sources. For information about how converted values flow through the validation pipeline, see [Data Flow](#2.3). For details on specific validators that use these conversions, see [Basic Type Validators](#5.2).

**Sources**: [src/input/input_abstract.rs:54-183](), [src/input/return_enums.rs:29-60]()

## Validation Modes

The type conversion system operates in two primary modes that control the permissiveness of type coercion:

| Mode | Description | Use Case |
|------|-------------|----------|
| **Strict** | Only accepts input types that closely match the target type. May allow subclasses but minimal coercion. | Schema validation with `strict=True`, dataclass validation |
| **Lax** | Allows broader type coercion from compatible types (e.g., strings to numbers, numbers to strings). | JSON parsing, form data, default validation mode |

The `strict` parameter is passed to all `validate_*` methods in the `Input` trait and determines which conversion paths are available.

```mermaid
graph TB
    INPUT["Input Value"]
    STRICT_CHECK{"strict mode?"}
    EXACT_MATCH{"Exact type<br/>match?"}
    STRICT_MATCH{"Strict type<br/>match?"}
    LAX_CONVERT{"Can lax<br/>convert?"}
    
    SUCCESS_EXACT["ValidationMatch::exact(value)"]
    SUCCESS_STRICT["ValidationMatch::strict(value)"]
    SUCCESS_LAX["ValidationMatch::lax(value)"]
    ERROR["ValError"]
    
    INPUT --> STRICT_CHECK
    STRICT_CHECK -->|"true"| EXACT_MATCH
    STRICT_CHECK -->|"false"| EXACT_MATCH
    
    EXACT_MATCH -->|"yes"| SUCCESS_EXACT
    EXACT_MATCH -->|"no"| STRICT_MATCH
    
    STRICT_MATCH -->|"yes"| SUCCESS_STRICT
    STRICT_MATCH -->|"no"| LAX_CONVERT
    
    LAX_CONVERT -->|"yes, !strict"| SUCCESS_LAX
    LAX_CONVERT -->|"no or strict"| ERROR
```

**Diagram: Validation Mode Decision Flow**

**Sources**: [src/input/input_python.rs:166-211](), [src/input/input_python.rs:244-265](), [src/input/input_python.rs:267-307]()

### Strict Mode Examples

In strict mode for Python inputs:

- **Integers**: Accepts exact `int` instances and int subclasses (excluding `bool`), but rejects strings, floats, or other convertible types.
- **Strings**: Accepts exact `str` instances and str subclasses, but rejects `bytes`, numbers, or other types.
- **Booleans**: Accepts only `bool` instances, rejecting integers, strings, or floats.

```python
# Strict mode conversions (conceptual examples)
validate_int(42, strict=True)        # ✓ Exact match
validate_int(True, strict=True)      # ✗ bool subclass rejected
validate_int("42", strict=True)      # ✗ String rejected
validate_int(42.0, strict=True)      # ✗ Float rejected
```

**Sources**: [src/input/input_python.rs:267-307](), [src/input/input_python.rs:244-265]()

### Lax Mode Examples

In lax mode, broader conversions are permitted:

- **Integers**: Accepts strings (parsed), floats (truncated), decimals, fractions, and enum values.
- **Strings**: Accepts `bytes` (decoded), `bytearray` (decoded), numbers (stringified with `coerce_numbers_to_str`), and enum values.
- **Booleans**: Accepts strings (`"true"`, `"false"`, etc.), integers (`0`, `1`), and floats that equal 0 or 1.

```python
# Lax mode conversions (conceptual examples)
validate_int("42", strict=False)        # ✓ Parsed from string
validate_int(42.7, strict=False)        # ✓ Truncated to 42
validate_str(42, strict=False, coerce_numbers_to_str=True)  # ✓ "42"
validate_bool("true", strict=False)     # ✓ Parsed to True
validate_bool(1, strict=False)          # ✓ Converted to True
```

**Sources**: [src/input/input_python.rs:166-211](), [src/input/input_python.rs:285-304](), [src/input/shared.rs]()

## Exactness Tracking

The `ValidationMatch<T>` wrapper tracks the **exactness** of type conversions using the `Exactness` enum, which has three levels:

| Exactness | Meaning | Example |
|-----------|---------|---------|
| `Exact` | Input is the exact target type (not a subclass or conversion). | `int` → `int` validation |
| `Strict` | Input is a compatible type requiring minimal conversion or is a subclass. | `bool` → `int` (subclass), JSON string → string (not exact because strings can represent UUIDs/dates) |
| `Lax` | Input was coerced from a different type. | `"42"` → `int`, `42` → `str` |

This tracking is critical for **union disambiguation**: when validating a union type, pydantic-core prefers exact matches over strict matches over lax matches to determine which union member best fits the input.

**Sources**: [src/validators/mod.rs:Exactness](), [src/input/return_enums.rs:29-60]()

### ValidationMatch Structure

```mermaid
classDiagram
    class ValidationMatch~T~ {
        -T value
        -Exactness exactness
        +new(value: T, exactness: Exactness) ValidationMatch~T~
        +exact(value: T) ValidationMatch~T~
        +strict(value: T) ValidationMatch~T~
        +lax(value: T) ValidationMatch~T~
        +require_exact() Option~T~
        +unpack(state: ValidationState) T
        +into_inner() T
    }
    
    class Exactness {
        <<enumeration>>
        Exact
        Strict
        Lax
    }
    
    ValidationMatch --> Exactness : contains
```

**Diagram: ValidationMatch Structure**

The `ValidationMatch` methods provide convenient constructors and extractors:

- **Constructors**: `exact()`, `strict()`, `lax()` create matches with the corresponding exactness level.
- **require_exact()**: Returns `Some(value)` only if exactness is `Exact`, used for strict union member checking.
- **unpack()**: Extracts the value and updates the `ValidationState` to floor its exactness to the minimum seen.
- **into_inner()**: Extracts the value without affecting state.

**Sources**: [src/input/return_enums.rs:29-60]()

### Exactness in Python Input

```mermaid
graph LR
    subgraph "String Validation"
        STR_INPUT["Input: PyAny"]
        STR_EXACT{"downcast_exact<br/>&lt;PyString&gt;?"}
        STR_SUBCLASS{"downcast<br/>&lt;PyString&gt;?"}
        STR_LAX{"!strict &&<br/>can convert?"}
        
        STR_EXACT_RESULT["ValidationMatch::exact"]
        STR_STRICT_RESULT["ValidationMatch::strict"]
        STR_LAX_RESULT["ValidationMatch::lax"]
        STR_ERROR["ValError"]
        
        STR_INPUT --> STR_EXACT
        STR_EXACT -->|"yes"| STR_EXACT_RESULT
        STR_EXACT -->|"no"| STR_SUBCLASS
        STR_SUBCLASS -->|"yes"| STR_STRICT_RESULT
        STR_SUBCLASS -->|"no"| STR_LAX
        STR_LAX -->|"bytes/numbers"| STR_LAX_RESULT
        STR_LAX -->|"no"| STR_ERROR
    end
```

**Diagram: Exactness Determination for String Validation**

**Sources**: [src/input/input_python.rs:166-211]()

### Exactness in JSON Input

For JSON inputs, exactness semantics differ because JSON has a limited type system:

- **JSON strings** return `Strict` (not `Exact`) because strings may represent other types like UUIDs or dates.
- **JSON integers/floats** return `Exact` since they are unambiguous primitive values.
- **Conversions** (e.g., JSON bool → int) return `Lax`.

```mermaid
graph TD
    JSON_STR["JsonValue::Str"]
    JSON_INT["JsonValue::Int"]
    JSON_BOOL["JsonValue::Bool"]
    
    STR_STRICT["ValidationMatch::strict<br/>(strings can encode dates/UUIDs)"]
    INT_EXACT["ValidationMatch::exact"]
    INT_FROM_BOOL["ValidationMatch::lax<br/>(bool → int conversion)"]
    
    JSON_STR -->|"validate_str"| STR_STRICT
    JSON_INT -->|"validate_int"| INT_EXACT
    JSON_BOOL -->|"validate_int (!strict)"| INT_FROM_BOOL
```

**Diagram: JSON Exactness Semantics**

**Sources**: [src/input/input_json.rs:128-145](), [src/input/input_json.rs:177-186]()

## Either\* Types

The conversion system uses specialized enum types prefixed with `Either` to efficiently represent values that may originate from different input sources without unnecessary copying:

| Type | Variants | Purpose |
|------|----------|---------|
| `EitherString<'a, 'py>` | `Cow<'a, str>`, `Py<PyString>` | String values from JSON/Rust or Python |
| `EitherBytes<'a, 'py>` | `Cow<'a, [u8]>`, `Py<PyBytes>` | Byte values from JSON/Rust or Python |
| `EitherInt<'py>` | `I64(i64)`, `U64(u64)`, `BigInt(BigInt)`, `Py(Bound<PyAny>)` | Integer values of varying sizes |
| `EitherFloat<'py>` | `F64(f64)`, `Py(Bound<PyFloat>)` | Float values from JSON or Python |
| `EitherDate<'py>` | `Py(Bound<PyDate>)`, `Raw(speedate::Date)` | Date values from Python or parsed strings |
| `EitherDateTime<'py>` | `Py(Bound<PyDateTime>)`, `Raw(speedate::DateTime)` | Datetime values from Python or parsed strings |
| `EitherTime<'py>` | `Py(Bound<PyTime>)`, `Raw(speedate::Time)` | Time values from Python or parsed strings |
| `EitherTimedelta<'py>` | Multiple variants including Python and Duration | Timedelta values from various sources |
| `EitherComplex<'py>` | `Complex([f64; 2])`, `Py(Bound<PyComplex>)` | Complex numbers from arrays or Python |

**Sources**: [src/input/return_enums.rs:471-558](), [src/input/datetime.rs]()

### EitherInt Details

The `EitherInt` enum handles integers of various sizes efficiently:

```mermaid
classDiagram
    class EitherInt~py~ {
        <<enumeration>>
        I64(i64)
        U64(u64)
        BigInt(BigInt)
        Py(Bound~PyAny~)
        +upcast(py_any: Bound~PyAny~) EitherInt
        +into_i64(py: Python) i64
        +as_int() Int
        +as_bool() Option~bool~
    }
    
    class Int {
        <<enumeration>>
        I64(i64)
        Big(BigInt)
    }
    
    EitherInt --> Int : converts to
```

**Diagram: EitherInt Structure**

The `upcast()` method converts Python int subclasses to pure Python ints, ensuring consistent behavior:

- Extracts `i64` if the value fits in 64 bits.
- Falls back to `BigInt` for larger values.
- Used to normalize `bool` (int subclass) to `int` in lax mode.

**Sources**: [src/input/return_enums.rs:562-641]()

### EitherString Usage Pattern

```mermaid
sequenceDiagram
    participant V as Validator
    participant I as Input
    participant ES as EitherString
    
    V->>I: validate_str(strict=false)
    alt Exact PyString
        I->>ES: EitherString::Py(py_string)
        I->>V: ValidationMatch::exact(ES)
    else PyString Subclass
        I->>ES: EitherString::Cow(rust_string)
        I->>V: ValidationMatch::strict(ES)
    else Lax: bytes
        I->>ES: EitherString::Cow(decoded_string)
        I->>V: ValidationMatch::lax(ES)
    end
    
    V->>ES: as_cow() or as_py_string()
    ES->>V: Efficient access without copying
```

**Diagram: EitherString Usage in Validation**

**Sources**: [src/input/return_enums.rs:471-517](), [src/input/input_python.rs:166-211]()

## Input Trait

The `Input` trait defines the interface that all input sources must implement, providing a uniform API for type conversion regardless of the input source (Python objects, JSON, strings).

```mermaid
classDiagram
    class Input~py~ {
        <<trait>>
        +as_error_value() InputValue
        +is_none() bool
        +as_python() Option~Bound~PyAny~~
        +as_kwargs(py: Python) Option~Bound~PyDict~~
        +validate_str(strict: bool, coerce: bool) ValidationMatch~EitherString~
        +validate_bytes(strict: bool, mode: ValBytesMode) ValidationMatch~EitherBytes~
        +validate_bool(strict: bool) ValidationMatch~bool~
        +validate_int(strict: bool) ValidationMatch~EitherInt~
        +validate_float(strict: bool) ValidationMatch~EitherFloat~
        +validate_decimal(strict: bool, py: Python) ValidationMatch~PyAny~
        +validate_dict(strict: bool) ValidationMatch~Dict~
        +validate_list(strict: bool) ValidationMatch~List~
        +validate_tuple(strict: bool) ValidationMatch~Tuple~
        +validate_set(strict: bool) ValidationMatch~Set~
        +validate_date(strict: bool, mode: TemporalUnitMode) ValidationMatch~EitherDate~
        +validate_time(strict: bool, overflow: MicrosecondsPrecisionOverflowBehavior) ValidationMatch~EitherTime~
        +validate_datetime(...) ValidationMatch~EitherDateTime~
        +validate_timedelta(...) ValidationMatch~EitherTimedelta~
        +validate_complex(strict: bool, py: Python) ValidationMatch~EitherComplex~
    }
    
    class BoundPyAny {
        Bound~PyAny~
    }
    
    class JsonValue {
        JsonValue
    }
    
    class str {
        str
    }
    
    class StringMapping {
        StringMapping
    }
    
    BoundPyAny ..|> Input : implements
    JsonValue ..|> Input : implements
    str ..|> Input : implements
    StringMapping ..|> Input : implements
```

**Diagram: Input Trait and Implementations**

Each `validate_*` method:
- Takes a `strict: bool` parameter controlling validation mode.
- Returns `ValResult<ValidationMatch<T>>` wrapping the converted value with exactness tracking.
- May return `ValError` if conversion is not possible.

**Sources**: [src/input/input_abstract.rs:58-183]()

### Input Implementations

| Implementation | Source File | Input Type | Use Case |
|----------------|-------------|------------|----------|
| `Bound<'py, PyAny>` | [src/input/input_python.rs:94-693]() | Python objects from Python API | Standard validation of Python values |
| `JsonValue<'data>` | [src/input/input_json.rs:47-392]() | Parsed JSON via jiter | JSON string validation, API responses |
| `str` | [src/input/input_json.rs:395-546]() | Raw string slices | URL/query string parsing, JSON object keys |
| `StringMapping<'py>` | [src/input/input_string.rs:25-256]() | String or dict from URL parsing | Form data, URL-encoded payloads |

**Sources**: [src/input/input_python.rs:94](), [src/input/input_json.rs:47](), [src/input/input_string.rs:25]()

## Type-Specific Conversion Rules

### Integer Conversion

The integer conversion logic handles multiple source types and size considerations:

```mermaid
graph TD
    INPUT["Input Value"]
    
    subgraph "Exact/Strict Matches"
        EXACT_INT{"is_exact_instance<br/>&lt;PyInt&gt;?"}
        IS_INT{"is_instance<br/>&lt;PyInt&gt;?"}
        IS_BOOL{"is_instance<br/>&lt;PyBool&gt;?"}
    end
    
    subgraph "Lax Conversions (!strict)"
        STR_CONV["String Parsing<br/>str_as_int()"]
        FLOAT_CONV["Float Truncation<br/>float_as_int()"]
        DECIMAL_CONV["Decimal Conversion<br/>decimal_as_int()"]
        FRACTION_CONV["Fraction Conversion<br/>fraction_as_int()"]
        ENUM_CONV["Enum Value Extraction"]
    end
    
    EXACT["ValidationMatch::exact<br/>EitherInt::Py"]
    STRICT["ValidationMatch::strict<br/>EitherInt (upcast)"]
    LAX["ValidationMatch::lax<br/>EitherInt::I64/BigInt"]
    ERROR["ValError::IntType"]
    
    INPUT --> EXACT_INT
    EXACT_INT -->|"yes"| EXACT
    EXACT_INT -->|"no"| IS_INT
    
    IS_INT -->|"yes"| IS_BOOL
    IS_BOOL -->|"no"| STRICT
    IS_BOOL -->|"yes && strict"| ERROR
    IS_BOOL -->|"yes && !strict"| LAX
    
    IS_INT -->|"no"| STR_CONV
    STR_CONV -->|"success"| LAX
    STR_CONV -->|"fail"| FLOAT_CONV
    FLOAT_CONV -->|"success"| LAX
    FLOAT_CONV -->|"fail"| DECIMAL_CONV
    DECIMAL_CONV -->|"success"| LAX
    DECIMAL_CONV -->|"fail"| FRACTION_CONV
    FRACTION_CONV -->|"success"| LAX
    FRACTION_CONV -->|"fail"| ENUM_CONV
    ENUM_CONV -->|"success"| LAX
    ENUM_CONV -->|"fail"| ERROR
```

**Diagram: Integer Validation Decision Tree (Python Input)**

**Key conversion functions**:
- `str_as_int()`: Parses decimal/hex/octal/binary string representations
- `float_as_int()`: Truncates floats to integers (rejects `inf`, `nan`)
- `decimal_as_int()`: Converts `decimal.Decimal` to integer
- `fraction_as_int()`: Converts `fractions.Fraction` to integer
- `EitherInt::upcast()`: Normalizes Python int subclasses to pure ints

**Sources**: [src/input/input_python.rs:267-307](), [src/input/shared.rs]()

### String Conversion

String validation demonstrates the most complex coercion rules:

| Source Type (Python) | Strict Mode | Lax Mode | Exactness |
|---------------------|-------------|----------|-----------|
| `str` (exact) | ✓ | ✓ | Exact |
| `str` (subclass) | ✓ | ✓ | Strict (forced to Rust string) |
| `bytes` | ✗ | ✓ (UTF-8 decode) | Lax |
| `bytearray` | ✗ | ✓ (UTF-8 decode) | Lax |
| `int` / `float` / `Decimal` | ✗ | ✓ (if `coerce_numbers_to_str`) | Lax |
| `bool` | ✗ | ✗ (excluded even with coerce) | — |
| `Enum` | ✗ | ✓ (`.value` attribute) | Lax |

The `coerce_numbers_to_str` parameter controls whether numeric types can be stringified:

```python
# With coerce_numbers_to_str=True (conceptual)
validate_str(42, strict=False, coerce=True)     # ✓ "42"
validate_str(3.14, strict=False, coerce=True)   # ✓ "3.14"
validate_str(True, strict=False, coerce=True)   # ✗ bools excluded

# With coerce_numbers_to_str=False
validate_str(42, strict=False, coerce=False)    # ✗ rejected
```

**Sources**: [src/input/input_python.rs:166-211]()

### Boolean Conversion

Boolean conversion has asymmetric behavior between strict and lax modes:

```mermaid
graph TD
    INPUT["Input Value"]
    
    EXACT{"is PyBool?"}
    STRICT_MODE{"strict?"}
    
    subgraph "Lax Conversions"
        STR_CHECK["String?"]
        INT_CHECK["Integer?"]
        FLOAT_CHECK["Float?"]
        
        STR_PARSE["str_as_bool()<br/>true/false/yes/no/on/off/1/0"]
        INT_PARSE["int_as_bool()<br/>0→false, 1→true"]
        FLOAT_INT["float_as_int()<br/>then int_as_bool()"]
    end
    
    EXACT_RESULT["ValidationMatch::exact"]
    LAX_RESULT["ValidationMatch::lax"]
    ERROR["ValError::BoolType"]
    
    INPUT --> EXACT
    EXACT -->|"yes"| EXACT_RESULT
    EXACT -->|"no"| STRICT_MODE
    STRICT_MODE -->|"true"| ERROR
    STRICT_MODE -->|"false"| STR_CHECK
    
    STR_CHECK -->|"yes"| STR_PARSE
    STR_CHECK -->|"no"| INT_CHECK
    STR_PARSE -->|"success"| LAX_RESULT
    STR_PARSE -->|"fail"| ERROR
    
    INT_CHECK -->|"yes"| INT_PARSE
    INT_CHECK -->|"no"| FLOAT_CHECK
    INT_PARSE -->|"0 or 1"| LAX_RESULT
    INT_PARSE -->|"other"| ERROR
    
    FLOAT_CHECK -->|"yes"| FLOAT_INT
    FLOAT_CHECK -->|"no"| ERROR
    FLOAT_INT -->|"0 or 1"| LAX_RESULT
    FLOAT_INT -->|"other"| ERROR
```

**Diagram: Boolean Validation Flow**

**Lax string parsing rules** (`str_as_bool`):
- **True**: `"true"`, `"t"`, `"yes"`, `"y"`, `"on"`, `"1"` (case-insensitive)
- **False**: `"false"`, `"f"`, `"no"`, `"n"`, `"off"`, `"0"` (case-insensitive)

**Lax integer rules** (`int_as_bool`):
- `0` → `false`
- `1` → `true`
- Any other integer → error

**Sources**: [src/input/input_python.rs:244-265](), [src/input/shared.rs]()

### Float Conversion

Float validation allows numeric type promotion:

| Source Type (Python) | Strict Mode | Lax Mode | Exactness |
|---------------------|-------------|----------|-----------|
| `float` (exact) | ✓ | ✓ | Exact |
| `float` (subclass/`PyFloat`) | ✓ | ✓ | Strict |
| `int` | ✗ | ✓ (promoted to float) | Strict |
| `bool` | ✗ | ✗ (rejected even in lax) | — |
| `str` | ✗ | ✓ (parsed, including `inf`, `-inf`, `nan`) | Lax |
| `Decimal` | ✗ | ✓ (via float extraction) | Strict |

**Note**: In strict mode, `bool` values are rejected for float validation despite `bool` being a subclass of `int`. In lax mode, bools are also rejected.

**Sources**: [src/input/input_python.rs:325-350]()

### Date/Time Conversion

Temporal types follow similar patterns with special handling for parsing:

```mermaid
graph TD
    subgraph "Date Validation"
        DATE_INPUT["Input"]
        DATE_EXACT{"downcast_exact<br/>&lt;PyDate&gt;?"}
        DATE_DATETIME{"is PyDateTime?"}
        DATE_SUBCLASS{"downcast<br/>&lt;PyDate&gt;?"}
        DATE_PARSE{"!strict &&<br/>bytes/string?"}
        
        DATE_INPUT --> DATE_EXACT
        DATE_EXACT -->|"yes"| DATE_EXACT_RESULT["ValidationMatch::exact"]
        DATE_EXACT -->|"no"| DATE_DATETIME
        DATE_DATETIME -->|"yes"| DATE_ERROR["Error: datetime not date"]
        DATE_DATETIME -->|"no"| DATE_SUBCLASS
        DATE_SUBCLASS -->|"yes"| DATE_STRICT_RESULT["ValidationMatch::strict"]
        DATE_SUBCLASS -->|"no"| DATE_PARSE
        DATE_PARSE -->|"yes"| DATE_PARSE_FUNC["bytes_as_date()"]
        DATE_PARSE_FUNC --> DATE_LAX_RESULT["ValidationMatch::lax"]
        DATE_PARSE -->|"no"| DATE_ERROR
    end
```

**Diagram: Date Validation Flow**

**Special datetime handling**: The system explicitly rejects `datetime` objects when validating dates to prevent implicit truncation. To convert a datetime to a date, explicit coercion is required in the schema.

**Parsing functions**:
- `bytes_as_date()`: Parses ISO 8601 date strings
- `bytes_as_time()`: Parses ISO 8601 time strings
- `bytes_as_datetime()`: Parses ISO 8601 datetime strings with timezone support
- `int_as_datetime()`, `float_as_datetime()`: Treat numbers as Unix timestamps
- `date_as_datetime()`: Converts date to datetime at midnight

**Sources**: [src/input/input_python.rs:522-547](), [src/input/input_python.rs:549-581](), [src/input/input_python.rs:583-618](), [src/input/datetime.rs]()

### Bytes Conversion

Bytes validation includes encoding/decoding based on the `ValBytesMode`:

| ValBytesMode | String Decoding | Use Case |
|--------------|-----------------|----------|
| `Utf8` | UTF-8 encoding/decoding | Standard text bytes |
| `Base64` | Base64 encoding/decoding | Binary data in JSON/URLs |
| `Hex` | Hexadecimal encoding/decoding | Compact binary representation |

```python
# Conceptual examples for different modes
validate_bytes("hello", mode=Utf8)      # b"hello"
validate_bytes("aGVsbG8=", mode=Base64) # b"hello"
validate_bytes("68656c6c6f", mode=Hex)  # b"hello"
```

For Python inputs:
- **Exact**: `bytes` exact instances
- **Strict**: `bytes` subclasses
- **Lax**: `str` (encoded per mode), `bytearray` (copied)

**Sources**: [src/input/input_python.rs:213-242](), [src/validators/bytes.rs]()

### Collection Conversion

Collections follow a pattern where exact matches are preferred, but in lax mode, any iterable can be accepted:

| Target Type | Strict Accepts | Lax Accepts | Notes |
|-------------|----------------|-------------|-------|
| `list` | `list` exact/subclass | Any iterable (excluding str, bytes, dict) | Most permissive |
| `tuple` | `tuple` exact/subclass | Any iterable (excluding str, bytes, dict) | Position-aware |
| `set` | `set` exact/subclass | Any iterable (excluding str, bytes, dict) | Uniqueness enforced |
| `frozenset` | `frozenset` exact/subclass | Any iterable (excluding str, bytes, dict) | Immutable set |
| `dict` | `dict` exact/subclass | Any `Mapping` | Key-value pairs |

**Iterables explicitly excluded**: `str`, `bytes`, `bytearray`, `dict`, and `Mapping` are excluded from list/tuple/set validation to prevent unintended iteration over characters or keys.

**Sources**: [src/input/input_python.rs:456-512](), [src/input/input_python.rs:917-942]()

## Conversion Functions

Shared conversion utilities in `src/input/shared.rs` handle the low-level parsing and coercion logic:

### String Parsing Functions

| Function | Signature | Purpose |
|----------|-----------|---------|
| `str_as_int()` | `(input, str) -> ValResult<ValidationMatch<EitherInt>>` | Parses integers from strings, supports decimal/hex/octal/binary |
| `str_as_float()` | `(input, str) -> ValResult<ValidationMatch<EitherFloat>>` | Parses floats including `inf`, `-inf`, `nan` |
| `str_as_bool()` | `(input, str) -> ValResult<ValidationMatch<bool>>` | Parses boolean strings (true/false/yes/no/on/off/1/0) |

### Numeric Conversion Functions

| Function | Signature | Purpose |
|----------|-----------|---------|
| `float_as_int()` | `(input, f64) -> ValResult<ValidationMatch<EitherInt>>` | Truncates floats to integers, rejects `inf`/`nan` |
| `int_as_bool()` | `(input, i64) -> ValResult<ValidationMatch<bool>>` | Converts 0→false, 1→true, rejects others |
| `decimal_as_int()` | `(input, Decimal) -> ValResult<ValidationMatch<EitherInt>>` | Converts `Decimal` to integer |
| `fraction_as_int()` | `(input) -> ValResult<ValidationMatch<EitherInt>>` | Converts `Fraction` to integer |

### Enum Handling

```mermaid
graph LR
    INPUT["Input Value"]
    META_CHECK{"Meta type is<br/>EnumMeta?"}
    EXTRACT["getattr('value')"]
    VALIDATE["Validate extracted value"]
    
    INPUT --> META_CHECK
    META_CHECK -->|"yes"| EXTRACT
    META_CHECK -->|"no"| NONE["None (not enum)"]
    EXTRACT --> VALIDATE
```

**Diagram: Enum Value Extraction**

The function `maybe_as_enum()` checks if an input is an `Enum` instance and extracts its `.value` attribute for validation. This allows enum members to be validated as their underlying types in lax mode.

**Sources**: [src/input/input_python.rs:754-763](), [src/input/shared.rs]()

### Type Upcasting

| Function | Purpose | Example |
|----------|---------|---------|
| `EitherInt::upcast()` | Converts Python int subclasses to pure ints | `bool(True)` → `EitherInt::I64(1)` |
| `create_decimal()` | Converts various types to `Decimal` | Used in decimal validation |

The `upcast()` method is particularly important for handling `bool`, which is a subclass of `int` in Python:

```python
# Python type hierarchy
isinstance(True, int)  # True
isinstance(True, bool) # True

# Pydantic handling
# strict=True:  bool rejected for int validation
# strict=False: bool upcast via EitherInt::upcast() -> 0 or 1
```

**Sources**: [src/input/return_enums.rs:570-578]()

## Summary

The type conversion system provides a flexible, performance-oriented approach to transforming diverse input types into validated outputs:

- **Dual modes** (strict/lax) control conversion permissiveness based on validation context.
- **Exactness tracking** via `ValidationMatch<T>` enables intelligent union disambiguation.
- **Either\* enums** avoid unnecessary copying while supporting multiple input sources.
- **Input trait** provides a uniform interface across Python, JSON, and string inputs.
- **Rich conversion rules** balance safety (strict mode) with usability (lax mode) for each type.

The conversion pipeline integrates tightly with the broader validation system (see [Validators](#5)) and feeds into serialization (see [Serialization](#7)) to provide end-to-end data transformation.

**Sources**: [src/input/input_abstract.rs](), [src/input/input_python.rs](), [src/input/input_json.rs](), [src/input/return_enums.rs](), [src/input/shared.rs]()

---

# Page: ValidationMatch and Exactness

# ValidationMatch and Exactness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/input/input_abstract.rs](src/input/input_abstract.rs)
- [src/input/input_json.rs](src/input/input_json.rs)
- [src/input/input_python.rs](src/input/input_python.rs)
- [src/input/input_string.rs](src/input/input_string.rs)
- [src/input/mod.rs](src/input/mod.rs)
- [src/input/return_enums.rs](src/input/return_enums.rs)
- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/mod.rs](src/validators/mod.rs)

</details>



## Purpose and Scope

This page documents the `ValidationMatch` wrapper type and `Exactness` enum used throughout pydantic-core's validation system to track validation precision. This mechanism enables union validators to disambiguate between multiple valid matches by preferring exact matches over strict matches, and strict over lax (coerced) matches.

For information about the broader validation pipeline, see [Validators](#5). For union-specific disambiguation logic, see [Logic Validators](#5.6). For the Input trait that returns ValidationMatch, see [Input Trait](#4.1).

---

## The ValidationMatch Wrapper

### Core Structure

`ValidationMatch<T>` is a tuple struct defined in [src/input/return_enums.rs:29-60]() that wraps any validated value with an `Exactness` indicator:

```rust
pub struct ValidationMatch<T>(T, Exactness);
```

The struct provides constructor methods for each exactness level:

| Constructor | Exactness Level | Usage |
|------------|-----------------|-------|
| `ValidationMatch::exact(value)` | `Exactness::Exact` | Input exactly matches expected type with no subclassing |
| `ValidationMatch::strict(value)` | `Exactness::Strict` | Input is instance of type (including subclasses) or closely related type |
| `ValidationMatch::lax(value)` | `Exactness::Lax` | Input coerced/parsed from different type |
| `ValidationMatch::new(value, exactness)` | Custom | Manual exactness specification |

### Key Methods

**Unpacking Values**

The `unpack` method extracts the value and updates the validation state's exactness tracking:

```rust
pub fn unpack(self, state: &mut ValidationState) -> T {
    state.floor_exactness(self.1);
    self.0
}
```

This "floors" the state's exactness to the lower of the current exactness and the match's exactness, ensuring the least precise match in a chain determines the overall exactness.

**Requiring Exact Matches**

The `require_exact` method filters for exact matches only, used in contexts where type coercion should not occur:

```rust
pub fn require_exact(self) -> Option<T> {
    (self.1 == Exactness::Exact).then_some(self.0)
}
```

**Direct Access**

The `into_inner` method extracts the value without updating state, used when exactness tracking is no longer needed.

**Sources:** [src/input/return_enums.rs:29-60]()

---

## The Exactness Enum

### Definition and Semantics

The `Exactness` enum is defined in the validation state module and exported via [src/validators/mod.rs:70](). It has three ordered variants representing validation precision:

```mermaid
graph TD
    Exact["Exactness::Exact<br/>(Highest Precision)"]
    Strict["Exactness::Strict<br/>(Medium Precision)"]
    Lax["Exactness::Lax<br/>(Lowest Precision)"]
    
    Exact -->|"floors to"| Strict
    Strict -->|"floors to"| Lax
    
    style Exact fill:#f9f9f9
    style Strict fill:#f9f9f9
    style Lax fill:#f9f9f9
```

**Exactness Levels Explained:**

1. **Exact**: Input is precisely the expected type
   - Python int (not bool, which is a subclass)
   - Python dict (not subclass or mapping)
   - JSON boolean (native JSON type)

2. **Strict**: Input is an acceptable type without coercion
   - Python int subclass (but not bool)
   - Python dict subclass or mapping
   - JSON string for string validator (even though could represent other types)

3. **Lax**: Input required type coercion or parsing
   - String parsed to int
   - Bytes decoded to string
   - Int coerced to float

**Sources:** [src/validators/mod.rs:70]()

---

## Usage in Input Validation

### Pattern in Input Implementations

All Input trait implementations follow a consistent pattern when returning `ValidationMatch` from validation methods. The pattern prioritizes exact matches, falls back to strict matches, and only performs lax coercion if the `strict` parameter is false.

```mermaid
graph TB
    Input["Input Value"]
    
    ExactCheck["Check Exact Type Match"]
    StrictCheck["Check Strict Type Match"]
    LaxCheck["Check Lax Coercion<br/>(if !strict)"]
    Error["Return ValError"]
    
    ExactResult["ValidationMatch::exact(value)"]
    StrictResult["ValidationMatch::strict(value)"]
    LaxResult["ValidationMatch::lax(value)"]
    
    Input --> ExactCheck
    ExactCheck -->|"matches"| ExactResult
    ExactCheck -->|"no match"| StrictCheck
    StrictCheck -->|"matches"| StrictResult
    StrictCheck -->|"no match"| LaxCheck
    LaxCheck -->|"can coerce"| LaxResult
    LaxCheck -->|"cannot coerce"| Error
    
    style ExactResult fill:#f9f9f9
    style StrictResult fill:#f9f9f9
    style LaxResult fill:#f9f9f9
    style Error fill:#f9f9f9
```

**Sources:** [src/input/input_python.rs:166-211](), [src/input/input_python.rs:267-306]()

### Python Input Examples

**String Validation** [src/input/input_python.rs:166-211]()

```rust
fn validate_str(&self, strict: bool, coerce_numbers_to_str: bool) 
    -> ValResult<ValidationMatch<EitherString<'_, 'py>>> 
{
    // Exact: Python str type exactly
    if let Ok(py_str) = self.downcast_exact::<PyString>() {
        return Ok(ValidationMatch::exact(py_str.clone().into()));
    } 
    
    // Strict: str subclass
    else if let Ok(py_str) = self.downcast::<PyString>() {
        return Ok(ValidationMatch::strict(py_string_str(py_str)?.into()));
    }

    // Lax: coercion from bytes, numbers, enums
    if !strict {
        if let Ok(bytes) = self.downcast::<PyBytes>() {
            // ... decode UTF-8 ...
            return Ok(ValidationMatch::lax(str.into()));
        }
        // ... other coercions ...
    }

    Err(ValError::new(ErrorTypeDefaults::StringType, self))
}
```

**Integer Validation** [src/input/input_python.rs:267-306]()

```rust
fn validate_int(&self, strict: bool) 
    -> ValResult<ValidationMatch<EitherInt<'_>>> 
{
    // Exact: Python int, not bool (bool is int subclass)
    if self.is_exact_instance_of::<PyInt>() {
        return Ok(ValidationMatch::exact(EitherInt::Py(self.clone())));
    } 
    
    // Strict: int subclass, but special case for bool
    else if self.is_instance_of::<PyInt>() {
        let exactness = if self.is_instance_of::<PyBool>() {
            if strict {
                return Err(ValError::new(ErrorTypeDefaults::IntType, self));
            }
            Exactness::Lax  // bool -> int is lax coercion
        } else {
            Exactness::Strict  // other int subclasses are strict
        };
        return EitherInt::upcast(self)
            .map(|either_int| ValidationMatch::new(either_int, exactness));
    }

    // Lax: parse from string, convert from float, etc.
    if !strict {
        if let Some(s) = maybe_as_string(self, ErrorTypeDefaults::IntParsing)? {
            return str_as_int(self, s).map(ValidationMatch::lax);
        }
        // ... other conversions ...
    }

    Err(ValError::new(ErrorTypeDefaults::IntType, self))
}
```

**Float Validation** [src/input/input_python.rs:325-349]()

The float validator demonstrates how closely-related numeric types use `Strict` rather than `Lax`:

```rust
fn validate_float(&self, strict: bool) 
    -> ValResult<ValidationMatch<EitherFloat<'_>>> 
{
    // Exact: Python float exactly
    if let Ok(float) = self.downcast_exact::<PyFloat>() {
        return Ok(ValidationMatch::exact(EitherFloat::Py(float.clone())));
    }

    // Int to float is strict (closely related types)
    if let Ok(float) = self.extract::<f64>() {
        let exactness = if self.is_instance_of::<PyBool>() {
            if strict {
                return Err(ValError::new(ErrorTypeDefaults::FloatType, self));
            }
            Exactness::Lax
        } else {
            Exactness::Strict  // int -> float is strict, not lax
        };
        return Ok(ValidationMatch::new(EitherFloat::F64(float), exactness));
    }

    // Lax: parse from string
    if !strict {
        if let Some(s) = maybe_as_string(self, ErrorTypeDefaults::FloatParsing)? {
            return str_as_float(self, s).map(ValidationMatch::lax);
        }
    }

    Err(ValError::new(ErrorTypeDefaults::FloatType, self))
}
```

**Sources:** [src/input/input_python.rs:166-211](), [src/input/input_python.rs:267-306](), [src/input/input_python.rs:325-349]()

### JSON Input Examples

JSON input generally uses `Exact` for native JSON types and `Strict` for string representations of other types, since JSON strings are the standard serialization format.

**Boolean Validation** [src/input/input_json.rs:161-174]()

```rust
fn validate_bool(&self, strict: bool) -> ValResult<ValidationMatch<bool>> {
    match self {
        // Exact: native JSON boolean
        JsonValue::Bool(b) => Ok(ValidationMatch::exact(*b)),
        
        // Lax: parse from string or coerce from number
        JsonValue::Str(s) if !strict => 
            str_as_bool(self, s).map(ValidationMatch::lax),
        JsonValue::Int(int) if !strict => 
            int_as_bool(self, *int).map(ValidationMatch::lax),
        
        _ => Err(ValError::new(ErrorTypeDefaults::BoolType, self)),
    }
}
```

**String Validation** [src/input/input_json.rs:128-144]()

JSON strings are marked as `Strict` rather than `Exact` because they can represent other types (UUID, dates, etc.):

```rust
fn validate_str(&self, strict: bool, coerce_numbers_to_str: bool) 
    -> ValResult<ValidationMatch<EitherString<'_, 'py>>> 
{
    match self {
        // Strict: JSON string (could represent other types)
        JsonValue::Str(s) => Ok(ValidationMatch::strict(s.as_ref().into())),
        
        // Lax: coerce numbers to string
        JsonValue::Int(i) if !strict && coerce_numbers_to_str => 
            Ok(ValidationMatch::lax(i.to_string().into())),
        
        _ => Err(ValError::new(ErrorTypeDefaults::StringType, self)),
    }
}
```

**Integer Validation** [src/input/input_json.rs:177-186]()

```rust
fn validate_int(&self, strict: bool) -> ValResult<ValidationMatch<EitherInt<'_>>> {
    match self {
        // Exact: native JSON integer
        JsonValue::Int(i) => Ok(ValidationMatch::exact(EitherInt::I64(*i))),
        JsonValue::BigInt(b) => Ok(ValidationMatch::exact(EitherInt::BigInt(b.clone()))),
        
        // Lax: coerce from bool, float, or parse from string
        JsonValue::Bool(b) if !strict => 
            Ok(ValidationMatch::lax(EitherInt::I64((*b).into()))),
        JsonValue::Float(f) if !strict => 
            float_as_int(self, *f).map(ValidationMatch::lax),
        JsonValue::Str(str) if !strict => 
            str_as_int(self, str).map(ValidationMatch::lax),
        
        _ => Err(ValError::new(ErrorTypeDefaults::IntType, self)),
    }
}
```

**Sources:** [src/input/input_json.rs:128-144](), [src/input/input_json.rs:161-174](), [src/input/input_json.rs:177-186]()

---

## Integration with ValidationState

### State Tracking

The `ValidationState` struct maintains an `exactness` field that tracks the minimum exactness level encountered during validation. This is updated via the `floor_exactness` method:

```rust
impl ValidationState {
    pub fn floor_exactness(&mut self, exactness: Exactness) {
        if exactness < self.exactness {
            self.exactness = exactness;
        }
    }
}
```

When a `ValidationMatch` is unpacked with `unpack(state)`, it automatically floors the state's exactness, ensuring that the overall validation records the least precise match encountered.

```mermaid
graph LR
    VM1["ValidationMatch<br/>(Exact)"]
    VM2["ValidationMatch<br/>(Strict)"]
    VM3["ValidationMatch<br/>(Lax)"]
    
    State1["ValidationState<br/>exactness: Exact"]
    State2["ValidationState<br/>exactness: Strict"]
    State3["ValidationState<br/>exactness: Lax"]
    
    VM1 -->|"unpack"| State1
    VM2 -->|"unpack"| State2
    VM3 -->|"unpack"| State3
    
    State1 -.->|"floors to"| State2
    State2 -.->|"floors to"| State3
    
    style State1 fill:#f9f9f9
    style State2 fill:#f9f9f9
    style State3 fill:#f9f9f9
```

**Sources:** [src/input/return_enums.rs:52-55]()

### Union Disambiguation

Union validators use exactness to select the best match when multiple branches succeed. The union validator attempts all branches and picks the one with the highest exactness (Exact > Strict > Lax).

**Disambiguation Example:**

```python
# Schema: Union[int, str]
input_1 = 42          # Exact match for int, not tried for str -> int
input_2 = "42"        # Lax match for int, Exact match for str -> str
input_3 = True        # Lax match for int (bool subclass), Lax match for str -> int (first)
```

The exactness tracking prevents unexpected type coercions in unions:
- An exact `int` won't be converted to `str` 
- A string `"42"` will remain a string, not be parsed to `int`
- A `bool` can match either branch at the same precision (both lax), so first wins

```mermaid
graph TB
    Input["Union Input"]
    
    Branch1["Branch 1 Validation"]
    Branch2["Branch 2 Validation"]
    BranchN["Branch N Validation"]
    
    Result1["ValidationMatch<br/>(exactness_1)"]
    Result2["ValidationMatch<br/>(exactness_2)"]
    ResultN["ValidationMatch<br/>(exactness_N)"]
    
    Compare["Compare Exactness Levels"]
    BestMatch["Select Best Match<br/>(Highest Exactness)"]
    
    Input --> Branch1
    Input --> Branch2
    Input --> BranchN
    
    Branch1 --> Result1
    Branch2 --> Result2
    BranchN --> ResultN
    
    Result1 --> Compare
    Result2 --> Compare
    ResultN --> Compare
    
    Compare --> BestMatch
    
    style BestMatch fill:#f9f9f9
    style Compare fill:#f9f9f9
```

**Sources:** [src/validators/union.rs]() (referenced in context, not in provided files)

---

## Type Alias

The codebase defines a type alias for the common pattern of returning `ValidationMatch` wrapped in a `ValResult`:

```rust
pub type ValMatch<T> = ValResult<ValidationMatch<T>>;
```

This is defined in [src/input/input_abstract.rs:52]() and used throughout input validation method signatures.

**Sources:** [src/input/input_abstract.rs:52]()

---

## Special Cases and Edge Cases

### Boolean as Integer Subclass

Python's `bool` is a subclass of `int`, which creates ambiguity in validation:

```rust
if self.is_instance_of::<PyInt>() {
    let exactness = if self.is_instance_of::<PyBool>() {
        if strict {
            return Err(ValError::new(ErrorTypeDefaults::IntType, self));
        }
        Exactness::Lax  // bool -> int considered lax conversion
    } else {
        Exactness::Strict  // other int subclasses are strict
    };
    // ...
}
```

This ensures that `bool` values:
- Are rejected by strict `int` validators
- Are marked as `Lax` matches for lax `int` validators
- Can still match `int` branches in unions, but with lower priority

**Sources:** [src/input/input_python.rs:272-279]()

### Collection Types

Collection validation methods also return `ValidationMatch`:

```rust
// List validation - exact for list, lax for other sequences
fn validate_list(&self, strict: bool) -> ValMatch<PySequenceIterable> {
    if let Ok(list) = self.downcast::<PyList>() {
        return Ok(ValidationMatch::exact(PySequenceIterable::List(list)));
    } else if !strict {
        if let Ok(other) = extract_sequence_iterable(self) {
            return Ok(ValidationMatch::lax(other));
        }
    }
    Err(ValError::new(ErrorTypeDefaults::ListType, self))
}
```

Collections follow the same pattern: exact matches for the primary type (list, dict, set), strict matches for subclasses or closely-related types, and lax matches for coercible types.

**Sources:** [src/input/input_python.rs:456-466]()

### JSON String Ambiguity

JSON strings are marked `Strict` rather than `Exact` because a JSON string can represent multiple types when parsed:

```rust
// JSON string "2023-01-01" could be:
// - Exact match for str validator
// - Strict match for str validator (if used this way) 
// - Strict match for date validator (parsed)
// - Strict match for UUID validator (parsed if valid UUID)
```

This design choice is documented in the code comments [src/input/input_json.rs:133-137]() and ensures that union validators don't incorrectly prefer string branches over more specific type branches when the string represents a structured type.

**Sources:** [src/input/input_json.rs:133-144]()

---

## Summary

The `ValidationMatch` and `Exactness` system provides a three-level precision tracking mechanism:

| Component | Purpose |
|-----------|---------|
| `ValidationMatch<T>` | Wraps validated value with precision indicator |
| `Exactness::Exact` | Input precisely matches expected type |
| `Exactness::Strict` | Input is acceptable without coercion |
| `Exactness::Lax` | Input required type conversion/parsing |
| `ValidationState.exactness` | Tracks minimum precision across validation chain |
| Union disambiguation | Prefers matches with higher exactness |

This system enables intelligent union validation that respects type boundaries while allowing controlled coercion, preventing surprising behavior like exact integers being converted to strings or vice versa.

**Sources:** [src/input/return_enums.rs:29-60](), [src/validators/mod.rs:70](), [src/input/input_python.rs](), [src/input/input_json.rs]()

---

# Page: Validators

# Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/mod.rs](src/validators/mod.rs)

</details>



The validator system implements the validation engine in pydantic-core. It processes input data through schema-defined validators to produce validated output or detailed error information. The system is implemented as a set of Rust types that implement the `Validator` trait, compiled from schema definitions at runtime and dispatched through the `CombinedValidator` enum.

This page provides an overview of the validator architecture and categories. Detailed documentation for each category is available in the subsections:
- [5.1 Validator Architecture](#5.1) - Core traits and compilation process
- [5.2 Basic Type Validators](#5.2) - Primitives (int, str, bool, float, etc.)
- [5.3 Collection Validators](#5.3) - Lists, dicts, sets, tuples
- [5.4 Structured Validators](#5.4) - Models, typed_dicts, dataclasses
- [5.5 Function Validators](#5.5) - Custom validation functions
- [5.6 Logic Validators](#5.6) - Unions, chains, nullables, defaults

## System Overview

The validator system consists of three layers: the Python API (`SchemaValidator`), the validator dispatch mechanism (`CombinedValidator` enum), and the individual validator implementations. The system uses trait-based polymorphism with enum dispatch for zero-cost abstraction.

**Diagram: Validator System Architecture**
```mermaid
graph TB
    subgraph "Python API"
        SV["SchemaValidator<br/>(pyclass)"]
        VP["validate_python()"]
        VJ["validate_json()"]
        VS["validate_strings()"]
        VA["validate_assignment()"]
    end
    
    subgraph "Dispatch Layer"
        CV["CombinedValidator<br/>(enum with 60+ variants)"]
        ED["enum_dispatch<br/>(zero-cost dispatch)"]
    end
    
    subgraph "Validator Implementations"
        VT["Validator trait<br/>(validate, get_name,<br/>validate_assignment)"]
        INT["IntValidator"]
        STR["StrValidator"]
        MODEL["ModelValidator"]
        UNION["UnionValidator"]
        FUNC["Function*Validator"]
        MORE["...40+ more"]
    end
    
    subgraph "Build System"
        BV["BuildValidator trait<br/>(EXPECTED_TYPE, build)"]
        BUILD["build_validator()"]
        MATCH["validator_match! macro"]
        DEFS["DefinitionsBuilder"]
    end
    
    SV --> VP
    SV --> VJ
    SV --> VS
    SV --> VA
    
    VP --> CV
    VJ --> CV
    VS --> CV
    VA --> CV
    
    CV --> ED
    ED --> VT
    
    VT -.implemented by.-> INT
    VT -.implemented by.-> STR
    VT -.implemented by.-> MODEL
    VT -.implemented by.-> UNION
    VT -.implemented by.-> FUNC
    VT -.implemented by.-> MORE
    
    BV -.implemented by.-> INT
    BV -.implemented by.-> STR
    BV -.implemented by.-> MODEL
    
    BUILD --> MATCH
    MATCH --> BV
    MATCH --> DEFS
    DEFS --> CV
```

Sources: [src/validators/mod.rs:108-122](), [src/validators/mod.rs:497-507](), [src/validators/mod.rs:743-844](), [src/validators/mod.rs:848-885]()

## Schema to Validator Compilation

Validators are compiled from Python schema dictionaries at runtime through the `build_validator` function. The process uses a macro-based dispatch system to route schema types to their corresponding `BuildValidator` implementations.

**Diagram: Schema Compilation Process**
```mermaid
flowchart TD
    SCHEMA["CoreSchema TypedDict<br/>{type: 'int', ...}"]
    NEW["SchemaValidator.__new__()"]
    BUILD["build_validator_base()"]
    DICT["schema.downcast&lt;PyDict&gt;()"]
    TYPE["schema['type']"]
    MACRO["validator_match! macro"]
    
    subgraph "Type Dispatch"
        MATCH["match type"]
        INT_TYPE["'int'"]
        STR_TYPE["'str'"]
        MODEL_TYPE["'model'"]
        UNION_TYPE["'union'"]
        MORE_TYPE["...60+ types"]
    end
    
    subgraph "Validator Construction"
        INT_BUILD["IntValidator::build()"]
        STR_BUILD["StrValidator::build()"]
        MODEL_BUILD["ModelValidator::build()"]
        UNION_BUILD["UnionValidator::build()"]
    end
    
    subgraph "Result"
        COMBINED["Arc&lt;CombinedValidator&gt;"]
        DEFS["Definitions&lt;Arc&lt;CombinedValidator&gt;&gt;"]
        SV["SchemaValidator instance"]
    end
    
    SCHEMA --> NEW
    NEW --> BUILD
    BUILD --> DICT
    DICT --> TYPE
    TYPE --> MACRO
    MACRO --> MATCH
    
    MATCH --> INT_TYPE
    MATCH --> STR_TYPE
    MATCH --> MODEL_TYPE
    MATCH --> UNION_TYPE
    MATCH --> MORE_TYPE
    
    INT_TYPE --> INT_BUILD
    STR_TYPE --> STR_BUILD
    MODEL_TYPE --> MODEL_BUILD
    UNION_TYPE --> UNION_BUILD
    
    INT_BUILD --> COMBINED
    STR_BUILD --> COMBINED
    MODEL_BUILD --> COMBINED
    UNION_BUILD --> COMBINED
    
    COMBINED --> SV
    DEFS --> SV
```

Sources: [src/validators/mod.rs:133-168](), [src/validators/mod.rs:533-665]()

### Build Process Steps

1. **Schema Reception**: Python `CoreSchema` dict passed to `SchemaValidator.__new__`
2. **Type Extraction**: Extract `type` field from schema dict
3. **Macro Dispatch**: `validator_match!` macro matches type string to validator
4. **Builder Call**: Specific `BuildValidator::build()` implementation called
5. **Recursive Building**: Nested schemas compiled recursively via `DefinitionsBuilder`
6. **Validator Tree**: Complete `Arc<CombinedValidator>` tree constructed
7. **Instance Creation**: `SchemaValidator` wraps validator and definitions

The `validator_match!` macro at [src/validators/mod.rs:521-531]() generates a match expression with 60+ arms, one for each schema type. Each arm calls `build_specific_validator<T>()` with the corresponding validator type.

Sources: [src/validators/mod.rs:509-518](), [src/validators/mod.rs:521-531](), [src/validators/mod.rs:533-665]()

## Validator Categories

The validator system includes over 60 validator types organized into six categories. Each category handles a different aspect of data validation.

**Diagram: Validator Categories and Key Types**
```mermaid
graph TB
    subgraph "Basic Types (5.2)"
        BASIC["Basic Type Validators<br/>(primitives)"]
        INT["IntValidator<br/>ConstrainedIntValidator"]
        STR["StrValidator<br/>StrConstrainedValidator"]
        BOOL["BoolValidator"]
        FLOAT["FloatValidator<br/>ConstrainedFloatValidator"]
        BYTES["BytesValidator<br/>BytesConstrainedValidator"]
        TEMPORAL["Date/Time/DateTime<br/>Timedelta"]
        NUMERIC["DecimalValidator<br/>ComplexValidator"]
        OTHER_BASIC["UuidValidator<br/>NoneValidator<br/>AnyValidator"]
    end
    
    subgraph "Collections (5.3)"
        COLL["Collection Validators<br/>(homogeneous containers)"]
        LIST["ListValidator"]
        DICT["DictValidator"]
        SET["SetValidator<br/>FrozenSetValidator"]
        TUPLE["TupleValidator"]
        GEN["GeneratorValidator"]
    end
    
    subgraph "Structured (5.4)"
        STRUCT["Structured Validators<br/>(typed objects)"]
        MODEL["ModelValidator<br/>ModelFieldsValidator"]
        TDICT["TypedDictValidator"]
        DCLASS["DataclassValidator<br/>DataclassArgsValidator"]
    end
    
    subgraph "Functions (5.5)"
        FUNC["Function Validators<br/>(custom logic)"]
        BEFORE["FunctionBeforeValidator"]
        AFTER["FunctionAfterValidator"]
        PLAIN["FunctionPlainValidator"]
        WRAP["FunctionWrapValidator"]
    end
    
    subgraph "Logic (5.6)"
        LOGIC["Logic Validators<br/>(composition)"]
        UNION["UnionValidator<br/>TaggedUnionValidator"]
        NULLABLE["NullableValidator"]
        DEFAULT["WithDefaultValidator"]
        CHAIN["ChainValidator"]
        DEFREF["DefinitionRefValidator"]
    end
    
    subgraph "Special"
        SPECIAL["Special Validators"]
        ARGS["ArgumentsValidator<br/>ArgumentsV3Validator"]
        CALL["CallValidator"]
        LITERAL["LiteralValidator"]
        ENUM["IntEnum/StrEnum/FloatEnum"]
        INSPECT["IsInstanceValidator<br/>IsSubclassValidator<br/>CallableValidator"]
        JSON["JsonValidator<br/>JsonOrPython"]
        URL["UrlValidator<br/>MultiHostUrlValidator"]
        CUSTOM["CustomErrorValidator"]
    end
    
    BASIC -.contains.-> INT
    BASIC -.contains.-> STR
    BASIC -.contains.-> BOOL
    BASIC -.contains.-> FLOAT
    BASIC -.contains.-> BYTES
    BASIC -.contains.-> TEMPORAL
    BASIC -.contains.-> NUMERIC
    BASIC -.contains.-> OTHER_BASIC
    
    COLL -.contains.-> LIST
    COLL -.contains.-> DICT
    COLL -.contains.-> SET
    COLL -.contains.-> TUPLE
    COLL -.contains.-> GEN
    
    STRUCT -.contains.-> MODEL
    STRUCT -.contains.-> TDICT
    STRUCT -.contains.-> DCLASS
    
    FUNC -.contains.-> BEFORE
    FUNC -.contains.-> AFTER
    FUNC -.contains.-> PLAIN
    FUNC -.contains.-> WRAP
    
    LOGIC -.contains.-> UNION
    LOGIC -.contains.-> NULLABLE
    LOGIC -.contains.-> DEFAULT
    LOGIC -.contains.-> CHAIN
    LOGIC -.contains.-> DEFREF
    
    SPECIAL -.contains.-> ARGS
    SPECIAL -.contains.-> CALL
    SPECIAL -.contains.-> LITERAL
    SPECIAL -.contains.-> ENUM
    SPECIAL -.contains.-> INSPECT
    SPECIAL -.contains.-> JSON
    SPECIAL -.contains.-> URL
    SPECIAL -.contains.-> CUSTOM
```

### Category Summary

| Category | Purpose | Section | Example Validators |
|----------|---------|---------|-------------------|
| **Basic Types** | Primitive type validation | [5.2](#5.2) | `IntValidator`, `StrValidator`, `BoolValidator`, `DateTimeValidator` |
| **Collections** | Homogeneous container validation | [5.3](#5.3) | `ListValidator`, `DictValidator`, `SetValidator`, `TupleValidator` |
| **Structured** | Complex object validation | [5.4](#5.4) | `ModelValidator`, `TypedDictValidator`, `DataclassValidator` |
| **Functions** | Custom validation logic | [5.5](#5.5) | `FunctionBeforeValidator`, `FunctionAfterValidator`, `FunctionWrapValidator` |
| **Logic** | Validator composition | [5.6](#5.6) | `UnionValidator`, `ChainValidator`, `NullableValidator`, `WithDefaultValidator` |

Sources: [src/validators/mod.rs:743-844](), [src/validators/mod.rs:569-664]()

## Validation Execution

At runtime, validation flows through the validator tree performing recursive validation. The `ValidationState` object tracks context, strictness, and accumulated state throughout the process.

**Diagram: Validation Execution Flow**
```mermaid
flowchart TD
    INPUT["Input<br/>(Bound&lt;PyAny&gt;, JsonValue, StringMapping)"]
    
    subgraph "Entry Point"
        METHOD["validate_python()<br/>validate_json()<br/>validate_strings()"]
        STATE["ValidationState::new()<br/>(Extra, RecursionState)"]
    end
    
    subgraph "Dispatch"
        VALIDATE["validator.validate(py, input, state)"]
        COMBINED["CombinedValidator enum dispatch"]
        SPECIFIC["Specific Validator::validate()"]
    end
    
    subgraph "Validation Logic"
        CHECK["Type checking<br/>(strict/lax)"]
        CONVERT["Type conversion"]
        RECURSE["Recursive validation<br/>(nested structures)"]
        CUSTOM["Custom validation<br/>(function validators)"]
    end
    
    subgraph "State Management"
        EXTRA["Extra<br/>(strict, context, field_name)"]
        RECURSION["RecursionState<br/>(recursion_guard)"]
        EXACTNESS["Exactness tracking<br/>(Exact/Strict/Lax)"]
        FIELDS["fields_set_count"]
    end
    
    subgraph "Result"
        SUCCESS["ValResult::Ok<br/>(Py&lt;PyAny&gt;)"]
        ERROR["ValError::LineErrors<br/>(Vec&lt;ValLineError&gt;)"]
        OMIT["ValError::Omit"]
        DEFAULT["ValError::UseDefault"]
    end
    
    INPUT --> METHOD
    METHOD --> STATE
    STATE --> VALIDATE
    VALIDATE --> COMBINED
    COMBINED --> SPECIFIC
    
    SPECIFIC --> CHECK
    CHECK --> CONVERT
    CONVERT --> RECURSE
    RECURSE --> CUSTOM
    
    STATE -.contains.-> EXTRA
    STATE -.contains.-> RECURSION
    STATE -.tracks.-> EXACTNESS
    STATE -.tracks.-> FIELDS
    
    CUSTOM --> SUCCESS
    CUSTOM --> ERROR
    CUSTOM --> OMIT
    CUSTOM --> DEFAULT
```

### ValidationState and Extra

The `ValidationState` struct at [src/validators/validation_state.rs]() maintains mutable state during validation:
- `extra: Extra` - Immutable context (strictness, field names, Python context)
- `recursion_guard: &mut RecursionState` - Tracks recursion depth
- `exactness: Exactness` - Tracks validation precision (Exact/Strict/Lax)
- `fields_set_count: u16` - Counts fields set (for union disambiguation)

The `Extra` struct at [src/validators/mod.rs:669-723]() contains immutable validation context:
- `input_type: InputType` - Python/Json/String
- `strict: Option<bool>` - Strict mode override
- `extra_behavior: Option<ExtraBehavior>` - Allow/Forbid/Ignore extra fields
- `from_attributes: Option<bool>` - Allow attribute access
- `context: Option<&Bound<PyAny>>` - User context
- `field_name: Option<Bound<PyString>>` - Current field being validated
- `self_instance: Option<&Bound<PyAny>>` - Model instance (for validate_assignment)

Sources: [src/validators/mod.rs:417-450](), [src/validators/mod.rs:669-741](), [src/validators/validation_state.rs]()

## Validator Trait Interface

All validators implement the `Validator` trait, which defines the core validation interface. The trait uses `enum_dispatch` for efficient dynamic dispatch through the `CombinedValidator` enum.

**Table: Validator Trait Methods**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `validate()` | `fn validate<'py>(&self, py: Python<'py>, input: &(impl Input<'py> + ?Sized), state: &mut ValidationState<'_, 'py>) -> ValResult<Py<PyAny>>` | Main validation method, returns validated Python object or error |
| `default_value()` | `fn default_value<'py>(&self, py: Python<'py>, outer_loc: Option<impl Into<LocItem>>, state: &mut ValidationState<'_, 'py>) -> ValResult<Option<Py<PyAny>>>` | Returns default value if available (used by `WithDefaultValidator`) |
| `validate_assignment()` | `fn validate_assignment<'py>(&self, py: Python<'py>, obj: &Bound<'py, PyAny>, field_name: &str, field_value: &Bound<'py, PyAny>, state: &mut ValidationState<'_, 'py>) -> ValResult<Py<PyAny>>` | Validates field assignment (used by models with validate_assignment=True) |
| `get_name()` | `fn get_name(&self) -> &str` | Returns validator name for error messages |

The `validate()` method is the core of the validation process. It:
1. Accepts generic `Input` trait objects (Python objects, JSON, strings)
2. Uses `ValidationState` to track context and recursion
3. Returns `ValResult<Py<PyAny>>` - either validated output or error

Most validators only implement `validate()` and `get_name()`. The `validate_assignment()` method is only meaningful for structured validators like `ModelValidator` and `TypedDictValidator`.

Sources: [src/validators/mod.rs:848-885]()

## CombinedValidator Enum

The `CombinedValidator` enum serves as the dispatcher for all validator types. It uses `enum_dispatch` to provide zero-cost polymorphism - each variant wraps a specific validator type without runtime overhead.

**Code Structure**: [src/validators/mod.rs:743-844]()

```
#[enum_dispatch(PyGcTraverse)]
pub enum CombinedValidator {
    // 60+ variants, examples:
    TypedDict(typed_dict::TypedDictValidator),
    Union(union::UnionValidator),
    Model(model::ModelValidator),
    Str(string::StrValidator),
    StrConstrained(string::StrConstrainedValidator),
    Int(int::IntValidator),
    List(list::ListValidator),
    Dict(dict::DictValidator),
    FunctionBefore(function::FunctionBeforeValidator),
    FunctionAfter(function::FunctionAfterValidator),
    WithDefault(with_default::WithDefaultValidator),
    DefinitionRef(definitions::DefinitionRefValidator),
    ...
}
```

The `enum_dispatch` attribute generates efficient dispatch code. When `CombinedValidator::validate()` is called, it dispatches directly to the variant's implementation without virtual function overhead.

### Validator Type Mapping

The `validator_match!` macro maps schema `type` strings to validator types:

```
validator_match!(
    type_,
    dict,
    config,
    definitions,
    typed_dict::TypedDictValidator,    // "typed-dict"
    union::UnionValidator,             // "union"
    union::TaggedUnionValidator,       // "tagged-union"
    model::ModelValidator,             // "model"
    string::StrValidator,              // "str"
    int::IntValidator,                 // "int"
    list::ListValidator,               // "list"
    function::FunctionAfterValidator,  // "function-after"
    ...
)
```

Each validator type defines `EXPECTED_TYPE` constant matching its schema type string.

Sources: [src/validators/mod.rs:521-531](), [src/validators/mod.rs:569-664](), [src/validators/mod.rs:743-844]()

## Creating Custom Validators

Function-based validators are the primary mechanism for extending the validation system with custom logic. There are four ways to integrate custom validation:

1. **Before validation** (`function-before`): Run custom logic before standard validation
   ```python
   function_before_validator(schema, function)
   ```

2. **After validation** (`function-after`): Run custom logic after standard validation
   ```python
   function_after_validator(schema, function)
   ```

3. **Plain function** (`function-plain`): Use only custom logic for validation
   ```python
   function_plain_validator(function)
   ```

4. **Wrap validation** (`function-wrap`): Wrap the validation process with custom logic
   ```python
   function_wrap_validator(schema, function)
   ```

Custom validator functions can raise `ValueError` or `AssertionError` to indicate validation failures, or raise `PydanticCustomError` for more detailed error reporting.

Sources: [src/validators/function.rs:83-106](), [src/validators/function.rs:157-164](), [src/validators/function.rs:231-244](), [src/validators/function.rs:293-332]()

## Error Handling

The validator system has robust error handling that collects and reports validation errors. Errors are captured as `ValError` instances, which may contain detailed location information to help users identify where validation failed.

Custom validator functions can influence error handling in several ways:

- Raise `ValueError` or `AssertionError` for basic error reporting
- Raise `PydanticCustomError` for detailed error messages with context
- Raise `PydanticOmit` to signal that a field should be omitted
- Raise `PydanticUseDefault` to signal that a default value should be used

The error conversion system intelligently converts Python exceptions into appropriate validation errors.

Sources: [src/validators/function.rs:500-524]()

## Summary

The validators system is a core component of pydantic-core that provides flexible, extensible validation for a wide range of data types. It supports everything from simple primitive validation to complex nested structures and custom validation logic.

Key features:
- Support for numerous data types, from primitives to complex structures
- Extensible through function-based validators
- Robust error handling with detailed error reporting
- Performance-optimized Rust implementation with Python interface
- Support for different input types (Python objects, JSON, strings)

---

# Page: Validator Architecture

# Validator Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/validators/dataclass.rs](src/validators/dataclass.rs)
- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/mod.rs](src/validators/mod.rs)
- [src/validators/model_fields.rs](src/validators/model_fields.rs)
- [src/validators/typed_dict.rs](src/validators/typed_dict.rs)
- [src/validators/validation_state.rs](src/validators/validation_state.rs)
- [tests/validators/test_model_fields.py](tests/validators/test_model_fields.py)

</details>



This page documents the core validator architecture in pydantic-core, explaining how validators are structured, compiled from schemas, and executed. It covers the `SchemaValidator` entry point, the `CombinedValidator` enum with `enum_dispatch`, the `Validator` trait interface, and the `ValidationState` context management system.

For information about specific validator implementations (int, str, list, etc.), see pages [5.2](#5.2), [5.3](#5.3), [5.4](#5.4), [5.5](#5.5), and [5.6](#5.6). For schema definition and compilation details, see [3.3](#3.3). For input abstraction, see [4.1](#4.1).

## Core Components

The validator architecture is built around four primary components that work together to provide high-performance validation:

### SchemaValidator

`SchemaValidator` is the Python-facing entry point defined in [src/validators/mod.rs:108-495](). It wraps a compiled validator tree and provides validation methods that Python code calls. The class is marked with `#[pyclass]` to expose it to Python via PyO3.

**Key fields:**
- `validator: Arc<CombinedValidator>` - the root of the compiled validator tree
- `definitions: Definitions<Arc<CombinedValidator>>` - map of reusable validator definitions for recursive schemas
- `py_schema: Py<PyAny>` - reference to original Python schema for pickling support
- `title: Py<PyAny>` - validator name for error messages
- `hide_input_in_errors: bool` - configuration flag
- `validation_error_cause: bool` - whether to include exception chaining
- `cache_str: StringCacheMode` - string caching strategy

**Validation methods** [src/validators/mod.rs:171-359]():
- `validate_python()` - validates Python objects
- `validate_json()` - validates JSON strings/bytes  
- `validate_strings()` - validates URL/query string mappings
- `validate_assignment()` - validates field assignment on existing instances
- `isinstance_python()` - checks if input matches schema without raising errors

Sources: [src/validators/mod.rs:108-495]()

### CombinedValidator Enum

`CombinedValidator` is a large enum (80+ variants) that represents all possible validator types [src/validators/mod.rs:743-844](). It uses the `enum_dispatch` crate to provide zero-cost polymorphic dispatch, avoiding vtable overhead.

```rust
#[enum_dispatch(PyGcTraverse)]
pub enum CombinedValidator {
    TypedDict(typed_dict::TypedDictValidator),
    Union(union::UnionValidator),
    Model(model::ModelValidator),
    Str(string::StrValidator),
    Int(int::IntValidator),
    List(list::ListValidator),
    // ... 70+ more variants
}
```

The enum includes:
- **Primitive types**: Int, Str, Bool, Float, Bytes, Date, Time, Datetime, Decimal, UUID
- **Collections**: List, Dict, Set, Tuple, FrozenSet, Generator
- **Structured types**: TypedDict, Model, ModelFields, Dataclass, DataclassArgs
- **Logic combinators**: Union, TaggedUnion, Nullable, Chain, LaxOrStrict
- **Function wrappers**: FunctionBefore, FunctionAfter, FunctionPlain, FunctionWrap
- **Special validators**: WithDefault, DefinitionRef, Literal, Any, CustomError

Sources: [src/validators/mod.rs:743-844]()

### Validator Trait

The `Validator` trait [src/validators/mod.rs:848-885]() defines the interface all validators must implement. It uses `enum_dispatch` to provide efficient dispatch without virtual function overhead.

```rust
#[enum_dispatch(CombinedValidator)]
pub trait Validator: Send + Sync + Debug {
    fn validate<'py>(
        &self,
        py: Python<'py>,
        input: &(impl Input<'py> + ?Sized),
        state: &mut ValidationState<'_, 'py>,
    ) -> ValResult<Py<PyAny>>;

    fn default_value<'py>(
        &self,
        py: Python<'py>,
        outer_loc: Option<impl Into<LocItem>>,
        state: &mut ValidationState<'_, 'py>,
    ) -> ValResult<Option<Py<PyAny>>> { Ok(None) }

    fn validate_assignment<'py>(
        &self,
        py: Python<'py>,
        obj: &Bound<'py, PyAny>,
        field_name: &str,
        field_value: &Bound<'py, PyAny>,
        state: &mut ValidationState<'_, 'py>,
    ) -> ValResult<Py<PyAny>> { ... }

    fn get_name(&self) -> &str;
}
```

**Key methods:**
- `validate()` - the core validation method, takes input and state, returns validated Python object or error
- `default_value()` - retrieves default value, used by `WithDefaultValidator`
- `validate_assignment()` - validates assignment to a field, primarily for models/dataclasses
- `get_name()` - returns validator name for error messages and union disambiguation

Sources: [src/validators/mod.rs:848-885]()

### Validator Architecture Diagram

```mermaid
graph TB
    subgraph "Python API"
        SV["SchemaValidator"]
    end
    
    subgraph "Compiled Validator Tree"
        CV["CombinedValidator enum<br/>(enum_dispatch)"]
        
        subgraph "Validator Implementations"
            TD["TypedDictValidator"]
            MF["ModelFieldsValidator"]
            UV["UnionValidator"]
            IV["IntValidator"]
            STV["StrValidator"]
            LV["ListValidator"]
            FBV["FunctionBeforeValidator"]
            FAV["FunctionAfterValidator"]
            WDV["WithDefaultValidator"]
            DR["DefinitionRefValidator"]
        end
    end
    
    subgraph "Trait Interface"
        VT["Validator trait<br/>validate()<br/>validate_assignment()<br/>default_value()<br/>get_name()"]
    end
    
    subgraph "Context Management"
        VS["ValidationState<br/>recursion_guard<br/>exactness<br/>fields_set_count<br/>allow_partial"]
        EX["Extra<br/>input_type<br/>strict<br/>context<br/>from_attributes"]
    end
    
    SV -->|"contains Arc"| CV
    SV -->|"contains"| DEFS["Definitions map"]
    
    CV -->|"dispatches to"| TD
    CV -->|"dispatches to"| MF
    CV -->|"dispatches to"| UV
    CV -->|"dispatches to"| IV
    CV -->|"dispatches to"| STV
    CV -->|"dispatches to"| LV
    CV -->|"dispatches to"| FBV
    CV -->|"dispatches to"| FAV
    CV -->|"dispatches to"| WDV
    CV -->|"dispatches to"| DR
    
    TD -.implements.-> VT
    MF -.implements.-> VT
    UV -.implements.-> VT
    IV -.implements.-> VT
    STV -.implements.-> VT
    LV -.implements.-> VT
    FBV -.implements.-> VT
    FAV -.implements.-> VT
    WDV -.implements.-> VT
    DR -.implements.-> VT
    
    VT -->|"receives"| VS
    VS -->|"contains"| EX
    
    DR -->|"resolves from"| DEFS
```

Sources: [src/validators/mod.rs:108-886]()

## Schema Compilation

Schema compilation transforms Python `CoreSchema` dictionaries into compiled `CombinedValidator` trees. This happens once during `SchemaValidator.__new__()` construction.

### BuildValidator Trait

The `BuildValidator` trait [src/validators/mod.rs:497-507]() defines how validators are constructed from schemas:

```rust
pub trait BuildValidator: Sized {
    const EXPECTED_TYPE: &'static str;

    fn build(
        schema: &Bound<'_, PyDict>,
        config: Option<&Bound<'_, PyDict>>,
        definitions: &mut DefinitionsBuilder<Arc<CombinedValidator>>,
    ) -> PyResult<Arc<CombinedValidator>>;
}
```

Each validator type implements this trait with:
- `EXPECTED_TYPE` - the schema `type` string it handles (e.g., `"int"`, `"typed-dict"`)
- `build()` - constructs the validator from schema dict and config

The `definitions` parameter is a `DefinitionsBuilder` that tracks recursive validator definitions (e.g., for self-referencing models). Validators can register themselves and resolve references during compilation.

Sources: [src/validators/mod.rs:497-518]()

### validator_match! Macro and Dispatch

The `validator_match!` macro [src/validators/mod.rs:521-531]() generates a match statement that dispatches schema `type` strings to the appropriate `BuildValidator` implementation:

```rust
macro_rules! validator_match {
    ($type:ident, $dict:ident, $config:ident, $definitions:ident, $($validator:path,)+) => {
        match $type {
            $(
                <$validator>::EXPECTED_TYPE => build_specific_validator::<$validator>($type, $dict, $config, $definitions),
            )+
            "invalid" => return py_schema_err!("Cannot construct schema with `InvalidSchema` member."),
            _ => return py_schema_err!(r#"Unknown schema type: "{}""#, $type),
        }
    };
}
```

The macro is invoked in `build_validator_inner()` [src/validators/mod.rs:569-665]() with all 80+ validator types listed, creating a centralized dispatch mechanism.

Sources: [src/validators/mod.rs:521-665]()

### Compilation Flow

```mermaid
graph TD
    USER["Python: SchemaValidator(schema, config)"]
    NEW["SchemaValidator::__new__()"]
    BVB["build_validator_base()"]
    BVI["build_validator_inner()"]
    VM["validator_match! macro"]
    BS["build_specific_validator&lt;T&gt;()"]
    BUILD["T::build()"]
    DEFB["DefinitionsBuilder"]
    
    USER --> NEW
    NEW --> DEFB
    NEW --> BVB
    BVB --> BVI
    BVI -->|"extract schema['type']"| VM
    VM -->|"dispatch by type string"| BS
    BS --> BUILD
    BUILD -->|"may register definitions"| DEFB
    BUILD -->|"may resolve references"| DEFB
    BUILD -->|"may recursively build child validators"| BVI
    DEFB -->|"finish()"| DEFS["Definitions map"]
    BUILD -->|"returns"| CV["Arc<CombinedValidator>"]
    CV --> SV["SchemaValidator instance"]
    DEFS --> SV
    
    style VM fill:#f9f9f9
    style DEFB fill:#f9f9f9
```

**Compilation steps:**

1. `SchemaValidator.__new__()` [src/validators/mod.rs:133-168]() receives Python schema dict and optional config
2. Creates a `DefinitionsBuilder` to track recursive definitions
3. Calls `build_validator_base()` with the schema
4. `build_validator_inner()` extracts the `type` field from schema dict
5. Optionally checks for prebuilt validators to avoid duplication
6. `validator_match!` macro dispatches to appropriate `build_specific_validator<T>()`
7. `T::build()` constructs the validator, possibly:
   - Recursively building child validators (e.g., list items, dict values)
   - Registering itself in `DefinitionsBuilder` (for recursive schemas)
   - Resolving references to other validators
8. Returns `Arc<CombinedValidator>` wrapped validator
9. `DefinitionsBuilder::finish()` creates the `Definitions` map
10. `SchemaValidator` stores both the root validator and definitions

Sources: [src/validators/mod.rs:133-168](), [src/validators/mod.rs:535-665]()

### Example: Building a TypedDictValidator

The `TypedDictValidator::build()` method [src/validators/typed_dict.rs:45-146]() demonstrates the compilation process:

1. Extracts config (typed dicts use their own config, ignoring parent)
2. Reads schema parameters: `strict`, `total`, `extra_behavior`, `extras_schema`
3. Iterates over `fields` dict in schema
4. For each field:
   - Extracts field name and schema
   - Recursively calls `build_validator()` for the field's schema
   - Creates `LookupKeyCollection` for validation aliases
   - Wraps in `TypedDictField` struct
5. Returns `CombinedValidator::TypedDict(Self { ... })`

Sources: [src/validators/typed_dict.rs:45-146]()

## Validation Execution

Validation execution involves calling the `validate()` method on the validator tree, passing input and maintaining context through `ValidationState`.

### ValidationState and Extra

`ValidationState` [src/validators/validation_state.rs:21-138]() maintains mutable context during validation:

```rust
pub struct ValidationState<'a, 'py> {
    pub recursion_guard: &'a mut RecursionState,
    pub exactness: Option<Exactness>,
    pub fields_set_count: Option<usize>,
    pub allow_partial: PartialMode,
    pub has_field_error: bool,
    extra: Extra<'a, 'py>,
}
```

**Key fields:**
- `recursion_guard` - prevents infinite recursion in cyclic structures
- `exactness` - tracks validation exactness (Lax/Strict/Exact) for union disambiguation
- `fields_set_count` - counts fields set, used for union tie-breaking
- `allow_partial` - enables partial validation for streaming/incomplete data
- `has_field_error` - tracks if any field validation failed
- `extra` - immutable context (see below)

`Extra` [src/validators/mod.rs:669-723]() provides mostly immutable validation context:

```rust
pub struct Extra<'a, 'py> {
    pub input_type: InputType,
    pub data: Option<Bound<'py, PyDict>>,
    pub strict: Option<bool>,
    pub extra_behavior: Option<ExtraBehavior>,
    pub from_attributes: Option<bool>,
    pub context: Option<&'a Bound<'py, PyAny>>,
    pub field_name: Option<Bound<'py, PyString>>,
    self_instance: Option<&'a Bound<'py, PyAny>>,
    cache_str: StringCacheMode,
    by_alias: Option<bool>,
    by_name: Option<bool>,
}
```

**Key fields:**
- `input_type` - whether input is Python, JSON, or string
- `data` - current object being validated (for access in default factories)
- `strict` - override strict mode
- `extra_behavior` - how to handle extra fields (allow/forbid/ignore)
- `from_attributes` - whether to extract from object attributes
- `context` - user-provided context for custom validators
- `field_name` - current field being validated
- `self_instance` - model instance being initialized (for `__init__` validation)

The state can be temporarily rebound using `state.rebind_extra()` [src/validators/validation_state.rs:54-64]() to modify context for nested validators, with automatic restoration via RAII.

Sources: [src/validators/validation_state.rs:21-138](), [src/validators/mod.rs:669-723]()

### Validation Method Flow

```mermaid
sequenceDiagram
    participant PY as "Python Code"
    participant SV as "SchemaValidator"
    participant CV as "CombinedValidator"
    participant V as "Specific Validator"
    participant INPUT as "Input trait impl"
    participant STATE as "ValidationState"
    
    PY->>SV: validate_python(input, **kwargs)
    SV->>SV: _validate()
    SV->>STATE: create ValidationState(Extra, RecursionGuard)
    SV->>CV: validate(py, input, state)
    CV->>V: enum_dispatch to validate()
    V->>INPUT: validate_dict() / validate_int() / etc
    INPUT-->>V: ValidationMatch<T>
    V->>V: apply constraints
    
    alt has child validators
        V->>STATE: rebind_extra(|extra| extra.field_name = ...)
        V->>CV: child.validate(py, value, state)
        CV-->>V: validated child
        V->>STATE: (restoration via RAII)
    end
    
    alt validation success
        V-->>CV: Ok(Py<PyAny>)
        CV-->>SV: Ok(Py<PyAny>)
        SV-->>PY: validated output
    else validation error
        V-->>CV: Err(ValError::LineErrors)
        CV-->>SV: Err(ValError::LineErrors)
        SV->>SV: prepare_validation_err()
        SV-->>PY: raise ValidationError
    end
```

**Validation flow:**

1. Python calls `SchemaValidator.validate_python()` [src/validators/mod.rs:171-204]()
2. Creates `ValidationState` with `Extra` from parameters and a fresh `RecursionState`
3. Calls internal `_validate()` [src/validators/mod.rs:419-450]()
4. Invokes `self.validator.validate(py, input, &mut state)`
5. `enum_dispatch` macro generates efficient dispatch to specific validator's `validate()` method
6. Validator uses `Input` trait methods to extract and validate input (e.g., `input.validate_dict()`)
7. Validator applies constraints/logic specific to its type
8. For nested structures, validator may:
   - Call `state.rebind_extra()` to modify context
   - Recursively call child validators
   - Aggregate results and errors
9. Returns `ValResult<Py<PyAny>>`:
   - `Ok(value)` - validation succeeded
   - `Err(ValError::LineErrors(errors))` - validation failed with structured errors
   - `Err(ValError::Omit)` - field should be omitted
   - `Err(ValError::UseDefault)` - use default value
   - `Err(ValError::InternalErr(err))` - Python exception occurred
10. `SchemaValidator` converts errors to Python `ValidationError` via `prepare_validation_err()` [src/validators/mod.rs:484-494]()

Sources: [src/validators/mod.rs:171-494](), [src/validators/validation_state.rs]()

### Exactness Tracking for Unions

The `Exactness` enum [src/validators/validation_state.rs:14-19]() tracks how precisely input matched a validator:

```rust
pub enum Exactness {
    Lax,    // Coercion was used (e.g., str -> int)
    Strict, // Type matched but not identity (e.g., dict for typed dict)
    Exact,  // Identity match (e.g., existing model instance)
}
```

Union validators use exactness for disambiguation when multiple branches succeed. The branch with the highest exactness wins. If tied, `fields_set_count` is used as a tiebreaker (more fields set = better match).

`ValidationState::floor_exactness()` [src/validators/validation_state.rs:115-125]() lowers exactness as needed during validation. For example, if a model accepts a dict input instead of an existing instance, exactness is floored to `Strict`.

Sources: [src/validators/validation_state.rs:14-125]()

## Design Patterns

### enum_dispatch Pattern

The validator system uses the `enum_dispatch` crate to achieve zero-cost polymorphic dispatch. Instead of using trait objects (`Box<dyn Validator>`) which require vtable indirection and heap allocation, validators are stored as enum variants:

```rust
#[derive(Debug)]
#[enum_dispatch(PyGcTraverse)]
pub enum CombinedValidator {
    TypedDict(typed_dict::TypedDictValidator),
    Union(union::UnionValidator),
    // ... 80+ variants
}

#[enum_dispatch(CombinedValidator)]
pub trait Validator: Send + Sync + Debug {
    fn validate<'py>(/*...*/) -> ValResult<Py<PyAny>>;
    // ...
}
```

The `enum_dispatch` macro generates:
- Efficient match-based dispatch in `CombinedValidator::validate()`
- No heap allocation - validators stored inline in enum
- Compiler can optimize/inline specific validator code
- Type safety preserved at compile time

This pattern is critical for performance, as validation is the hot path in pydantic-core.

Sources: [src/validators/mod.rs:743-886]()

### Arc-Based Sharing

Validators are wrapped in `Arc<CombinedValidator>` [src/validators/mod.rs:111]() for several reasons:

1. **Sharing** - Multiple validators can reference the same child validator (e.g., multiple fields with the same type)
2. **Recursive structures** - Self-referencing models need reference counting to avoid infinite compilation
3. **Thread safety** - Validators are immutable and can be shared across Python threads
4. **Cheap cloning** - Arc clones are cheap (atomic ref count increment)

The `Definitions` map [src/validators/mod.rs:112]() stores validators by name/ID for recursive reference resolution.

Sources: [src/validators/mod.rs:108-112]()

### Function Validator Pattern

Function validators [src/validators/function.rs]() demonstrate the decorator pattern for wrapping validators with custom Python logic:

- **FunctionBeforeValidator** [src/validators/function.rs:84-156]() - calls function before inner validator
- **FunctionAfterValidator** [src/validators/function.rs:158-230]() - calls function after inner validator  
- **FunctionPlainValidator** [src/validators/function.rs:232-292]() - calls function instead of validator
- **FunctionWrapValidator** [src/validators/function.rs:294-417]() - wraps validator, passes handler callback

Each stores:
- `validator: Arc<CombinedValidator>` - the wrapped validator (except Plain)
- `func: Py<PyAny>` - Python function to call
- `config: Py<PyAny>` - config dict for ValidationInfo
- `info_arg: bool` - whether function expects ValidationInfo argument

The wrap validator creates a `ValidatorCallable` [src/validators/function.rs:419-449]() that the Python function can call to invoke the wrapped validator.

Sources: [src/validators/function.rs:84-417]()

### RAII for State Management

The `rebind_extra()` method [src/validators/validation_state.rs:54-64]() returns a `ValidationStateWithReboundExtra` guard that automatically restores the original `Extra` when dropped:

```rust
pub fn rebind_extra<'state>(
    &'state mut self,
    f: impl FnOnce(&mut Extra<'a, 'py>),
) -> ValidationStateWithReboundExtra<'state, 'a, 'py> {
    let old_extra = self.extra.clone();
    f(&mut self.extra);
    ValidationStateWithReboundExtra { state: self, old_extra }
}
```

This ensures context changes (e.g., setting `field_name`) are automatically undone even if validation fails, preventing state corruption.

Similarly, `scoped_set()` [src/validators/validation_state.rs:70-84]() provides RAII for any field in the state.

Sources: [src/validators/validation_state.rs:54-84](), [src/validators/validation_state.rs:146-224]()

## Complete Lifecycle Diagram

```mermaid
graph TB
    subgraph "1. Schema Definition (Python)"
        SCHEMA["CoreSchema TypedDict<br/>{'type': 'typed-dict', 'fields': {...}}"]
    end
    
    subgraph "2. Compilation (Rust)"
        NEW["SchemaValidator.__new__(schema, config)"]
        DEFB["DefinitionsBuilder::new()"]
        BVB["build_validator_base(schema, config, definitions)"]
        BVI["build_validator_inner()"]
        VM["validator_match! macro<br/>match schema['type']"]
        BUILD["TypedDictValidator::build()"]
        CHILD["build_validator() for each field"]
        CV["Arc<CombinedValidator>"]
        DEFS["Definitions::finish()"]
        SV["SchemaValidator instance"]
    end
    
    subgraph "3. Validation Execution (Rust)"
        VP["validate_python(input, **kwargs)"]
        STATE["ValidationState::new(Extra, RecursionGuard)"]
        VAL["validator.validate(py, input, state)"]
        DISPATCH["enum_dispatch to TypedDictValidator"]
        VD["input.validate_dict()"]
        FIELD["for each field"]
        REBIND["state.rebind_extra(|e| e.field_name = ...)"]
        CHILDVAL["field.validator.validate(py, value, state)"]
        RESTORE["(Extra restored via RAII)"]
        RESULT["ValResult<Py<PyAny>>"]
    end
    
    subgraph "4. Result (Python)"
        SUCCESS["return validated output"]
        ERROR["ValidationError with line_errors"]
    end
    
    SCHEMA --> NEW
    NEW --> DEFB
    NEW --> BVB
    BVB --> BVI
    BVI --> VM
    VM --> BUILD
    BUILD --> CHILD
    CHILD --> BVI
    BUILD --> CV
    CV --> DEFB
    DEFB --> DEFS
    CV --> SV
    DEFS --> SV
    
    SV --> VP
    VP --> STATE
    VP --> VAL
    VAL --> DISPATCH
    DISPATCH --> VD
    VD --> FIELD
    FIELD --> REBIND
    REBIND --> CHILDVAL
    CHILDVAL --> RESTORE
    CHILDVAL --> RESULT
    RESTORE --> RESULT
    
    RESULT -->|Ok| SUCCESS
    RESULT -->|Err| ERROR
    
    style NEW fill:#f9f9f9
    style VM fill:#f9f9f9
    style DISPATCH fill:#f9f9f9
```

Sources: [src/validators/mod.rs:133-665](), [src/validators/typed_dict.rs:45-399]()

---

# Page: Basic Type Validators

# Basic Type Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/mod.rs](src/validators/mod.rs)
- [tests/benchmarks/test_micro_benchmarks.py](tests/benchmarks/test_micro_benchmarks.py)
- [tests/test_schema_functions.py](tests/test_schema_functions.py)

</details>



This page documents the core primitive type validators in pydantic-core. These validators handle the fundamental data types: strings, integers, floats, and booleans. They form the foundation of the validation system and are used extensively as building blocks for more complex validators.

For information about collection validators (lists, dictionaries, etc.), see [Collection Validators](#3.2). For complex type validators like models and unions, see [Complex Type Validators](#3.3).

## Overview

Pydantic-core's basic type validators transform and validate input data into the correct Python primitive types. Each validator can operate in strict or lax mode and may include additional constraints depending on configuration.

```mermaid
graph TD
    Input["Input Data"] --> InputSystem["Input System"]
    InputSystem --> Validation["Type Validation"]
    
    Validation --> StrVal["String Validation"]
    Validation --> IntVal["Integer Validation"]
    Validation --> FloatVal["Float Validation"]
    Validation --> BoolVal["Boolean Validation"]
    
    StrVal --> Constraints["Constraint Validation"]
    IntVal --> Constraints
    FloatVal --> Constraints
    
    Constraints --> Output["Validated Output"]
    
    subgraph "Validation Modes"
        Strict["Strict Mode"]
        Lax["Lax Mode"]
    end
    
    Strict -.-> Validation
    Lax -.-> Validation
```

Sources: [src/validators/string.rs](), [src/validators/int.rs](), [src/validators/float.rs](), [tests/validators/test_bool.py]()

## Validator Architecture

Each basic type validator follows a common pattern in the codebase:

```mermaid
classDiagram
    class BuildValidator {
        <<trait>>
        +build(schema, config, definitions) CombinedValidator
        +EXPECTED_TYPE: &'static str
    }
    
    class Validator {
        <<trait>>
        +validate(py, input, state) ValResult~PyObject~
        +get_name() &str
    }
    
    class BasicValidator {
        -strict: bool
        +validate()
        +get_name()
    }
    
    class ConstrainedValidator {
        -strict: bool
        -constraints: Various
        +validate()
        +get_name()
    }
    
    BuildValidator <|.. BasicValidator
    BuildValidator <|.. ConstrainedValidator
    Validator <|.. BasicValidator
    Validator <|.. ConstrainedValidator
```

Sources: [src/validators/string.rs:14-64](), [src/validators/int.rs:31-78](), [src/validators/float.rs:42-84]()

## String Validator

The string validator converts and validates input data as strings. It supports many configuration options and constraints.

### String Validation Features:

| Feature | Description | Default |
|---------|-------------|---------|
| `strict` | Only accept actual string types | `false` |
| `pattern` | Regex pattern to match against | None |
| `min_length` | Minimum string length | None |
| `max_length` | Maximum string length | None |
| `strip_whitespace` | Remove leading/trailing whitespace | `false` |
| `to_lower` | Convert to lowercase | `false` |
| `to_upper` | Convert to uppercase | `false` |
| `coerce_numbers_to_str` | Convert numbers to strings | `false` |

String validation also supports two regex engines:
- `rust-regex`: Default engine, fast but doesn't support advanced features like backreferences
- `python-re`: Full Python regex engine with all features

```mermaid
flowchart TD
    Input["Input Data"] --> InputType{"Type?"}
    
    InputType -->|"String" or "Bytes"| DirectVal["Direct Validation"]
    InputType -->|"Other Types"| CoerceCheck{"Coercion Allowed?"}
    
    CoerceCheck -->|"Yes"| Coercion["Convert to String"]
    CoerceCheck -->|"No"| Error1["Type Error"]
    
    DirectVal --> Constraints{"Has Constraints?"}
    Coercion --> Constraints
    
    Constraints -->|"Yes"| ProcessConstraints["Apply Constraints"]
    Constraints -->|"No"| Output["Return String"]
    
    ProcessConstraints -->|"Length Check"| LengthCheck{"Valid Length?"}
    LengthCheck -->|"No"| Error2["Length Error"]
    LengthCheck -->|"Yes"| PatternCheck{"Pattern Specified?"}
    
    PatternCheck -->|"Yes"| RegexMatch{"Matches Pattern?"}
    PatternCheck -->|"No"| TransformCheck{"Transform?"}
    
    RegexMatch -->|"No"| Error3["Pattern Error"]
    RegexMatch -->|"Yes"| TransformCheck
    
    TransformCheck -->|"Yes"| ApplyTransforms["Apply Transforms"]
    TransformCheck -->|"No"| Output
    
    ApplyTransforms --> Output
```

Sources: [src/validators/string.rs:14-289](), [tests/validators/test_string.py:14-422]()

## Integer Validator

The integer validator converts and validates input data as integers, supporting string parsing, float conversion, and various constraints.

### Integer Validation Features:

| Feature | Description | Default |
|---------|-------------|---------|
| `strict` | Only accept actual integer types | `false` |
| `multiple_of` | Value must be a multiple of this number | None |
| `le` | Less than or equal to constraint | None |
| `lt` | Less than constraint | None |
| `ge` | Greater than or equal to constraint | None |
| `gt` | Greater than constraint | None |

Integer validation handles:
- Direct integers
- Strings containing integers (with optional underscores)
- Floating point numbers without fractional parts
- Decimal objects without fractional parts
- Boolean values (True → 1, False → 0)

```mermaid
flowchart TD
    Input["Input Data"] --> InputType{"Type?"}
    
    InputType -->|"Integer"| DirectVal["Direct Validation"]
    InputType -->|"String"| ParseString["Parse String"]
    InputType -->|"Float"| CheckFractional{"Has Fractional Part?"}
    InputType -->|"Boolean"| BoolConversion["Convert to 0/1"]
    InputType -->|"Other"| StrictCheck{"Strict Mode?"}
    
    StrictCheck -->|"Yes"| Error1["Type Error"]
    StrictCheck -->|"No"| Error2["Type Error"]
    
    ParseString -->|"Success"| IntValue["Integer Value"]
    ParseString -->|"Failure"| Error3["Parsing Error"]
    
    CheckFractional -->|"Yes"| Error4["Fractional Error"]
    CheckFractional -->|"No"| IntValue
    
    BoolConversion --> IntValue
    DirectVal --> IntValue
    
    IntValue --> Constraints{"Has Constraints?"}
    
    Constraints -->|"Yes"| ConstraintCheck{"Meets Constraints?"}
    Constraints -->|"No"| Output["Return Integer"]
    
    ConstraintCheck -->|"No"| Error5["Constraint Error"]
    ConstraintCheck -->|"Yes"| Output
```

Sources: [src/validators/int.rs:1-178](), [tests/validators/test_int.py:17-509](), [src/input/shared.rs:76-212]()

## Float Validator

The float validator converts and validates input data as floating point numbers, supporting constraints similar to the integer validator.

### Float Validation Features:

| Feature | Description | Default |
|---------|-------------|---------|
| `strict` | Only accept actual float types | `false` |
| `multiple_of` | Value must be a multiple of this number | None |
| `le` | Less than or equal to constraint | None |
| `lt` | Less than constraint | None |
| `ge` | Greater than or equal to constraint | None |
| `gt` | Greater than constraint | None |
| `allow_inf_nan` | Allow infinity and NaN values | `true` |

Float validation handles:
- Direct floats
- Integers (converted to floats)
- Strings containing numbers (including scientific notation)
- Strings like "inf", "infinity", "nan" (if `allow_inf_nan` is true)
- Boolean values (True → 1.0, False → 0.0)

```mermaid
flowchart TD
    Input["Input Data"] --> InputType{"Type?"}
    
    InputType -->|"Float"| DirectVal["Direct Validation"]
    InputType -->|"Integer"| IntConversion["Convert to Float"]
    InputType -->|"String"| ParseString["Parse String"]
    InputType -->|"Boolean"| BoolConversion["Convert to 0.0/1.0"]
    InputType -->|"Other"| StrictCheck{"Strict Mode?"}
    
    StrictCheck -->|"Yes"| Error1["Type Error"]
    StrictCheck -->|"No"| Error2["Type Error"]
    
    ParseString -->|"Success"| InfNanCheck
    ParseString -->|"Failure"| Error3["Parsing Error"]
    
    IntConversion --> InfNanCheck["Check Infinity/NaN"]
    BoolConversion --> InfNanCheck
    DirectVal --> InfNanCheck
    
    InfNanCheck -->|"Is Inf/NaN"| AllowInfNan{"Allow Inf/NaN?"}
    InfNanCheck -->|"Is Finite"| FloatValue["Float Value"]
    
    AllowInfNan -->|"No"| Error4["Finite Number Error"]
    AllowInfNan -->|"Yes"| FloatValue
    
    FloatValue --> Constraints{"Has Constraints?"}
    
    Constraints -->|"Yes"| ConstraintCheck{"Meets Constraints?"}
    Constraints -->|"No"| Output["Return Float"]
    
    ConstraintCheck -->|"No"| Error5["Constraint Error"]
    ConstraintCheck -->|"Yes"| Output
```

Sources: [src/validators/float.rs:1-196](), [tests/validators/test_float.py:17-440](), [src/input/shared.rs:100-112]()

## Boolean Validator

The boolean validator converts and validates input data as booleans. It's more flexible than Python's built-in `bool()` function, supporting many string representations of boolean values.

### Boolean Validation Features:

| Feature | Description | Default |
|---------|-------------|---------|
| `strict` | Only accept actual boolean types | `false` |

Boolean validation handles:
- Direct booleans (True, False)
- Integers 0 and 1
- Floats 0.0 and 1.0
- Strings: "yes", "no", "y", "n", "true", "false", "t", "f", "on", "off", "1", "0" (case-insensitive)

```mermaid
flowchart TD
    Input["Input Data"] --> StrictCheck{"Strict Mode?"}
    
    StrictCheck -->|"Yes"| TypeCheck{"Is Boolean?"}
    StrictCheck -->|"No"| InputType{"Type?"}
    
    TypeCheck -->|"Yes"| Output["Return Boolean"]
    TypeCheck -->|"No"| Error1["Type Error"]
    
    InputType -->|"Boolean"| Output
    InputType -->|"Integer"| IntCheck{"Is 0 or 1?"}
    InputType -->|"Float"| FloatCheck{"Is 0.0 or 1.0?"}
    InputType -->|"String"| StringCheck{"Valid Boolean String?"}
    InputType -->|"Other"| Error2["Type Error"]
    
    IntCheck -->|"Yes"| IntConversion["Convert to Boolean"]
    IntCheck -->|"No"| Error3["Parsing Error"]
    
    FloatCheck -->|"Yes"| FloatConversion["Convert to Boolean"]
    FloatCheck -->|"No"| Error4["Parsing Error"]
    
    StringCheck -->|"Yes"| StringConversion["Convert to Boolean"]
    StringCheck -->|"No"| Error5["Parsing Error"]
    
    IntConversion --> Output
    FloatConversion --> Output
    StringConversion --> Output
```

Sources: [tests/validators/test_bool.py:11-111](), [src/input/shared.rs:25-55]()

## Common Validator Patterns

All basic type validators share certain implementation patterns:

### Validation Flow

1. **Type Check/Conversion**: First determine if the input is of the correct type or can be converted
2. **Constraint Validation**: If the type is valid, check any constraints that apply
3. **Output Transformation**: Apply any transformations (like string case conversion)

### Constraint Application Order

Constraints are generally applied in this order:
1. Type checking/conversion
2. Range constraints (min/max values, length)
3. Pattern matching (for strings)
4. Transformations (like case conversion)

### Error Handling

When validation fails, validators return detailed error information including:
- Error type (e.g., `int_parsing`, `string_too_long`, etc.)
- Error message
- Input value that caused the error
- Location of the error (especially important in nested structures)

## Usage in Schemas

Basic type validators are used by creating schema definitions in Python:

```python
# String schema with constraints
str_schema = core_schema.str_schema(
    pattern="^[a-z]+$",
    min_length=3,
    max_length=10,
    to_lower=True
)

# Integer schema with constraints
int_schema = core_schema.int_schema(
    gt=0,
    lt=100,
    multiple_of=5
)

# Float schema with constraints
float_schema = core_schema.float_schema(
    ge=0.0,
    le=1.0,
    allow_inf_nan=False
)

# Boolean schema in strict mode
bool_schema = core_schema.bool_schema(strict=True)
```

These schemas are then used to create validators:

```python
validator = SchemaValidator(schema)
validated_value = validator.validate_python(input_value)
```

Sources: [tests/validators/test_int.py:110-168](), [tests/validators/test_string.py:93-99](), [tests/validators/test_float.py:98-107](), [tests/validators/test_bool.py:49-54]()

## Integration with JSON Parsing

The basic type validators are also used when validating JSON data:

```mermaid
flowchart LR
    JSON["JSON String"] --> JSONParse["JSON Parser"]
    JSONParse --> ValidationInit["Initialize Validation"]
    
    ValidationInit --> StringVal["String Validation"]
    ValidationInit --> NumberVal["Number Validation"]
    ValidationInit --> BoolVal["Boolean Validation"]
    ValidationInit --> NullVal["Null Validation"]
    
    StringVal --> TypeMapping["Type Mapping"]
    NumberVal --> TypeMapping
    BoolVal --> TypeMapping
    NullVal --> TypeMapping
    
    TypeMapping --> Output["Python Objects"]
```

The JSON parser handles initial parsing of JSON data, then the appropriate validator is used based on the JSON type:
- JSON strings → String validator
- JSON numbers → Integer or Float validator
- JSON booleans → Boolean validator
- JSON null → None (Python's `None`)

Sources: [tests/test_json.py:24-117](), [tests/test_json.py:182-206]()

## Performance Considerations

Pydantic-core's basic type validators are implemented in Rust for performance. This provides significant benefits:

1. **Speed**: Validation is much faster than equivalent Python implementations
2. **Memory Efficiency**: Less overhead for processing large amounts of data
3. **Error Handling**: Detailed error messages with minimal performance impact

String validation has special optimizations for unicode handling and regular expression matching, while numerical validation has optimizations for avoiding unnecessary conversions when possible.

## Conclusion

The basic type validators are the foundation of pydantic-core's validation system. They provide robust, performant validation for primitive types with configurable strictness and constraints. Understanding these validators is essential for working with more complex validation scenarios in pydantic-core.

For more information on how these validators interact with the input system, see [Input System](#4) and [Input Trait](#4.1).

---

# Page: Collection Validators

# Collection Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/generator.rs](src/validators/generator.rs)
- [src/validators/mod.rs](src/validators/mod.rs)
- [tests/validators/test_function.py](tests/validators/test_function.py)
- [tests/validators/test_model.py](tests/validators/test_model.py)

</details>



Collection validators handle validation of Python collection types including lists, dictionaries, sets, tuples, frozensets, and generators/iterators. These validators enforce type constraints on container elements, apply length restrictions, and optionally validate individual items within the collection.

For structured data types with named fields (TypedDict, model, dataclass), see [Structured Validators](#5.4). For basic scalar types, see [Basic Type Validators](#5.2).

---

## Overview

Collection validators share common functionality for validating container types. Each collection validator is implemented as a variant in the `CombinedValidator` enum and follows the `BuildValidator` trait pattern for schema compilation.

**Common Features:**
- **Item Validation**: Optional validators for collection elements
- **Length Constraints**: Min/max length requirements
- **Strict/Lax Modes**: Control type coercion behavior
- **Generic Input Support**: Work with Python objects, JSON, and string inputs via the `Input` trait

### Collection Validator Variants

```mermaid
graph TB
    subgraph "CombinedValidator Enum"
        List["List<br/>list::ListValidator"]
        Dict["Dict<br/>dict::DictValidator"]
        Set["Set<br/>set::SetValidator"]
        Tuple["Tuple<br/>tuple::TupleValidator"]
        FrozenSet["FrozenSet<br/>frozenset::FrozenSetValidator"]
        Generator["Generator<br/>generator::GeneratorValidator"]
    end
    
    subgraph "Core Schema Types"
        ListSchema["'list'<br/>list_schema()"]
        DictSchema["'dict'<br/>dict_schema()"]
        SetSchema["'set'<br/>set_schema()"]
        TupleSchema["'tuple'<br/>tuple_schema()"]
        FrozenSetSchema["'frozenset'<br/>frozenset_schema()"]
        GeneratorSchema["'generator'<br/>generator_schema()"]
    end
    
    subgraph "Validation Methods"
        ValidateIter["validate_iter()<br/>GenericIterator"]
        ValidateMapping["validate_mapping()<br/>GenericMapping"]
    end
    
    ListSchema --> List
    DictSchema --> Dict
    SetSchema --> Set
    TupleSchema --> Tuple
    FrozenSetSchema --> FrozenSet
    GeneratorSchema --> Generator
    
    List --> ValidateIter
    Set --> ValidateIter
    FrozenSet --> ValidateIter
    Generator --> ValidateIter
    
    Dict --> ValidateMapping
```

**Sources**: [src/validators/mod.rs:745-844](), [src/validators/mod.rs:569-664]()

---

## List Validator

The `ListValidator` validates Python lists and list-like sequences, optionally validating each item against an inner schema.

### Structure

| Field | Type | Purpose |
|-------|------|---------|
| `item_validator` | `Option<Arc<CombinedValidator>>` | Optional validator for list items |
| `min_length` | `Option<usize>` | Minimum number of items |
| `max_length` | `Option<usize>` | Maximum number of items |
| `name` | `String` | Display name (e.g., "list[int]") |
| `fail_fast` | `bool` | Stop validation at first error |
| `strict` | `bool` | Require exact list type |

### Validation Flow

```mermaid
graph TB
    Input["Input Value"] --> TypeCheck["Type Check<br/>is_list/strict_list"]
    TypeCheck -->|Pass| GetIter["validate_iter()<br/>GenericIterator"]
    TypeCheck -->|Fail| Error1["ValError::ListType"]
    
    GetIter --> LenCheck["Length Constraints"]
    LenCheck -->|min_length| TooShort["ValError::TooShort"]
    LenCheck -->|max_length| TooLong["ValError::TooLong"]
    LenCheck -->|Pass| ItemLoop["Iterate Items"]
    
    ItemLoop --> HasValidator{"Item Validator?"}
    HasValidator -->|Yes| ValidateItem["Validate Each Item<br/>with recursion guard"]
    HasValidator -->|No| CollectRaw["Collect Items As-Is"]
    
    ValidateItem --> FailFast{"fail_fast?"}
    FailFast -->|true| FirstError["Return on First Error"]
    FailFast -->|false| CollectErrors["Collect All Errors"]
    
    CollectErrors --> CreateList["Create Python List"]
    CollectRaw --> CreateList
    FirstError --> ErrorOut["ValidationError"]
    CreateList --> Return["Return Py<PyList>"]
```

**Sources**: [src/validators/mod.rs:773](), [src/validators/mod.rs:600]()

### Example Schema

```python
# Python schema definition
from pydantic_core import core_schema

list_schema = core_schema.list_schema(
    items_schema=core_schema.int_schema(),
    min_length=1,
    max_length=10,
    strict=False
)
```

**Input Handling**: The validator uses `input.validate_iter()` to obtain a `GenericIterator`, which abstracts over Python iterables and JSON arrays. This enables list validation from multiple input sources.

**Sources**: [src/validators/generator.rs:73]()

---

## Dict Validator

The `DictValidator` validates Python dictionaries and mapping types, with optional validators for keys and values.

### Structure

| Field | Type | Purpose |
|-------|------|---------|
| `key_validator` | `Arc<CombinedValidator>` | Validator for dictionary keys |
| `value_validator` | `Arc<CombinedValidator>` | Validator for dictionary values |
| `min_length` | `Option<usize>` | Minimum number of key-value pairs |
| `max_length` | `Option<usize>` | Maximum number of key-value pairs |
| `name` | `String` | Display name (e.g., "dict[str, int]") |
| `strict` | `bool` | Require exact dict type |

### Validation Process

```mermaid
graph TB
    Input["Input Value"] --> TypeCheck["Type Check<br/>is_dict/strict_dict"]
    TypeCheck -->|Pass| GetMapping["validate_mapping()<br/>GenericMapping"]
    TypeCheck -->|Fail| Error1["ValError::DictType"]
    
    GetMapping --> LenCheck["Length Constraints"]
    LenCheck -->|min_length| TooShort["ValError::TooShort"]
    LenCheck -->|max_length| TooLong["ValError::TooLong"]
    LenCheck -->|Pass| PairLoop["Iterate Key-Value Pairs"]
    
    PairLoop --> ValidateKey["Validate Key"]
    ValidateKey -->|Error| KeyError["Add error to loc"]
    ValidateKey -->|Success| ValidateValue["Validate Value"]
    
    ValidateValue -->|Error| ValueError["Add error to loc"]
    ValidateValue -->|Success| Insert["Insert into new dict"]
    
    Insert --> MorePairs{"More Pairs?"}
    MorePairs -->|Yes| PairLoop
    MorePairs -->|No| CheckErrors{"Any Errors?"}
    
    CheckErrors -->|Yes| ErrorOut["Return LineErrors"]
    CheckErrors -->|No| Return["Return Py<PyDict>"]
```

**Key Features**:
- Keys and values are validated independently with separate validators
- Errors include location information (key name) for debugging
- Supports validation from Python dicts, JSON objects, and attribute-based objects (with `from_attributes`)

**Sources**: [src/validators/mod.rs:779](), [src/validators/mod.rs:604]()

---

## Set Validator

The `SetValidator` validates Python sets, ensuring uniqueness of elements and optionally validating each item.

### Structure

| Field | Type | Purpose |
|-------|------|---------|
| `item_validator` | `Option<Arc<CombinedValidator>>` | Optional validator for set items |
| `min_length` | `Option<usize>` | Minimum number of items |
| `max_length` | `Option<usize>` | Maximum number of items |
| `name` | `String` | Display name (e.g., "set[int]") |
| `strict` | `bool` | Require exact set type |
| `fail_fast` | `bool` | Stop validation at first error |

### Uniqueness Handling

```mermaid
graph LR
    Input["Iterable Input"] --> Validate["Validate Items"]
    Validate --> Collect["Collect in PySet<br/>automatic uniqueness"]
    Collect --> LenCheck["Final Length Check"]
    LenCheck --> Return["Return Py<PySet>"]
    
    Note["Note: Python sets<br/>handle uniqueness<br/>automatically"]
```

**Behavior**: Unlike lists, sets automatically enforce uniqueness through Python's `set` type. The validator validates items and collects them into a `PySet`, which handles deduplication.

**Sources**: [src/validators/mod.rs:775](), [src/validators/mod.rs:602]()

---

## Tuple Validator

The `TupleValidator` validates Python tuples with support for both variable-length and positional validation modes.

### Validation Modes

**Variable-Length Mode**: All items validated with the same schema
```python
# Schema: tuple[int, ...]
tuple_schema = core_schema.tuple_schema(
    items_schema=core_schema.int_schema(),
    variadic_item_index=0  # All items use items_schema
)
```

**Positional Mode**: Each position has a specific schema
```python
# Schema: tuple[str, int, float]
tuple_schema = core_schema.tuple_schema(
    items_schema=[
        core_schema.str_schema(),
        core_schema.int_schema(),
        core_schema.float_schema()
    ]
)
```

### Validation Flow

```mermaid
graph TB
    Input["Input Value"] --> TypeCheck["Type Check<br/>is_tuple"]
    TypeCheck -->|Fail| Error1["ValError::TupleType"]
    TypeCheck -->|Pass| GetIter["validate_iter()"]
    
    GetIter --> Mode{"Validation Mode?"}
    
    Mode -->|Variadic| VarLoop["Validate all items<br/>with single schema"]
    Mode -->|Positional| PosLoop["Validate each position<br/>with specific schema"]
    
    VarLoop --> LenCheck1["Length Constraints"]
    PosLoop --> ExactLen["Check exact length<br/>matches schema"]
    
    ExactLen -->|Mismatch| LenError["ValError::TupleLengthError"]
    ExactLen -->|Match| PosValidate["Validate each position"]
    
    LenCheck1 --> CreateTuple["Create Python Tuple"]
    PosValidate --> CreateTuple
    CreateTuple --> Return["Return Py<PyTuple>"]
```

**Sources**: [src/validators/mod.rs:777](), [src/validators/mod.rs:598]()

---

## Frozenset Validator

The `FrozenSetValidator` validates Python frozensets, which are immutable sets.

### Structure

Similar to `SetValidator` but produces `frozenset` instances:

| Field | Type | Purpose |
|-------|------|---------|
| `item_validator` | `Option<Arc<CombinedValidator>>` | Optional validator for items |
| `min_length` | `Option<usize>` | Minimum number of items |
| `max_length` | `Option<usize>` | Maximum number of items |
| `name` | `String` | Display name (e.g., "frozenset[int]") |
| `strict` | `bool` | Require exact frozenset type |

**Key Difference**: Returns a `frozenset` instead of a `set`, making the result immutable and hashable.

**Sources**: [src/validators/mod.rs:810](), [src/validators/mod.rs:631]()

---

## Generator Validator

The `GeneratorValidator` validates generators and iterators, yielding validated items lazily.

### Architecture

```mermaid
graph TB
    subgraph "GeneratorValidator"
        GV["GeneratorValidator<br/>struct"]
        ItemVal["item_validator:<br/>Option<Arc<CombinedValidator>>"]
        MinLen["min_length: Option<usize>"]
        MaxLen["max_length: Option<usize>"]
    end
    
    subgraph "Runtime Components"
        VI["ValidatorIterator<br/>#[pyclass]"]
        GenIter["GenericIterator<br/>PyIterator or JsonArray"]
        IntVal["InternalValidator<br/>Captures validation state"]
    end
    
    subgraph "Python Integration"
        PyNext["__next__() method"]
        PyIter["__iter__() method"]
    end
    
    GV --> ItemVal
    GV --> MinLen
    GV --> MaxLen
    
    GV -->|Creates| VI
    VI --> GenIter
    VI --> IntVal
    VI --> PyNext
    VI --> PyIter
```

**Sources**: [src/validators/generator.rs:20-28](), [src/validators/generator.rs:100-109]()

### ValidatorIterator

The `ValidatorIterator` is a Python-exposed class that wraps the validation logic:

**Structure** ([src/validators/generator.rs:100-109]()):
- `iterator`: `GenericIterator<'static>` - Source of items
- `validator`: `Option<InternalValidator>` - Validator for each item
- `min_length`/`max_length`: Length constraints checked during iteration
- `hide_input_in_errors`/`validation_error_cause`: Error configuration

**Behavior**:
```mermaid
graph TB
    Next["__next__() called"] --> HasNext{"Has next item?"}
    
    HasNext -->|Yes| CheckMax{"Index >= max_length?"}
    HasNext -->|No| CheckMin{"Index >= min_length?"}
    
    CheckMax -->|Yes| MaxError["Raise TooLong<br/>ValidationError"]
    CheckMax -->|No| ValidateItem["Validate Item<br/>with InternalValidator"]
    
    ValidateItem -->|Success| YieldItem["Return validated item"]
    ValidateItem -->|Error| PropError["Raise ValidationError<br/>with location"]
    
    CheckMin -->|No| MinError["Raise TooShort<br/>ValidationError"]
    CheckMin -->|Yes| StopIter["Return None<br/>Stop iteration"]
```

**Sources**: [src/validators/generator.rs:117-191]()

### InternalValidator

The `InternalValidator` ([src/validators/generator.rs:218-236]()) is a critical component that captures validation state for mid-validation callbacks:

**Purpose**: Allows Python code (e.g., in wrap validators) to call back into the validation system while preserving context.

**Captured State**:
- `validator`: The actual validator to apply
- `data`, `strict`, `extra_behavior`, `from_attributes`: Configuration
- `context`, `field_name`, `self_instance`: Context information
- `recursion_guard`: Prevents infinite recursion
- `exactness`, `fields_set_count`: Union disambiguation state
- `validation_mode`: Python/JSON/String input type
- `cache_str`: String caching configuration

**Methods**:
- `validate()` ([src/validators/generator.rs:314-350]()): Validates input with captured state
- `validate_assignment()` ([src/validators/generator.rs:273-312]()): Validates field assignment

**Sources**: [src/validators/generator.rs:218-359]()

### Lazy Validation

**Key Feature**: Unlike other collection validators that validate all items upfront, the generator validator validates items **lazily** as they are consumed:

```python
# Items are validated one-by-one as iteration proceeds
for item in validator.validate_python(large_iterable):
    # Each item validated just-in-time
    process(item)
```

**Advantages**:
- Memory efficient for large or infinite sequences
- Validation errors surface at the point of consumption
- Can validate generators and iterators without materializing them

**Limitations**:
- Cannot validate length constraints until iteration completes (for `min_length`)
- No partial validation support (disabled in validation: [src/validators/generator.rs:71]())

**Sources**: [src/validators/generator.rs:64-93]()

---

## Common Validation Patterns

### Length Constraints

All collection validators support optional length constraints:

```python
# Minimum length only
list_schema = core_schema.list_schema(
    items_schema=core_schema.int_schema(),
    min_length=1
)

# Maximum length only  
list_schema = core_schema.list_schema(
    items_schema=core_schema.int_schema(),
    max_length=100
)

# Both constraints
list_schema = core_schema.list_schema(
    items_schema=core_schema.int_schema(),
    min_length=1,
    max_length=10
)
```

**Error Types**:
- `TooShort`: When `len(collection) < min_length`
- `TooLong`: When `len(collection) > max_length`

### Fail Fast vs. Collect Errors

List and set validators support `fail_fast` mode:

```python
# Collect all validation errors (default)
list_schema = core_schema.list_schema(
    items_schema=core_schema.int_schema(),
    fail_fast=False  # Validate all items, collect errors
)

# Stop at first error
list_schema = core_schema.list_schema(
    items_schema=core_schema.int_schema(),
    fail_fast=True  # Return immediately on first invalid item
)
```

### Strict vs. Lax Mode

Collection validators respect the global `strict` configuration:

**Lax Mode** (default):
- Lists accept any iterable
- Dicts accept mappings and objects (with `from_attributes`)
- Type coercion allowed

**Strict Mode**:
- Lists require exact `list` type
- Dicts require exact `dict` type
- Sets require exact `set` type
- No type coercion

### Recursive Validation

Collection validators integrate with the recursion guard system to prevent infinite loops:

```python
# Self-referential structure
recursive_list = core_schema.list_schema(
    items_schema=core_schema.definition_reference_schema('RecursiveList')
)

definitions = core_schema.definitions_schema(
    schema=recursive_list,
    definitions=[
        ('RecursiveList', recursive_list)
    ]
)
```

The recursion guard tracks validation depth per object to detect cycles.

**Sources**: [src/validators/generator.rs:263](), [src/validators/generator.rs:294]()

---

## Integration with Input System

Collection validators leverage the `Input` trait's specialized methods:

### Input Trait Methods

| Method | Return Type | Used By |
|--------|-------------|---------|
| `validate_iter()` | `ValResult<GenericIterator>` | List, Set, FrozenSet, Tuple, Generator |
| `validate_mapping()` | `ValResult<GenericMapping>` | Dict |
| `is_list()`/`strict_list()` | Type checking | List |
| `is_dict()`/`strict_dict()` | Type checking | Dict |
| `is_set()`/`strict_set()` | Type checking | Set |
| `is_tuple()` | Type checking | Tuple |
| `is_frozenset()` | Type checking | FrozenSet |

### GenericIterator

The `GenericIterator` enum abstracts iteration over Python iterables and JSON arrays:

```mermaid
graph LR
    GenericIterator["GenericIterator"] --> PyIterator["PyIterator<br/>Python __iter__"]
    GenericIterator --> JsonArray["JsonArray<br/>JSON array values"]
    
    PyIterator --> NextPy["next() -> Option<(Py<PyAny>, usize)>"]
    JsonArray --> NextJson["next() -> Option<(JsonValue, usize)>"]
```

**Common Interface**:
- `next()`: Get next item with index
- `index()`: Current iteration index
- `input_as_error_value()`: Convert to error value for reporting

**Sources**: [src/validators/generator.rs:73](), [src/validators/generator.rs:187-190]()

---

## Error Location Tracking

Collection validators provide precise error locations:

```python
# Example: Validating list of dicts
schema = core_schema.list_schema(
    items_schema=core_schema.dict_schema(
        keys_schema=core_schema.str_schema(),
        values_schema=core_schema.int_schema()
    )
)

# Input: [{"a": 1}, {"b": "invalid"}, {"c": 3}]
# Error location: (1, "b")
#   - 1: List index
#   - "b": Dict key
```

**Location Components**:
- List/Set/Tuple: Integer index
- Dict: Key name
- Generator: Integer index (at error point)

**Sources**: [src/validators/generator.rs:132-154]()

---

## Summary

Collection validators provide flexible, efficient validation for Python's core collection types:

| Validator | Type | Key Features |
|-----------|------|--------------|
| `ListValidator` | `list` | Item validation, fail-fast option, length constraints |
| `DictValidator` | `dict` | Separate key/value validation, mapping support |
| `SetValidator` | `set` | Automatic uniqueness, item validation |
| `TupleValidator` | `tuple` | Positional or variadic validation modes |
| `FrozenSetValidator` | `frozenset` | Immutable set validation |
| `GeneratorValidator` | Generator/Iterator | Lazy validation, memory efficient |

All validators integrate with the `Input` trait for multi-source validation, respect recursion guards, and provide detailed error locations for debugging.

**Sources**: [src/validators/mod.rs:569-664](), [src/validators/mod.rs:745-844]()

---

# Page: Structured Validators

# Structured Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/validators/dataclass.rs](src/validators/dataclass.rs)
- [src/validators/generator.rs](src/validators/generator.rs)
- [src/validators/model.rs](src/validators/model.rs)
- [src/validators/model_fields.rs](src/validators/model_fields.rs)
- [src/validators/typed_dict.rs](src/validators/typed_dict.rs)
- [src/validators/validation_state.rs](src/validators/validation_state.rs)
- [tests/validators/test_function.py](tests/validators/test_function.py)
- [tests/validators/test_model.py](tests/validators/test_model.py)
- [tests/validators/test_model_fields.py](tests/validators/test_model_fields.py)

</details>



Structured Validators in pydantic-core handle validation of structured data types: typed dictionaries, model fields, dataclasses, and models. These validators process inputs with multiple named fields, validate each field according to its schema, handle extra fields, manage field aliases, and maintain special attributes like `__pydantic_fields_set__` and `__pydantic_extra__`.

For primitive type validators, see page 5.2. For collection validators, see page 5.3. For logic validators like unions, see page 5.6.

## Overview

Structured validators transform input data (dictionaries, objects, or dataclass instances) into validated structured outputs. All structured validators share common concepts:

```mermaid
graph TB
    subgraph "Structured Validators"
        TypedDictValidator["TypedDictValidator"]
        ModelFieldsValidator["ModelFieldsValidator"]
        DataclassValidator["DataclassValidator"]
        DataclassArgsValidator["DataclassArgsValidator"]
        ModelValidator["ModelValidator"]
    end
    
    subgraph "Common Features"
        Fields["Field Definitions"]
        ExtraBehavior["Extra Behavior<br/>(ignore/allow/forbid)"]
        ValidationAlias["Validation Aliases<br/>(field name mapping)"]
        FromAttributes["from_attributes<br/>(extract from objects)"]
        DefaultValues["Default Values"]
    end
    
    subgraph "Output Attributes"
        FieldsSet["__pydantic_fields_set__"]
        Extra["__pydantic_extra__"]
        Private["__pydantic_private__"]
        Dict["__dict__"]
    end
    
    TypedDictValidator --> Fields
    ModelFieldsValidator --> Fields
    DataclassValidator --> Fields
    DataclassArgsValidator --> Fields
    ModelValidator --> Fields
    
    Fields --> ExtraBehavior
    Fields --> ValidationAlias
    Fields --> FromAttributes
    Fields --> DefaultValues
    
    ModelFieldsValidator --> FieldsSet
    ModelFieldsValidator --> Extra
    ModelValidator --> FieldsSet
    ModelValidator --> Extra
    ModelValidator --> Private
    ModelValidator --> Dict
```

Sources:
- [src/validators/typed_dict.rs:22-43]()
- [src/validators/model_fields.rs:33-45]()
- [src/validators/dataclass.rs:25-49]()
- [src/validators/model.rs:53-65]()

## Common Concepts

### Field Definitions

All structured validators define fields with:
- **Field name**: The key used in the output
- **Field schema**: A validator for the field value
- **Validation alias**: Alternative names for input lookup (can be paths like `['foo', 'bar']`)
- **Required flag**: Whether the field must be present
- **Default value**: Value to use when field is missing
- **Frozen flag**: Whether the field can be modified during assignment validation

```mermaid
graph LR
    subgraph "Field Structure"
        FieldDef["Field Definition"]
        FieldDef --> Name["name: String"]
        FieldDef --> NamePy["name_py: Py<PyString>"]
        FieldDef --> Validator["validator: Arc<CombinedValidator>"]
        FieldDef --> LookupKey["lookup_key_collection: LookupKeyCollection"]
        FieldDef --> Frozen["frozen: bool"]
    end
    
    subgraph "Lookup Keys"
        LookupKey --> Alias["Validation Alias"]
        LookupKey --> FieldName["Field Name"]
        LookupKey --> Paths["Nested Paths"]
    end
```

Sources:
- [src/validators/typed_dict.rs:23-29]()
- [src/validators/model_fields.rs:23-29]()
- [src/validators/dataclass.rs:26-35]()

### Extra Behavior

The `ExtraBehavior` enum controls how extra (unknown) fields are handled:

| Behavior | Description | Output |
|----------|-------------|--------|
| `Ignore` | Extra fields are silently dropped | Not included in output |
| `Forbid` | Extra fields cause validation error | Error raised |
| `Allow` | Extra fields are kept | Stored in `__pydantic_extra__` or included in dict |

```mermaid
flowchart TD
    Input["Input with extra fields"] --> Check{"extra_behavior?"}
    Check -->|"Ignore"| Drop["Drop extra fields"]
    Check -->|"Forbid"| Error["Raise ErrorTypeDefaults::ExtraForbidden"]
    Check -->|"Allow"| Store["Store in __pydantic_extra__<br/>or include in output dict"]
    
    Drop --> Output["Return validated output"]
    Store --> ValidateExtras{"extras_validator<br/>defined?"}
    ValidateExtras -->|"Yes"| Validate["Validate extra values"]
    ValidateExtras -->|"No"| Include["Include as-is"]
    Validate --> Output
    Include --> Output
```

Sources:
- [src/validators/typed_dict.rs:61-70]()
- [src/validators/model_fields.rs:61-72]()
- [tests/validators/test_model_fields.py:194-207]()

### Validation Aliases

Fields can have `validation_alias` to accept input under different names or paths:

```python
# Simple alias
field_a: {'validation_alias': 'FieldA'}  # Accept 'FieldA' as input

# Path alias
field_b: {'validation_alias': ['foo', 'bar']}  # Access input['foo']['bar']

# Multiple paths
field_c: {'validation_alias': [['foo', 'bar'], ['baz']]}  # Try multiple paths
```

The `LookupKeyCollection` handles alias resolution and supports both Python and JSON inputs.

Sources:
- [src/lookup_key.rs]()
- [tests/validators/test_model_fields.py:477-528]()
- [tests/validators/test_typed_dict.py:378-412]()

### From Attributes Mode

When `from_attributes=True`, validators can extract fields from object attributes instead of requiring dictionary input. This enables validation of arbitrary Python objects.

```mermaid
flowchart LR
    Input["Object with attributes"] --> GetAttr["getattr(obj, field_name)"]
    GetAttr --> Success["Field value"]
    GetAttr --> Error["AttributeError"]
    Error --> GetAttrError["ErrorType::GetAttributeError"]
```

Sources:
- [src/validators/model_fields.rs:137]()
- [tests/validators/test_model_fields.py:929-973]()

## TypedDict Validator

`TypedDictValidator` validates dictionary-like structures against a schema with named fields. It returns a validated dictionary directly (not a tuple like `ModelFieldsValidator`).

### Structure

```mermaid
graph TB
    TypedDictValidator["TypedDictValidator"] --> fields["fields: Vec<TypedDictField>"]
    TypedDictValidator --> extra_behavior["extra_behavior: ExtraBehavior"]
    TypedDictValidator --> extras_validator["extras_validator: Option<Arc<CombinedValidator>>"]
    TypedDictValidator --> strict["strict: bool"]
    TypedDictValidator --> cls_name["cls_name: Option<String>"]
    
    TypedDictField["TypedDictField"] --> field_name["name: String"]
    TypedDictField --> field_name_py["name_py: Py<PyString>"]
    TypedDictField --> required["required: bool"]
    TypedDictField --> field_validator["validator: Arc<CombinedValidator>"]
    TypedDictField --> lookup_keys["lookup_key_collection: LookupKeyCollection"]
```

### Validation Flow

The validation process:

1. Call `input.validate_dict(strict)` to get a `ValidatedDict`
2. Iterate through fields:
   - Look up field value using `lookup_key_collection`
   - If found: validate with field validator
   - If not found: use default value or raise `ErrorTypeDefaults::Missing`
3. Handle extra fields based on `extra_behavior`
4. Return validated dictionary

```mermaid
flowchart TD
    Input["Input"] --> ValidateDict["input.validate_dict(strict)"]
    ValidateDict --> GetDict["ValidatedDict"]
    GetDict --> IterFields["For each field"]
    
    IterFields --> LookupField["dict.get_item(lookup_key)"]
    LookupField --> FoundField{"Found?"}
    
    FoundField -->|"Yes"| ValidateField["field.validator.validate()"]
    FoundField -->|"No"| CheckDefault{"Has default?"}
    
    ValidateField --> StoreField["output_dict.set_item(field.name_py, value)"]
    CheckDefault -->|"Yes"| GetDefault["field.validator.default_value()"]
    CheckDefault -->|"No, required"| MissingError["ValLineError::Missing"]
    CheckDefault -->|"No, optional"| Skip["Skip field"]
    
    GetDefault --> StoreField
    StoreField --> NextField["Next field"]
    NextField --> IterFields
    
    Skip --> NextField
    MissingError --> CollectErrors["Collect errors"]
    
    IterFields --> AllDone["All fields processed"]
    AllDone --> HandleExtras["Handle extra fields based on extra_behavior"]
    HandleExtras --> ReturnDict["Return PyDict"]
```

### Key Features

- **Total flag**: When `total=True` (default), all fields without explicit `required=False` are required
- **Partial validation**: Supports `allow_partial` mode for streaming/incomplete data
- **Location tracking**: Errors include field locations using `loc_by_alias` configuration

Sources:
- [src/validators/typed_dict.rs:34-145]()
- [src/validators/typed_dict.rs:153-394]()
- [tests/validators/test_typed_dict.py:14-76]()

## ModelFields Validator

`ModelFieldsValidator` validates field dictionaries and returns a tuple of `(model_dict, model_extra, fields_set)`. This validator is the core field validation logic used by `ModelValidator`.

### Structure

```mermaid
graph TB
    ModelFieldsValidator["ModelFieldsValidator"] --> fields["fields: Vec<Field>"]
    ModelFieldsValidator --> model_name["model_name: String"]
    ModelFieldsValidator --> extra_behavior["extra_behavior: ExtraBehavior"]
    ModelFieldsValidator --> extras_validator["extras_validator: Option<Arc<CombinedValidator>>"]
    ModelFieldsValidator --> extras_keys_validator["extras_keys_validator: Option<Arc<CombinedValidator>>"]
    ModelFieldsValidator --> from_attributes["from_attributes: bool"]
    
    Field["Field"] --> name["name: String"]
    Field --> name_py["name_py: Py<PyString>"]
    Field --> validator["validator: Arc<CombinedValidator>"]
    Field --> lookup_key["lookup_key_collection: LookupKeyCollection"]
    Field --> frozen["frozen: bool"]
```

### Return Value

`ModelFieldsValidator` returns a tuple:
```python
(
    model_dict: PyDict,           # Validated field values
    model_extra: PyDict | None,   # Extra fields (if extra='allow')
    fields_set: PySet              # Set of field names that were set
)
```

### Validation Flow

```mermaid
flowchart TD
    Input["Input"] --> CheckMode{"from_attributes?"}
    CheckMode -->|"Yes"| GetAttrs["input.validate_model_fields(strict, from_attributes=True)"]
    CheckMode -->|"No"| GetDict["input.validate_model_fields(strict, from_attributes=False)"]
    
    GetAttrs --> ValidatedDict["ValidatedDict"]
    GetDict --> ValidatedDict
    
    ValidatedDict --> InitDicts["model_dict = PyDict::new()<br/>model_extra_dict_op = None<br/>fields_set_vec = Vec::new()"]
    
    InitDicts --> IterFields["For each field"]
    IterFields --> LookupField["dict.get_item(lookup_key)"]
    LookupField --> Found{"Found?"}
    
    Found -->|"Yes"| Validate["field.validator.validate()"]
    Found -->|"No"| GetDefault["field.validator.default_value()"]
    
    Validate --> StoreInDict["model_dict.set_item(field.name_py, value)"]
    StoreInDict --> AddToSet["fields_set_vec.push(field.name_py)"]
    
    GetDefault --> HasDefault{"Has default?"}
    HasDefault -->|"Yes"| StoreInDict
    HasDefault -->|"No"| MissingError["Missing field error"]
    
    AddToSet --> NextField["Next field"]
    NextField --> IterFields
    
    IterFields --> FieldsDone["All fields processed"]
    FieldsDone --> HandleExtras{"extra_behavior?"}
    
    HandleExtras -->|"Allow"| IterateExtras["Iterate over unused keys"]
    HandleExtras -->|"Forbid"| CheckForExtras["Check for extra fields"]
    HandleExtras -->|"Ignore"| CreateFieldsSet["fields_set = PySet::new(fields_set_vec)"]
    
    IterateExtras --> ValidateExtra["Validate with extras_validator"]
    ValidateExtra --> StoreExtra["Store in model_extra_dict"]
    StoreExtra --> AddExtraToSet["fields_set_vec.push(key)"]
    AddExtraToSet --> MoreExtras{"More extras?"}
    MoreExtras -->|"Yes"| IterateExtras
    MoreExtras -->|"No"| CreateFieldsSet
    
    CheckForExtras --> AnyExtra{"Found extras?"}
    AnyExtra -->|"Yes"| ExtraError["ErrorTypeDefaults::ExtraForbidden"]
    AnyExtra -->|"No"| CreateFieldsSet
    
    CreateFieldsSet --> ReturnTuple["Return (model_dict, model_extra_dict_op, fields_set)"]
```

### Assignment Validation

`ModelFieldsValidator` also supports `validate_assignment()` for validating field updates on existing instances:

```python
validator.validate_assignment(
    obj: PyDict,           # Current model dict
    field_name: str,       # Field being assigned
    field_value: PyAny     # New value
) -> (PyDict, PyDict | None, PySet)
```

This validates the single field and returns an updated tuple. For frozen fields, it raises `ErrorTypeDefaults::FrozenField`.

Sources:
- [src/validators/model_fields.rs:34-117]()
- [src/validators/model_fields.rs:125-389]()
- [src/validators/model_fields.rs:391-491]()
- [tests/validators/test_model_fields.py:44-104]()

## Dataclass Validators

Two validators handle dataclasses: `DataclassValidator` wraps the outer dataclass logic, while `DataclassArgsValidator` handles the field validation.

### DataclassArgsValidator

`DataclassArgsValidator` validates arguments for dataclass initialization, handling both positional and keyword arguments.

```mermaid
graph TB
    DataclassArgsValidator["DataclassArgsValidator"] --> fields["fields: Vec<Field>"]
    DataclassArgsValidator --> positional_count["positional_count: usize"]
    DataclassArgsValidator --> init_only_count["init_only_count: Option<usize>"]
    DataclassArgsValidator --> dataclass_name["dataclass_name: String"]
    DataclassArgsValidator --> extra_behavior["extra_behavior: ExtraBehavior"]
    
    Field["Field"] --> name["name: String"]
    Field --> kw_only["kw_only: bool"]
    Field --> init_only["init_only: bool"]
    Field --> init["init: bool"]
    Field --> validator["validator: Arc<CombinedValidator>"]
    Field --> frozen["frozen: bool"]
```

Key features:
- **kw_only**: Field can only be passed as keyword argument
- **init**: If `False`, field is not accepted in `__init__` but can have a default
- **init_only**: Field is passed to `__post_init__` but not stored as attribute
- **collect_init_only**: If `True`, collects init-only fields into a tuple for `__post_init__`

Validation returns:
- If `collect_init_only=False`: `(output_dict, py.None())`
- If `collect_init_only=True`: `(output_dict, init_only_args_tuple)`

Sources:
- [src/validators/dataclass.rs:38-134]()
- [src/validators/dataclass.rs:141-379]()
- [tests/validators/test_dataclasses.py:16-64]()

### DataclassValidator

`DataclassValidator` wraps `DataclassArgsValidator` and creates the actual dataclass instance.

```mermaid
graph TB
    DataclassValidator["DataclassValidator"] --> validator["validator: Arc<CombinedValidator>"]
    DataclassValidator --> class["class: Py<PyType>"]
    DataclassValidator --> fields["fields: Vec<Py<PyString>>"]
    DataclassValidator --> post_init["post_init: Option<Py<PyString>>"]
    DataclassValidator --> revalidate["revalidate: Revalidate"]
    DataclassValidator --> frozen["frozen: bool"]
    DataclassValidator --> slots["slots: bool"]
```

Validation flow:

```mermaid
flowchart TD
    Input["Input"] --> SelfInstanceCheck{"state.extra().self_instance?"}
    SelfInstanceCheck -->|"Some"| ValidateInit["validate_init()<br/>(in-place validation)"]
    SelfInstanceCheck -->|"None"| InstanceCheck{"Input is dataclass instance?"}
    
    InstanceCheck -->|"Yes"| RevalidateCheck{"revalidate.should_revalidate()?"}
    InstanceCheck -->|"No"| ValidateConstruct["validate_construct()"]
    
    RevalidateCheck -->|"Yes"| ExtractDict["dataclass_to_dict()"]
    RevalidateCheck -->|"No"| ReturnAsIs["Return instance as-is"]
    
    ExtractDict --> ValidateFields["validator.validate()"]
    ValidateConstruct --> ValidateFields
    ValidateInit --> ValidateFields
    
    ValidateFields --> Result["(dc_dict, init_only_args)"]
    Result --> CreateOrUpdate{"Creating new or updating?"}
    
    CreateOrUpdate -->|"Creating"| CreateInstance["create_class(self.class)"]
    CreateOrUpdate -->|"Updating"| GetInstance["Use self_instance"]
    
    CreateInstance --> SetDict["set_dict_call()"]
    GetInstance --> SetDict
    
    SetDict --> SetAttrs{"slots?"}
    SetAttrs -->|"Yes"| SetEachAttr["Set each field via force_setattr"]
    SetAttrs -->|"No"| SetDictAttr["Set __dict__ via force_setattr"]
    
    SetEachAttr --> PostInitCheck{"post_init?"}
    SetDictAttr --> PostInitCheck
    
    PostInitCheck -->|"Some"| CallPostInit["Call __post_init__(init_only_args)"]
    PostInitCheck -->|"None"| Done["Return dataclass instance"]
    
    CallPostInit --> Done
```

The `Revalidate` enum controls instance revalidation:
- `Never`: Accept instances as-is
- `Always`: Always revalidate instances
- `SubclassInstances`: Revalidate only if input is a subclass instance

Sources:
- [src/validators/dataclass.rs:460-522]()
- [src/validators/dataclass.rs:531-689]()
- [src/validators/model.rs:28-51]()
- [tests/validators/test_dataclasses.py:191-304]()

## Model Validator

`ModelValidator` validates data and creates Pydantic model instances. It manages the special `__pydantic_*` attributes and integrates with `ModelFieldsValidator` for field validation.

### Structure

```mermaid
graph TB
    ModelValidator["ModelValidator"] --> revalidate["revalidate: Revalidate"]
    ModelValidator --> validator["validator: Arc<CombinedValidator>"]
    ModelValidator --> class["class: Py<PyType>"]
    ModelValidator --> generic_origin["generic_origin: Option<Py<PyType>>"]
    ModelValidator --> post_init["post_init: Option<Py<PyString>>"]
    ModelValidator --> frozen["frozen: bool"]
    ModelValidator --> custom_init["custom_init: bool"]
    ModelValidator --> root_model["root_model: bool"]
    ModelValidator --> undefined["undefined: Py<PyAny>"]
```

### Pydantic Attributes

Models use special `__pydantic_*` attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `__pydantic_fields_set__` | `PySet` | Set of field names that were explicitly provided |
| `__pydantic_extra__` | `PyDict \| None` | Extra fields when `extra='allow'` |
| `__pydantic_private__` | `PyDict \| None` | Private attributes (not validated) |
| `__dict__` | `PyDict` | Validated field values |

These attributes are set using `force_setattr()` which bypasses custom `__setattr__` methods.

### Validation Flow

```mermaid
flowchart TD
    Input["Input"] --> SelfInstance{"state.extra().self_instance?"}
    SelfInstance -->|"Some"| ValidateInit["validate_init()<br/>(called from __init__)"]
    SelfInstance -->|"None"| InstanceCheck{"Input is model instance?"}
    
    InstanceCheck -->|"Yes"| RevalidateCheck{"revalidate.should_revalidate()?"}
    InstanceCheck -->|"No"| ValidateConstruct["validate_construct()"]
    
    RevalidateCheck -->|"Yes"| ExtractData["Extract __dict__ and __pydantic_extra__"]
    RevalidateCheck -->|"No"| ReturnAsIs["Return instance as-is"]
    
    ExtractData --> MergeExtra["Merge extra into dict if present"]
    MergeExtra --> ValidateFields["validator.validate()"]
    ValidateConstruct --> ValidateFields
    ValidateInit --> ValidateFields
    
    ValidateFields --> Result["(model_dict, model_extra, fields_set)"]
    
    Result --> RootModelCheck{"root_model?"}
    
    RootModelCheck -->|"Yes"| SetRoot["Set 'root' field<br/>fields_set = {'root'}"]
    RootModelCheck -->|"No"| SetModelAttrs["set_model_attrs()<br/>Set __dict__, __pydantic_extra__,<br/>__pydantic_private__, __pydantic_fields_set__"]
    
    SetRoot --> PostInitCheck{"post_init?"}
    SetModelAttrs --> PostInitCheck
    
    PostInitCheck -->|"Some"| CallPostInit["call_post_init(context)"]
    PostInitCheck -->|"None"| Done["Return model instance"]
    
    CallPostInit --> Done
```

### Root Models

When `root_model=True`, the model has a single `root` field instead of multiple named fields:

```python
# Regular model
class MyModel(BaseModel):
    field_a: str
    field_b: int

# Root model
class MyRootModel(BaseModel):
    root: list[int]
```

Root models simplify validation when wrapping a single value.

### Custom Init

When `custom_init=True`, the validator allows passing keyword arguments directly to the class `__init__` instead of validating as a dictionary.

### Assignment Validation

`validate_assignment()` validates updates to model fields:

```mermaid
flowchart TD
    Input["model, field_name, field_value"] --> FrozenCheck{"frozen?"}
    FrozenCheck -->|"Yes"| FrozenError["ErrorTypeDefaults::FrozenInstance"]
    FrozenCheck -->|"No"| RootCheck{"root_model?"}
    
    RootCheck -->|"Yes"| RootFieldCheck{"field_name == 'root'?"}
    RootCheck -->|"No"| RegularValidation["Validate with validator.validate_assignment()"]
    
    RootFieldCheck -->|"Yes"| ValidateRoot["Validate root field"]
    RootFieldCheck -->|"No"| NoSuchAttr["ErrorType::NoSuchAttribute"]
    
    ValidateRoot --> SetRootAttr["force_setattr(model, 'root', value)"]
    
    RegularValidation --> GetDict["Get model.__dict__"]
    GetDict --> GetExtra["Get model.__pydantic_extra__"]
    GetExtra --> MergeDict["Merge dict and extra"]
    MergeDict --> SetField["input_dict.set_item(field_name, field_value)"]
    SetField --> ValidateField["validator.validate_assignment()"]
    ValidateField --> UnpackResult["(validated_dict, validated_extra, validated_fields_set)"]
    UnpackResult --> UpdateFieldsSet["Update model.__pydantic_fields_set__"]
    UpdateFieldsSet --> SetAttrs["force_setattr __dict__ and __pydantic_extra__"]
    
    SetRootAttr --> Done["Return model"]
    SetAttrs --> Done
```

Sources:
- [src/validators/model.rs:53-109]()
- [src/validators/model.rs:117-245]()
- [src/validators/model.rs:247-342]()
- [tests/validators/test_model.py:15-49]()
- [tests/validators/test_function.py:421-453]()

## Default Value Handling

All complex type validators can be combined with the with_default schema for handling default values, validation errors, and conditional omission of fields.

```mermaid
flowchart TD
    subgraph "WithDefault Components"
        WithDefaultValidator["WithDefault Validator"] --> InnerValidator["Inner Validator"]
        WithDefaultValidator --> DefaultType["Default Value Type"]
        WithDefaultValidator --> OnError["OnError Behavior"]
        WithDefaultValidator --> ValidateDefault["Validate Default Flag"]
        WithDefaultValidator --> CopyDefault["Copy Default Flag"]
    end
    
    subgraph "DefaultType Options"
        DefaultType --> DefaultValue["Explicit Default Value"]
        DefaultType --> DefaultFactory["Default Factory Function"]
        DefaultType --> NoDefault["No Default"]
    end
    
    subgraph "OnError Options"
        OnError --> Raise["Raise - Propagate Error"]
        OnError --> Omit["Omit - Skip Field"]
        OnError --> UseDefault["UseDefault - Use Default Value"]
    end
    
    subgraph "Validation Process"
        Input["Input Data"] --> Undefined{"Is\nUndefined?"}
        
        Undefined -->|"Yes"| Default["Use Default Value"]
        Undefined -->|"No"| ValidateInput["Validate Input"]
        
        ValidateInput --> ValidationResult{"Validation\nResult"}
        
        ValidationResult -->|"Success"| Success["Return Validated Value"]
        ValidationResult -->|"UseDefault Error"| Default
        ValidationResult -->|"Other Error"| ErrorHandling["Handle Error\nBased on OnError"]
        
        ErrorHandling -->|"Raise"| Error["Propagate Error"]
        ErrorHandling -->|"Omit"| OmitField["Emit Omit Signal"]
        ErrorHandling -->|"Default"| Default
        
        Default --> ValidateDefaultCheck{"Validate\nDefault?"}
        
        ValidateDefaultCheck -->|"Yes"| ValidateDefaultValue["Validate Default Value"]
        ValidateDefaultCheck -->|"No"| ReturnDefault["Return Default Value"]
        
        ValidateDefaultValue --> DefaultValidationResult{"Validation\nResult"}
        
        DefaultValidationResult -->|"Success"| ReturnDefault
        DefaultValidationResult -->|"Error"| DefaultError["Raise Validation Error"]
    end
```

The `WithDefaultValidator` provides sophisticated default value handling:

1. **Default Value Sources**:
   - Static default values
   - Default factory functions (with optional data access)
   
2. **Error Handling Strategies**:
   - Raise: Propagate validation errors
   - Omit: Omit the field from the result
   - Default: Use the default value when validation fails
   
3. **Default Validation**:
   - Optional validation of default values
   - Consistent handling of default values with validation errors

4. **Default Value Copying**:
   - Deep copying of mutable default values
   - Prevents shared state between instances

Default handling is essential for all complex validators, allowing for fallback values, graceful error recovery, and conditional field inclusion.

Sources:
- [src/validators/with_default.rs:17-79](src/validators/with_default.rs:17-79)
- [src/validators/with_default.rs:80-97](src/validators/with_default.rs:80-97)
- [src/validators/with_default.rs:98-213](src/validators/with_default.rs:98-213)
- [tests/validators/test_with_default.py:22-52](tests/validators/test_with_default.py:22-52)
- [tests/validators/test_with_default.py:211-290](tests/validators/test_with_default.py:211-290)

## Integration Between Complex Type Validators

Complex type validators frequently work together to validate sophisticated data structures. Each validator plays a specific role in the validation ecosystem:

```mermaid
graph TD
    subgraph "Validation Flow Examples"
        A["Union + TypedDict"] --> |"Validates alternative\ndictionary schemas"| Example1["API with multiple\nresponse formats"]
        
        B["Union + Literal"] --> |"Validates tagged unions\nwith literal discriminators"| Example2["Event system with\ndifferent event types"]
        
        C["TypedDict + Dataclass"] --> |"Validates dictionary\nand maps to dataclass"| Example3["Configuration loader\nwith typed structure"]
        
        D["Model + WithDefault"] --> |"Validates with defaults\nand creates model instance"| Example4["Form data with\noptional fields"]
        
        E["TaggedUnion + Model"] --> |"Validates discriminated\nunion into models"| Example5["Polymorphic data\nwith type field"]
    end
```

Common integration patterns include:

1. **Polymorphic Validation**:
   - Union validators to handle alternative types
   - TaggedUnion validators for discriminated unions
   - Literal validators for type tags
   
2. **Structured Data Mapping**:
   - TypedDict validators for dictionary validation
   - Model and Dataclass validators for object mapping
   - WithDefault validators for handling missing data
   
3. **Nested Validation Hierarchies**:
   - Complex validators containing other complex validators
   - Recursive validation of nested structures
   - Field-level validation within structural validators

These integrations enable validation of complex, real-world data structures while maintaining high performance.

Sources:
- [tests/validators/test_typed_dict.py:446-482](tests/validators/test_typed_dict.py:446-482)
- [tests/validators/test_with_default.py:306-337](tests/validators/test_with_default.py:306-337)
- [tests/validators/test_model_init.py:205-248](tests/validators/test_model_init.py:205-248)
- [tests/validators/test_model_root.py:195-226](tests/validators/test_model_root.py:195-226)

## Performance Considerations

Complex type validators are designed with performance in mind, using a variety of optimization techniques:

1. **Specialized Lookup Tables**:
   - The Literal validator uses optimized path for common types
   - Union's smart mode intelligently prioritizes validators
   
2. **Smart Validation Order**:
   - Union's smart mode evaluates validators based on match quality
   - TypedDict tracks field counts for better union discrimination
   
3. **Memory Handling**:
   - Deep copying of default values prevents shared mutable state
   - Careful management of reference counting
   
4. **Efficient Error Collection**:
   - SmallVec for error collections in unions
   - Early return on successful validation

When working with complex validators, consider:

- Using TaggedUnion instead of Union when a discriminator field is available
- Leveraging Literal for fields with a small set of possible values
- Structuring models with validation efficiency in mind

Sources:
- [src/validators/union.rs:101-183](src/validators/union.rs:101-183)
- [src/validators/literal.rs:20-97](src/validators/literal.rs:20-97)
- [src/validators/with_default.rs:153-208](src/validators/with_default.rs:153-208)

## Summary

Complex Type Validators form the backbone of pydantic-core's ability to handle sophisticated data structures. They provide a comprehensive set of tools for validating complex data:

- **Union and TaggedUnion Validators** handle polymorphic data with multiple possible types
- **Literal Validators** ensure values match specified constants
- **TypedDict Validators** validate dictionary-like structures with specific field types
- **Dataclass Validators** validate against Python dataclasses
- **Model Validators** map and validate data to custom model classes
- **WithDefault handling** provides sophisticated default value and error management

Together, these validators enable the validation of complex, nested data structures common in modern applications, while maintaining the high performance that pydantic-core is known for.

---

# Page: Function Validators

# Function Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/generator.rs](src/validators/generator.rs)
- [src/validators/mod.rs](src/validators/mod.rs)
- [tests/validators/test_function.py](tests/validators/test_function.py)
- [tests/validators/test_model.py](tests/validators/test_model.py)

</details>



## Purpose and Scope

Function validators integrate custom Python functions into the validation pipeline, allowing users to inject custom logic at specific points during validation. This page documents the four types of function validators (`function-before`, `function-after`, `function-plain`, `function-wrap`), their execution semantics, the `ValidationInfo` context object, and error handling behavior.

For information about other validator types, see [Validator Architecture](#5.1). For structured validators that commonly use function validators as wrappers, see [Structured Validators](#5.4).

---

## Overview

Function validators wrap user-defined Python functions to extend or customize validation behavior. The four types differ in when they execute relative to the inner validator:

| Type | Description | Inner Validator Required |
|------|-------------|--------------------------|
| `function-before` | Runs before the inner validator, transforms input | Yes |
| `function-after` | Runs after the inner validator, transforms output | Yes |
| `function-plain` | Replaces validation entirely with custom logic | No |
| `function-wrap` | Full control over validation flow, can call inner validator conditionally | Yes |

Each function validator can be configured to receive a `ValidationInfo` parameter (`with-info`) or not (`no-info`), affecting the function signature.

Sources: [src/validators/function.rs:1-587](), [tests/validators/test_function.py:1-1050]()

---

## Function Validator Types

### Execution Flow Diagram

```mermaid
graph TB
    Input["Input Value"]
    
    subgraph "function-before"
        FB_Func["User Function<br/>(transforms input)"]
        FB_Val["Inner Validator"]
        Input --> FB_Func
        FB_Func --> FB_Val
        FB_Val --> FB_Out["Validated Output"]
    end
    
    subgraph "function-after"
        FA_Val["Inner Validator"]
        FA_Func["User Function<br/>(transforms output)"]
        Input --> FA_Val
        FA_Val --> FA_Func
        FA_Func --> FA_Out["Transformed Output"]
    end
    
    subgraph "function-plain"
        FP_Func["User Function<br/>(full validation)"]
        Input --> FP_Func
        FP_Func --> FP_Out["Output"]
    end
    
    subgraph "function-wrap"
        FW_Func["User Function"]
        FW_Handler["ValidatorCallable<br/>(inner validator)"]
        Input --> FW_Func
        FW_Func -.can call.-> FW_Handler
        FW_Func --> FW_Out["Output"]
        FW_Handler -.validates.-> FW_Val["Inner Validator"]
    end
```

Sources: [src/validators/function.rs:84-417](), [tests/validators/test_function.py:26-419]()

---

## FunctionBeforeValidator

The `FunctionBeforeValidator` executes a user function before passing the result to the inner validator. This allows transforming or normalizing input data before validation.

**Schema Structure:**
```python
{
    'type': 'function-before',
    'function': {
        'type': 'with-info' | 'no-info',
        'function': callable,
        'field_name': Optional[str]  # deprecated
    },
    'schema': <inner_validator_schema>
}
```

**Function Signatures:**
- `with-info`: `(input_value: Any, info: ValidationInfo) -> Any`
- `no-info`: `(input_value: Any) -> Any`

**Implementation:** The validator calls the user function with the input, then validates the returned value using the inner validator. Both operations use the same `ValidationState` context.

**Key Code:**
- Struct definition: [src/validators/function.rs:84-92]()
- Validation logic: [src/validators/function.rs:96-156]()
- Build implementation: [src/validators/function.rs:47-82]()

Sources: [src/validators/function.rs:84-156](), [tests/validators/test_function.py:26-144]()

---

## FunctionAfterValidator

The `FunctionAfterValidator` executes the inner validator first, then passes the validated output to a user function for post-processing.

**Schema Structure:**
```python
{
    'type': 'function-after',
    'function': {
        'type': 'with-info' | 'no-info',
        'function': callable,
        'field_name': Optional[str]  # deprecated
    },
    'schema': <inner_validator_schema>
}
```

**Function Signatures:**
- `with-info`: `(validated_value: Any, info: ValidationInfo) -> Any`
- `no-info`: `(validated_value: Any) -> Any`

**Implementation:** The inner validator runs first. If successful, the user function is called with the validated value. The function's return value becomes the final output.

**Key Code:**
- Struct definition: [src/validators/function.rs:158-166]()
- Validation logic: [src/validators/function.rs:170-230]()

Sources: [src/validators/function.rs:158-230](), [tests/validators/test_function.py:304-398]()

---

## FunctionPlainValidator

The `FunctionPlainValidator` replaces validation entirely with a user-defined function. There is no inner validator—the function is responsible for all validation logic.

**Schema Structure:**
```python
{
    'type': 'function-plain',
    'function': {
        'type': 'with-info' | 'no-info',
        'function': callable,
        'field_name': Optional[str]  # deprecated
    }
}
```

**Function Signatures:**
- `with-info`: `(input_value: Any, info: ValidationInfo) -> Any`
- `no-info`: `(input_value: Any) -> Any`

**Implementation:** The function is called directly with the input. Whatever it returns becomes the validated output. This validator type is commonly used for custom serialization or complex validation logic that cannot be expressed declaratively.

**Key Code:**
- Struct definition: [src/validators/function.rs:232-239]()
- Build implementation: [src/validators/function.rs:241-263]()
- Validation logic: [src/validators/function.rs:267-292]()

Sources: [src/validators/function.rs:232-292](), [tests/validators/test_function.py:401-419]()

---

## FunctionWrapValidator

The `FunctionWrapValidator` provides maximum control by giving the user function a callable handler that wraps the inner validator. The function decides if, when, and how to call the inner validator.

**Schema Structure:**
```python
{
    'type': 'function-wrap',
    'function': {
        'type': 'with-info' | 'no-info',
        'function': callable,
        'field_name': Optional[str]  # deprecated
    },
    'schema': <inner_validator_schema>
}
```

**Function Signatures:**
- `with-info`: `(input_value: Any, handler: ValidatorCallable, info: ValidationInfo) -> Any`
- `no-info`: `(input_value: Any, handler: ValidatorCallable) -> Any`

**ValidatorCallable Interface:**

The `handler` parameter is a `ValidatorCallable` or `AssignmentValidatorCallable` object (depending on whether this is standard validation or `validate_assignment`). It has a `__call__` method:

```python
def __call__(self, input_value: Any, outer_location: Optional[LocItem] = None) -> Any:
    """Validates input_value using the inner validator."""
```

**Use Cases:**
- Conditional validation (skip validation under certain conditions)
- Error handling and retry logic
- Validation result transformation
- Logging or debugging validation flow

**Implementation:** The validator creates a `ValidatorCallable` wrapping the inner validator and an `InternalValidator` that maintains validation state. The user function receives this callable and can invoke it zero, one, or multiple times.

**Key Code:**
- Struct definition: [src/validators/function.rs:294-304]()
- ValidatorCallable: [src/validators/function.rs:419-449]()
- AssignmentValidatorCallable: [src/validators/function.rs:451-485]()
- Validation logic: [src/validators/function.rs:366-417]()
- InternalValidator (maintains state): [src/validators/generator.rs:218-351]()

Sources: [src/validators/function.rs:294-417](), [src/validators/generator.rs:218-351](), [tests/validators/test_function.py:170-302]()

---

## ValidationInfo

The `ValidationInfo` object provides context about the validation operation to user functions. It is passed as the second parameter (or third for wrap validators) when using `with-info` function type.

### ValidationInfo Structure

```mermaid
classDiagram
    class ValidationInfo {
        +config: PyAny
        +context: Optional[PyAny]
        +data: Optional[PyDict]
        +field_name: Optional[PyString]
        +mode: InputType
        +__repr__() str
    }
    
    class Extra {
        +input_type: InputType
        +strict: Optional[bool]
        +from_attributes: Optional[bool]
        +context: Optional[PyAny]
        +field_name: Optional[PyString]
        +data: Optional[PyDict]
    }
    
    ValidationInfo --> Extra : "built from"
    
    class InputType {
        <<enumeration>>
        Python
        Json
        String
    }
    
    ValidationInfo --> InputType
```

Sources: [src/validators/function.rs:530-586]()

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `config` | `Py<PyAny>` | Configuration dict passed to `SchemaValidator.__new__` |
| `context` | `Option<Py<PyAny>>` | User-provided context from `validate_python(..., context=...)` |
| `data` | `Option<Py<PyDict>>` | For field validators: partially validated data from other fields |
| `field_name` | `Option<Py<PyString>>` | Name of the field being validated (if applicable) |
| `mode` | `InputType` | Validation mode: `'python'`, `'json'`, or `'string'` |

**Data Field Behavior:**

For model and typed dict validators, the `data` field contains the validated values of fields that were processed before the current field. This allows validators to access other field values during validation.

**Field Name Tracking:**

The `field_name` is automatically set when validating fields in models, typed dicts, and dataclasses. It can also be manually specified in the function schema (deprecated) or is inferred from the field context during validation.

**Key Code:**
- ValidationInfo struct: [src/validators/function.rs:530-537]()
- Construction from Extra: [src/validators/function.rs:547-555]()
- Field name tracking: [src/validators/function.rs:104-110](), [src/validators/function.rs:180-185]()

Sources: [src/validators/function.rs:530-586](), [tests/validators/test_function.py:571-862]()

---

## Error Handling

Function validators convert Python exceptions raised by user functions into validation errors. The conversion behavior depends on the exception type.

### Error Conversion Rules

```mermaid
graph TB
    PyErr["Python Exception"]
    
    ValueError["ValueError"]
    AssertionError["AssertionError"]
    TypeError["TypeError"]
    PydanticCustomError["PydanticCustomError"]
    PydanticKnownError["PydanticKnownError"]
    ValidationError["ValidationError"]
    PydanticOmit["PydanticOmit"]
    PydanticUseDefault["PydanticUseDefault"]
    Other["Other Exceptions"]
    
    PyErr --> ValueError
    PyErr --> AssertionError
    PyErr --> TypeError
    PyErr --> PydanticCustomError
    PyErr --> PydanticKnownError
    PyErr --> ValidationError
    PyErr --> PydanticOmit
    PyErr --> PydanticUseDefault
    PyErr --> Other
    
    ValueError --> VE["ValError::ValueError<br/>(validation error)"]
    AssertionError --> AE["ValError::AssertionError<br/>(validation error)"]
    TypeError --> TE["InternalErr<br/>(propagated as-is)"]
    PydanticCustomError --> PCE["ValError from custom error"]
    PydanticKnownError --> PKE["ValError from known error"]
    ValidationError --> VAL["ValError::LineErrors<br/>(from existing error)"]
    PydanticOmit --> Omit["ValError::Omit"]
    PydanticUseDefault --> Default["ValError::UseDefault"]
    Other --> IE["InternalErr<br/>(propagated as-is)"]
```

Sources: [src/validators/function.rs:487-528]()

### Exception Types

**Validation Errors (converted to `ValError`):**
- `ValueError`: Converted to `ErrorType::ValueError` with the error message
- `AssertionError`: Converted to `ErrorType::AssertionError` with the assertion message
- `PydanticCustomError`: Custom validation error with user-defined type and message
- `PydanticKnownError`: Pre-defined pydantic error types
- `ValidationError`: Existing validation error, line errors extracted and propagated
- `PydanticOmit`: Special error to omit a value (e.g., in generators)
- `PydanticUseDefault`: Special error to use default value instead

**Runtime Errors (propagated as-is):**
- `TypeError`: Propagated unchanged (typically indicates incorrect function signature)
- All other exceptions: Propagated as internal errors

**Implementation:** The `convert_err` function ([src/validators/function.rs:507-528]()) handles all error conversions. It extracts error messages, wraps them in appropriate `ValError` variants, and preserves the original Python exception for context.

**Key Code:**
- Error conversion: [src/validators/function.rs:507-528]()
- Error application: [src/validators/function.rs:116](), [src/validators/function.rs:191](), [src/validators/function.rs:286](), [src/validators/function.rs:356]()
- py_err_string macro: [src/validators/function.rs:487-503]()

Sources: [src/validators/function.rs:487-528](), [tests/validators/test_function.py:44-569]()

---

## Integration with Structured Validators

Function validators are commonly used to wrap model, typed dict, and dataclass validators to provide custom validation logic at the schema level or field level.

### Model-Level Function Validators

```mermaid
graph LR
    Input["Input Dict"]
    
    subgraph "Model Schema"
        FuncBefore["function-before"]
        ModelFields["model-fields"]
        FuncAfter["function-after"]
        
        Input --> FuncBefore
        FuncBefore --> ModelFields
        ModelFields --> FuncAfter
    end
    
    FuncAfter --> Output["Model Instance"]
    
    ModelFields --> Field1["field_a: str"]
    ModelFields --> Field2["field_b: int"]
```

Sources: [tests/validators/test_model.py:219-325](), [tests/validators/test_function.py:913-957]()

### Field-Level Function Validators

When a function validator is applied to an individual field, the `ValidationInfo` provides:
- `field_name`: The name of the field being validated
- `data`: A dictionary of previously validated fields (for typed dicts)

**Example Flow for Typed Dict:**

```python
schema = typed_dict_schema({
    'field_a': typed_dict_field(int_schema()),
    'field_b': typed_dict_field(int_schema()),
    'field_c': typed_dict_field(
        with_info_after_validator_function(my_func, str_schema())
    )
})
```

When validating `{'field_a': 1, 'field_b': 2, 'field_c': 'foo'}`:
1. `field_a` validates to `1`
2. `field_b` validates to `2`
3. `field_c` validation begins:
   - Inner str_schema validates `'foo'` to `'foo'`
   - `my_func` is called with `ValidationInfo(field_name='field_c', data={'field_a': 1, 'field_b': 2})`

**Key Code:**
- Field name in typed dicts: Tests demonstrate at [tests/validators/test_function.py:805-836]()
- Field name in models: Tests demonstrate at [tests/validators/test_function.py:571-803]()
- Data field population: Validated fields are accumulated and passed in `ValidationState`

Sources: [tests/validators/test_function.py:571-862](), [tests/validators/test_model.py:1054-1097]()

---

## Validate Assignment Behavior

Function validators support `validate_assignment`, which validates a single field change on an existing model instance. The behavior differs slightly by validator type.

### Assignment Validation Flow

```mermaid
sequenceDiagram
    participant User
    participant Validator as SchemaValidator
    participant FuncVal as Function Validator
    participant Inner as Inner Validator
    participant Model as Model Instance
    
    User->>Validator: validate_assignment(obj, 'field_a', new_value)
    Validator->>FuncVal: validate_assignment(obj, 'field_a', new_value, state)
    
    alt function-before
        FuncVal->>FuncVal: func(new_value) -> transformed
        FuncVal->>Inner: validate_assignment(obj, 'field_a', transformed, state)
    else function-after
        FuncVal->>Inner: validate_assignment(obj, 'field_a', new_value, state)
        Inner-->>FuncVal: validated_value
        FuncVal->>FuncVal: func(validated_value) -> result
    else function-wrap
        FuncVal->>FuncVal: Create AssignmentValidatorCallable
        FuncVal->>FuncVal: func(obj, handler)
        Note over FuncVal: Handler wraps validate_assignment
    end
    
    FuncVal-->>Validator: Updated Model
    Validator-->>User: Model with field updated
```

Sources: [src/validators/function.rs:138-151](), [src/validators/function.rs:212-225](), [src/validators/function.rs:391-412]()

**Key Differences:**
- **function-before**: Transforms the new value before passing to inner validator's `validate_assignment`
- **function-after**: Inner validator runs first, then function transforms result
- **function-wrap**: Receives an `AssignmentValidatorCallable` that wraps the assignment operation

**Implementation Details:**
- Before validator: [src/validators/function.rs:138-151]()
- After validator: [src/validators/function.rs:212-225]()
- Wrap validator: [src/validators/function.rs:391-412]()
- AssignmentValidatorCallable: [src/validators/function.rs:451-485]()

Sources: [src/validators/function.rs:138-151](), [src/validators/function.rs:212-225](), [src/validators/function.rs:391-412](), [tests/validators/test_function.py:421-453](), [tests/validators/test_model.py:1054-1097]()

---

## Schema Compilation

Function validators are built through the standard `BuildValidator` trait. The build process extracts function metadata and wraps the function along with its inner validator (if any).

### Build Process

```mermaid
graph TB
    Schema["Function Schema Dict"]
    
    Schema --> Extract["destructure_function_schema"]
    Extract --> FuncInfo["FunctionInfo<br/>· function: Py&lt;PyAny&gt;<br/>· field_name: Option<br/>· info_arg: bool"]
    
    Schema --> BuildInner["build_validator<br/>(for inner schema)"]
    BuildInner --> InnerVal["Arc&lt;CombinedValidator&gt;"]
    
    FuncInfo --> Build["BuildValidator::build"]
    InnerVal --> Build
    Config["Config"] --> Build
    
    Build --> Combined["CombinedValidator::<br/>FunctionBefore/After/Plain/Wrap"]
    
    Combined --> Name["Validator Name<br/>function-X[func_name(), inner_name]"]
```

Sources: [src/validators/function.rs:30-82]()

### FunctionInfo Extraction

The `destructure_function_schema` function ([src/validators/function.rs:30-45]()) extracts:
- `function`: The Python callable to invoke
- `info_arg`: Whether the function expects a `ValidationInfo` parameter (`with-info` vs `no-info`)
- `field_name`: Optional field name (deprecated, now inferred from context)

### Validator Names

Each function validator generates a name in the format:
```
function-{type}[{function_name}(), {inner_validator_name}]
```

For example: `function-before[my_validator(), str]`

**Key Code:**
- FunctionInfo struct: [src/validators/function.rs:23-28]()
- Schema destructuring: [src/validators/function.rs:30-45]()
- Build macro: [src/validators/function.rs:47-82]()
- Name generation: [src/validators/function.rs:59-64]()

Sources: [src/validators/function.rs:23-82](), [src/validators/mod.rs:608-611]()

---

## CombinedValidator Integration

Function validators are variants of the `CombinedValidator` enum, allowing them to be composed with any other validator type through the enum dispatch pattern.

### Enum Variants

From [src/validators/mod.rs:745-844]():

```rust
pub enum CombinedValidator {
    // ... other validators ...
    FunctionBefore(function::FunctionBeforeValidator),
    FunctionAfter(function::FunctionAfterValidator),
    FunctionPlain(function::FunctionPlainValidator),
    FunctionWrap(function::FunctionWrapValidator),
    // ... other validators ...
}
```

Each function validator implements the `Validator` trait ([src/validators/mod.rs:848-885]()):
- `validate()`: Primary validation method
- `validate_assignment()`: Field assignment validation (for before/after/wrap)
- `get_name()`: Returns the validator's display name

**Macro Registration:**

Function validators are registered in the `validator_match!` macro at [src/validators/mod.rs:608-611]():
```rust
function::FunctionAfterValidator,
function::FunctionBeforeValidator,
function::FunctionPlainValidator,
function::FunctionWrapValidator,
```

Sources: [src/validators/mod.rs:745-844](), [src/validators/mod.rs:569-665](), [src/validators/mod.rs:848-885]()

---

## Performance Considerations

Function validators introduce Python function call overhead but provide maximum flexibility. Key performance characteristics:

**Overhead Sources:**
- Python function invocation (FFI boundary crossing)
- ValidationInfo object construction (for `with-info` functions)
- Error conversion and exception handling

**Optimization Strategies:**
- Use `no-info` functions when validation context is not needed (avoids `ValidationInfo` construction)
- Prefer declarative validators (int, str, etc.) when possible—function validators are slower
- For `function-wrap`, minimize the number of handler calls

**Memory Considerations:**
- Function validators store references to Python callables (`Py<PyAny>`)
- `FunctionWrapValidator` creates `InternalValidator` instances that clone validation state
- The config is cloned for each `ValidationInfo` instance

Sources: [src/validators/function.rs:84-417](), [src/validators/generator.rs:244-271]()

---

# Page: Logic Validators

# Logic Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/validators/function.rs](src/validators/function.rs)
- [src/validators/mod.rs](src/validators/mod.rs)
- [tests/benchmarks/test_micro_benchmarks.py](tests/benchmarks/test_micro_benchmarks.py)
- [tests/test_schema_functions.py](tests/test_schema_functions.py)

</details>



Logic validators provide compositional and control-flow mechanisms for building complex validation schemas. They orchestrate multiple validation strategies rather than validating specific data types directly. This includes union types, optional values, default handling, sequential validation chains, mode switching, and recursive schema references.

For validators that handle primitive types, see [Basic Type Validators](#5.2). For validators that process collections, see [Collection Validators](#5.3). For validators that wrap user-defined functions, see [Function Validators](#5.5).

## Logic Validator Taxonomy

The following diagram shows the logic validator types and their roles in the validation system:

```mermaid
graph TB
    subgraph "Logic Validators"
        UV["UnionValidator<br/>smart union disambiguation"]
        TUV["TaggedUnionValidator<br/>discriminated unions"]
        NV["NullableValidator<br/>Optional[T] shorthand"]
        
        WDV["WithDefaultValidator<br/>default values & factories"]
        
        CV["ChainValidator<br/>sequential validation steps"]
        
        LSV["LaxOrStrictValidator<br/>mode-based selection"]
        JPV["JsonOrPythonValidator<br/>input-type selection"]
        
        DRV["DefinitionRefValidator<br/>recursive references"]
        DVB["DefinitionsValidatorBuilder<br/>schema registry"]
    end
    
    subgraph "Categories"
        CHOICE["Choice Validators<br/>Multiple alternatives"]
        DEFAULT["Default Handling<br/>Missing value resolution"]
        SEQ["Sequential Logic<br/>Chained validation"]
        MODE["Mode Selection<br/>Context-based dispatch"]
        REC["Recursive Support<br/>Self-referencing schemas"]
    end
    
    UV --> CHOICE
    TUV --> CHOICE
    NV --> CHOICE
    
    WDV --> DEFAULT
    
    CV --> SEQ
    
    LSV --> MODE
    JPV --> MODE
    
    DRV --> REC
    DVB --> REC
```

**Sources:** [src/validators/mod.rs:745-844](), [src/validators/mod.rs:569-664]()

## Union Validators

Union validators validate input against multiple alternative schemas, returning the first successful match. They implement smart union disambiguation using exactness tracking.

### UnionValidator

`UnionValidator` tries each choice sequentially until one succeeds. It uses the `Exactness` enum (Exact, Strict, Lax) to track how precisely each choice matched and selects the most exact match to disambiguate cases like `Union[int, bool]` where both might succeed.

```mermaid
graph LR
    INPUT["Input Value"] --> TRY1["Try Choice 1"]
    TRY1 -->|Success| CHECK1["Check Exactness"]
    TRY1 -->|Failure| TRY2["Try Choice 2"]
    TRY2 -->|Success| CHECK2["Check Exactness"]
    TRY2 -->|Failure| TRY3["Try Choice 3"]
    TRY3 -->|Success| CHECK3["Check Exactness"]
    TRY3 -->|Failure| ERROR["ValError::LineErrors"]
    
    CHECK1 --> CMP["Compare Exactness<br/>Select most exact"]
    CHECK2 --> CMP
    CHECK3 --> CMP
    
    CMP --> BEST["Return Best Match"]
    
    subgraph "Exactness Priority"
        EX["Exact > Strict > Lax"]
    end
```

Schema construction:
```python
# Multiple alternatives
core_schema.union_schema([
    core_schema.int_schema(),
    core_schema.str_schema(),
    core_schema.bool_schema()
])
```

**Sources:** [src/validators/union.rs](), [src/validators/mod.rs:577-578](), [tests/benchmarks/test_micro_benchmarks.py:666-711]()

### TaggedUnionValidator

`TaggedUnionValidator` uses a discriminator field to directly select the appropriate schema without trying all alternatives. This provides O(1) selection instead of O(n) for large unions.

```mermaid
graph TB
    INPUT["Input Value"] --> EXTRACT["Extract Discriminator Field"]
    EXTRACT --> LOOKUP["Lookup in Choices Map"]
    
    LOOKUP -->|Found| VALIDATE["Validate with Selected Schema"]
    LOOKUP -->|Not Found| ERROR["ValError: Unknown Tag"]
    
    VALIDATE -->|Success| OUTPUT["Return Validated Value"]
    VALIDATE -->|Failure| FAIL["ValError with Context"]
    
    subgraph "Discriminator Types"
        STR["String discriminators"]
        INT["Integer discriminators"]
        FUNC["Function-based extraction"]
    end
    
    EXTRACT -.supports.-> STR
    EXTRACT -.supports.-> INT
    EXTRACT -.supports.-> FUNC
```

Schema construction:
```python
# Discriminated union
core_schema.tagged_union_schema(
    choices={
        'user': user_schema,
        'admin': admin_schema,
        'guest': guest_schema
    },
    discriminator='role'
)
```

**Sources:** [src/validators/union.rs](), [src/validators/mod.rs:750](), [tests/benchmarks/test_micro_benchmarks.py:1299-1337]()

### Union Configuration

| Configuration | Type | Description |
|---------------|------|-------------|
| `choices` | List[CoreSchema] or Dict[Tag, CoreSchema] | Alternative schemas to try |
| `discriminator` | str or function (tagged only) | Field or function to extract tag |
| `custom_error_type` | str | Override error type for failures |
| `custom_error_message` | str | Custom error message |
| `strict` | bool | Enable strict mode for all choices |
| `custom_error_context` | dict | Additional error context |

**Sources:** [tests/test_schema_functions.py:161-180](), [src/validators/mod.rs:577-578]()

## Nullable Validator

`NullableValidator` is syntactic sugar for `Union[T, None]`, providing a more efficient implementation than a general union with two choices.

```mermaid
graph LR
    INPUT["Input Value"] --> CHECK_NONE{"Is None?"}
    
    CHECK_NONE -->|Yes| NONE["Return None<br/>Py::None"]
    CHECK_NONE -->|No| VALIDATE["Validate with<br/>Inner Schema"]
    
    VALIDATE -->|Success| OUTPUT["Return Validated Value"]
    VALIDATE -->|Failure| ERROR["ValError"]
    
    subgraph "Optimization"
        OPT["Single none check<br/>vs full union logic"]
    end
```

Schema construction:
```python
# Nullable shorthand
core_schema.nullable_schema(core_schema.int_schema())

# Equivalent to (but more efficient than):
core_schema.union_schema([
    core_schema.int_schema(),
    core_schema.none_schema()
])
```

**Sources:** [src/validators/nullable.rs](), [src/validators/mod.rs:752](), [src/validators/mod.rs:580](), [tests/benchmarks/test_micro_benchmarks.py:549-556]()

## Default Value Validator

`WithDefaultValidator` provides default values when input is missing or when validation would otherwise fail with `Omit` or `UseDefault` signals.

### Default Types

The `DefaultType` enum (exported from `with_default` module) distinguishes between different default behaviors:

```mermaid
graph TB
    WDV["WithDefaultValidator"]
    
    WDV --> DT["DefaultType Enum"]
    
    DT --> DEFAULT["Default<br/>Static value"]
    DT --> FACTORY["DefaultFactory<br/>Callable to generate value"]
    
    DEFAULT --> EVAL_DEFAULT["Evaluate at<br/>Schema Build Time"]
    FACTORY --> EVAL_FACTORY["Call at<br/>Validation Time"]
    
    subgraph "Validation Flow"
        INPUT["Input"] --> CHECK{"Missing or<br/>UseDefault signal?"}
        CHECK -->|Yes| GET_DEFAULT["Get Default Value"]
        CHECK -->|No| VALIDATE["Validate Inner Schema"]
        
        GET_DEFAULT --> STATIC{"DefaultType?"}
        STATIC -->|Default| RETURN_STATIC["Return Static Value"]
        STATIC -->|DefaultFactory| CALL_FACTORY["Call Factory Function"]
        
        CALL_FACTORY --> CHECK_DATA{"Accepts 'data' kwarg?"}
        CHECK_DATA -->|Yes| CALL_WITH_DATA["factory(data=...)"]
        CHECK_DATA -->|No| CALL_NO_DATA["factory()"]
    end
```

Schema construction:
```python
# Static default
core_schema.with_default_schema(
    schema=core_schema.int_schema(),
    default=42
)

# Factory function
def make_list():
    return []

core_schema.with_default_schema(
    schema=core_schema.list_schema(),
    default_factory=make_list
)
```

**Sources:** [src/validators/with_default.rs](), [src/validators/mod.rs:71](), [src/validators/mod.rs:821](), [tests/benchmarks/test_micro_benchmarks.py:937-955](), [tests/test_schema_functions.py:146-159]()

### Default Configuration

| Configuration | Type | Description |
|---------------|------|-------------|
| `schema` | CoreSchema | Inner schema to validate |
| `default` | Any | Static default value (mutually exclusive with `default_factory`) |
| `default_factory` | Callable | Function to generate default value |
| `on_error` | 'raise' or 'default' | Return default on validation error |
| `validate_default` | bool | Whether to validate the default value |

**Sources:** [src/validators/with_default.rs]()

## Chain Validator

`ChainValidator` applies a sequence of validators in order, where the output of each step becomes the input to the next. This enables multi-stage transformations.

```mermaid
graph LR
    INPUT["Input Value"] --> STEP1["Step 1<br/>Validator"]
    STEP1 -->|"output1"| STEP2["Step 2<br/>Validator"]
    STEP2 -->|"output2"| STEP3["Step 3<br/>Validator"]
    STEP3 -->|"output3"| OUTPUT["Final Output"]
    
    STEP1 -.->|Failure| ERROR1["ValError"]
    STEP2 -.->|Failure| ERROR2["ValError"]
    STEP3 -.->|Failure| ERROR3["ValError"]
    
    ERROR1 --> AGGREGATE["Error at step N"]
    ERROR2 --> AGGREGATE
    ERROR3 --> AGGREGATE
    
    subgraph "Example: str → Decimal → validated"
        EX1["'42.5'"] --> EX2["Decimal('42.5')"]
        EX2 --> EX3["Validated Decimal"]
    end
```

Schema construction:
```python
# Multi-step validation/transformation
core_schema.chain_schema([
    core_schema.str_schema(),
    core_schema.no_info_plain_validator_function(lambda v: Decimal(v)),
    core_schema.no_info_plain_validator_function(lambda v: v * 2)
])
```

**Sources:** [src/validators/chain.rs](), [src/validators/mod.rs:823](), [tests/benchmarks/test_micro_benchmarks.py:957-1014](), [tests/test_schema_functions.py:181-185]()

### Chain vs Function Validators

While `ChainValidator` applies validators sequentially, it differs from function validators:

| Validator | Purpose | Timing |
|-----------|---------|--------|
| `ChainValidator` | Sequential schema validation | Each step is a full validator |
| `FunctionAfterValidator` | Post-process validated value | Function runs after schema validation |
| `FunctionBeforeValidator` | Pre-process input | Function runs before schema validation |

**Sources:** [src/validators/chain.rs](), [src/validators/function.rs:158-230]()

## Mode Selection Validators

### LaxOrStrictValidator

`LaxOrStrictValidator` selects between lax and strict validation schemas based on the `strict` flag in `Extra`.

```mermaid
graph TB
    INPUT["Input + ValidationState"] --> CHECK{"state.extra().strict?"}
    
    CHECK -->|Some(true)| STRICT["Validate with<br/>strict_schema"]
    CHECK -->|Some(false)| LAX["Validate with<br/>lax_schema"]
    CHECK -->|None| LAX
    
    STRICT --> OUTPUT["Validated Output"]
    LAX --> OUTPUT
    
    subgraph "Example: UUID Validation"
        STRICT_UUID["strict_schema:<br/>is_instance(UUID)"]
        LAX_UUID["lax_schema:<br/>union(is_instance(UUID),<br/>parse_uuid_string)"]
    end
```

Schema construction:
```python
# Different validation based on mode
core_schema.lax_or_strict_schema(
    lax_schema=core_schema.union_schema([
        core_schema.is_instance_schema(UUID),
        parse_uuid_schema
    ]),
    strict_schema=core_schema.is_instance_schema(UUID)
)
```

**Sources:** [src/validators/lax_or_strict.rs](), [src/validators/mod.rs:825](), [tests/test_schema_functions.py:271-274]()

### JsonOrPythonValidator

`JsonOrPythonValidator` dispatches to different schemas based on `InputType` (JSON vs Python).

```mermaid
graph TB
    INPUT["Input + ValidationState"] --> CHECK{"state.extra()<br/>.input_type?"}
    
    CHECK -->|InputType::Json| JSON["Validate with<br/>json_schema"]
    CHECK -->|InputType::Python| PYTHON["Validate with<br/>python_schema"]
    CHECK -->|InputType::String| PYTHON
    
    JSON --> OUTPUT["Validated Output"]
    PYTHON --> OUTPUT
    
    subgraph "Use Case: Different Parsing"
        JSON_PARSE["json_schema:<br/>Parse from JSON string"]
        PY_PARSE["python_schema:<br/>Accept Python object"]
    end
```

Schema construction:
```python
# Different validation for JSON vs Python
core_schema.json_or_python_schema(
    json_schema=core_schema.str_schema(strict=True),
    python_schema=core_schema.union_schema([
        core_schema.is_instance_schema(MyType),
        parse_from_dict_schema
    ])
)
```

**Sources:** [src/validators/json_or_python.rs](), [src/validators/mod.rs:840](), [tests/test_schema_functions.py:275-279]()

## Recursive Definition System

The recursive definition system enables self-referencing and forward-referencing schemas through a two-phase compilation process.

### Architecture

```mermaid
graph TB
    subgraph "Phase 1: Registration"
        SCHEMA["Schema with 'ref' field"]
        BUILDER["DefinitionsBuilder"]
        
        SCHEMA -->|"add_definition()"| BUILDER
        BUILDER --> MAP["HashMap<String, LazyValidator>"]
    end
    
    subgraph "Phase 2: Resolution"
        REF["DefinitionRefValidator<br/>schema_ref: 'my-ref'"]
        FINISH["definitions_builder.finish()"]
        
        FINISH --> RESOLVE["Resolve all<br/>DefinitionRefValidator"]
        RESOLVE --> LOOKUP["Lookup in Definitions"]
        LOOKUP --> VALIDATOR["Arc<CombinedValidator>"]
    end
    
    subgraph "Schema Construction"
        OUTER["definitions_schema()"]
        INNER["schema with definition_reference_schema()"]
        DEFS["List of schemas with 'ref'"]
        
        OUTER -->|"wraps"| INNER
        OUTER -->|"provides"| DEFS
    end
    
    SCHEMA -.compiled by.-> BUILDER
    REF -.resolved by.-> FINISH
```

**Sources:** [src/definitions.rs](), [src/validators/definitions.rs](), [src/validators/mod.rs:838]()

### DefinitionsBuilder

`DefinitionsBuilder` accumulates schema definitions during the build phase and resolves references in the finish phase.

| Method | Description |
|--------|-------------|
| `new()` | Create new builder |
| `add_definition(ref: &str, validator: LazyValidator)` | Register a schema with a reference name |
| `get_definition(ref: &str)` | Retrieve a registered definition |
| `finish()` | Resolve all references and return Definitions |

**Sources:** [src/definitions.rs](), [src/validators/mod.rs:136-139]()

### DefinitionRefValidator

`DefinitionRefValidator` holds a string reference that gets resolved to an actual validator during the finish phase.

```mermaid
graph LR
    BUILD["Build Phase"] --> DEFREF["DefinitionRefValidator<br/>schema_ref: 'Branch'"]
    
    DEFREF --> FINISH["finish() phase"]
    
    FINISH --> RESOLVE["Resolve 'Branch'<br/>in Definitions"]
    
    RESOLVE --> VALIDATOR["Arc<CombinedValidator>"]
    
    VALIDATOR --> RUNTIME["Runtime Validation"]
    RUNTIME --> DELEGATE["Delegate to<br/>Referenced Validator"]
    
    subgraph "Example: Recursive Tree"
        TREE["Branch schema"]
        TREE -->|"references"| SELF["definition_reference_schema('Branch')"]
        SELF -->|"resolves to"| TREE
    end
```

Schema construction:
```python
# Self-referencing schema
core_schema.definitions_schema(
    schema=core_schema.definition_reference_schema(schema_ref='Branch'),
    definitions=[
        core_schema.typed_dict_schema(
            fields={
                'value': core_schema.typed_dict_field(core_schema.int_schema()),
                'left': core_schema.typed_dict_field(
                    core_schema.nullable_schema(
                        core_schema.definition_reference_schema(schema_ref='Branch')
                    )
                ),
                'right': core_schema.typed_dict_field(
                    core_schema.nullable_schema(
                        core_schema.definition_reference_schema(schema_ref='Branch')
                    )
                )
            },
            ref='Branch'
        )
    ]
)
```

**Sources:** [src/validators/definitions.rs](), [tests/benchmarks/test_micro_benchmarks.py:277-320](), [tests/benchmarks/test_micro_benchmarks.py:1099-1116](), [tests/test_schema_functions.py:282-289]()

### Recursion Limits

Recursive validation tracks recursion depth using `RecursionState` to prevent stack overflow. The recursion limit is defined in `pydantic_core._pydantic_core._recursion_limit`.

**Sources:** [src/recursion_guard.rs](), [tests/benchmarks/test_micro_benchmarks.py:281-284](), [tests/benchmarks/test_micro_benchmarks.py:1348]()

## Validator Registration

All logic validators are registered in the `validator_match!` macro and `CombinedValidator` enum:

| Schema Type | Validator Class | Module | Enum Variant |
|-------------|----------------|--------|--------------|
| `union` | `UnionValidator` | `union.rs` | `Union` |
| `tagged-union` | `TaggedUnionValidator` | `union.rs` | `TaggedUnion` |
| `nullable` | `NullableValidator` | `nullable.rs` | `Nullable` |
| `default` | `WithDefaultValidator` | `with_default.rs` | `WithDefault` |
| `chain` | `ChainValidator` | `chain.rs` | `Chain` |
| `lax-or-strict` | `LaxOrStrictValidator` | `lax_or_strict.rs` | `LaxOrStrict` |
| `json-or-python` | `JsonOrPython` | `json_or_python.rs` | `JsonOrPython` |
| `definition-ref` | `DefinitionRefValidator` | `definitions.rs` | `DefinitionRef` |
| `definitions` | `DefinitionsValidatorBuilder` | `definitions.rs` | N/A (wrapper) |

**Sources:** [src/validators/mod.rs:569-664](), [src/validators/mod.rs:745-844]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/errors/types.rs](src/errors/types.rs)
- [src/errors/validation_exception.rs](src/errors/validation_exception.rs)
- [tests/test_errors.py](tests/test_errors.py)

</details>



The error handling system in pydantic-core converts internal Rust validation errors into detailed Python exceptions. This page provides an overview of the error architecture, from Rust `ValError` to Python `ValidationError`, and the main components involved in error creation and reporting.

For detailed information, see:
- **Page 6.1: Error Types** - ErrorType enum (80+ variants), PydanticCustomError, PydanticKnownError
- **Page 6.2: Error Conversion and Reporting** - Rust-to-Python conversion, formatting methods

## Error System Architecture

The error handling system bridges Rust validation logic with Python exception handling. Rust validation failures produce `ValError` enums containing `ValLineError` instances, which are converted to Python `ValidationError` exceptions with `PyLineError` details.

**Rust-to-Python Error Flow**

```mermaid
flowchart LR
    subgraph Rust["Rust Core (src/errors/)"]
        VE[ValError enum]
        VLE[ValLineError struct]
        ET[ErrorType enum]
    end

    subgraph Python["Python Interface (_pydantic_core)"]
        PE[ValidationError]
        PLE[PyLineError]
    end
    
    VE -->|"from_val_error()"| PE
    VLE -->|"from_val_line_error()"| PLE
    ET --> PLE
    
    PE --> Formats["errors() / json() / __str__()"]
```

**Error Component Hierarchy**

```mermaid
graph TD
    ValError["ValError<br/>(Rust enum)"]
    ValError --> LineErrors["LineErrors(Vec&lt;ValLineError&gt;)"]
    ValError --> InternalErr["InternalErr(PyErr)"]
    ValError --> Omit["Omit"]
    ValError --> UseDefault["UseDefault"]
    
    LineErrors --> ValLineError["ValLineError<br/>(Rust struct)"]
    ValLineError --> ErrorType["error_type: ErrorType"]
    ValLineError --> Location["location: Location"]
    ValLineError --> InputValue["input_value: InputValue"]
    
    ValError -.->|"converted to"| ValidationError["ValidationError<br/>(Python exception)"]
    ValidationError --> PyLineErrors["line_errors: Vec&lt;PyLineError&gt;"]
    ValidationError --> Title["title: Py&lt;PyAny&gt;"]
    ValidationError --> InputType["input_type: InputType"]
```

Sources: [src/errors/validation_exception.rs:30-47](), [src/errors/line_error.rs:35-48](), [src/errors/mod.rs:7-13]()

## Core Error Types

### Rust Error Types

| Type | Purpose | File |
|------|---------|------|
| `ValError` | Internal Rust error representation (enum with 4 variants) | [src/errors/mod.rs:7-13]() |
| `ValLineError` | Single validation error with type, location, and input value | [src/errors/line_error.rs:35-48]() |
| `ErrorType` | Enum with 80+ error type variants | [src/errors/types.rs:90-439]() |
| `Location` | Tracks error position in nested structures | [src/errors/location.rs]() |

### Python Error Types

| Type | Purpose | File |
|------|---------|------|
| `ValidationError` | Main Python exception for validation failures | [src/errors/validation_exception.rs:31-407]() |
| `PyLineError` | Python-exposed version of ValLineError | [src/errors/validation_exception.rs:424-573]() |
| `PydanticCustomError` | User-defined custom errors with template messages | [src/errors/value_exception.rs:58-135]() |
| `PydanticKnownError` | Uses predefined ErrorType variants | [src/errors/value_exception.rs:138-189]() |
| `PydanticOmit` | Special signal to skip a value | [src/errors/value_exception.rs:12-35]() |
| `PydanticUseDefault` | Special signal to use default value | [src/errors/value_exception.rs:37-55]() |

Sources: [src/errors/validation_exception.rs:31-47](), [src/errors/value_exception.rs:12-189](), [src/errors/types.rs:90-439]()

## Error Creation and Conversion Flow

**Validation Error Creation**

```mermaid
flowchart TD
    Validate["Validator::validate()"]
    Validate -->|"failure"| CreateET["Create ErrorType variant"]
    CreateET --> CreateVLE["Create ValLineError"]
    CreateVLE --> VLE["ValLineError {<br/>error_type: ErrorType,<br/>location: Location,<br/>input_value: InputValue<br/>}"]
    
    VLE --> SingleOrMulti{"Single or<br/>Multiple Errors?"}
    SingleOrMulti -->|"single"| VE1["ValError::LineErrors(vec![error])"]
    SingleOrMulti -->|"multiple"| VE2["ValError::LineErrors(errors)"]
    
    VE1 --> ReturnErr["Return Err(ValError)"]
    VE2 --> ReturnErr
```

**Rust-to-Python Conversion**

```mermaid
flowchart LR
    ValError["ValError<br/>(Rust)"]
    ValError --> from_val_error["ValidationError::from_val_error()"]
    from_val_error --> Convert["Convert each ValLineError<br/>to PyLineError"]
    Convert --> Create["Create ValidationError<br/>with line_errors, title,<br/>input_type, hide_input"]
    Create --> Bound["Bound::new(py, validation_error)"]
    Bound --> PyErr["PyErr::from_value()"]
    PyErr --> Raise["Raise in Python"]
```

Sources: [src/errors/validation_exception.rs:51-94](), [src/errors/line_error.rs:70-97]()

## ErrorType Enum

The `ErrorType` enum in [src/errors/types.rs:90-439]() defines 80+ predefined error variants. Each variant has:
- A `snake_case` type string (e.g., `"string_too_short"`)
- Message templates for Python and JSON modes
- Optional context fields (e.g., `min_length`, `gt`)

**Error Categories**

| Category | Example Types | Context Fields |
|----------|---------------|----------------|
| **Type Validation** | `IntType`, `StringType`, `ListType`, `DictType` | None |
| **Constraints** | `GreaterThan`, `LessThan`, `MultipleOf` | `gt`, `lt`, `multiple_of` (Number) |
| **Length Constraints** | `StringTooShort`, `TooLong`, `BytesTooLong` | `min_length`, `max_length` (usize) |
| **Structural** | `Missing`, `ExtraForbidden`, `FrozenField` | None |
| **Parsing** | `DatetimeParsing`, `IntParsing`, `UrlParsing` | `error` (String) |
| **Model/Dataclass** | `ModelType`, `DataclassType` | `class_name` (String) |
| **Custom/Python** | `ValueError`, `AssertionError`, `CustomError` | `error` (Py<PyAny>) or custom |

**Error Type Construction**

The `error_types!` macro at [src/errors/types.rs:82-152]() generates:
- The `ErrorType` enum with all variants
- `ErrorType::new()` constructor that validates context fields
- `ErrorTypeDefaults` constants for errors without required context

Sources: [src/errors/types.rs:82-439](), [src/errors/types.rs:473-744]()

## ValidationError Methods

The `ValidationError` class provides multiple output formats:

### Methods

| Method | Returns | Purpose |
|--------|---------|---------|
| `errors(include_url=True, include_context=True, include_input=True)` | `List[Dict]` | Python list of error dicts |
| `json(indent=None, include_url=True, include_context=True, include_input=True)` | `str` | JSON string representation |
| `__str__()` / `__repr__()` | `str` | Human-readable error summary |
| `error_count()` | `int` | Number of errors |
| `title` | `Any` | Title passed during creation |

### Output Example

Given a validation failure:

**String format** (`__str__()`):
```
1 validation error for int
  Input should be a valid integer [type=int_type, input_value='abc', input_type=str]
    For further information visit https://errors.pydantic.dev/2.10/v/int_type
```

**Dict format** (`.errors()`):
```python
[{
    'type': 'int_type',
    'loc': (),
    'msg': 'Input should be a valid integer',
    'input': 'abc',
    'url': 'https://errors.pydantic.dev/2.10/v/int_type'
}]
```

**JSON format** (`.json()`):
```json
[{
  "type": "int_type",
  "loc": [],
  "msg": "Input should be a valid integer",
  "input": "abc",
  "url": "https://errors.pydantic.dev/2.10/v/int_type"
}]
```

Sources: [src/errors/validation_exception.rs:296-384](), [src/errors/validation_exception.rs:386-407](), [tests/test_errors.py:783-815]()

## Error Location Tracking

Error locations provide a path from the root to where the error occurred in nested structures. Locations are represented by tuples of `LocItem` variants.

**Location Components**

| LocItem Variant | Example | Description |
|-----------------|---------|-------------|
| `S(String)` | `"field_name"` | String key (dict/object field) |
| `I(usize)` | `0`, `42` | Integer index (list/tuple) |

**Location Examples**

```python
# Simple field error
loc = ("username",)  # Error in 'username' field

# Nested dict error
loc = ("users", "admin", "email")  # users['admin']['email']

# List index error
loc = ("items", 0, "price")  # items[0]['price']

# Complex nested structure
loc = ("data", "nested", 1, "values", 3)  # data['nested'][1]['values'][3]
```

**Internal Representation**

Locations are stored in **reverse order** internally in `ValLineError` for efficient construction during validation. The `with_outer_location()` method prepends new location items as validation unwinds.

Sources: [src/errors/location.rs](), [src/errors/line_error.rs:46-47](), [src/errors/validation_exception.rs:62-70]()


## Special Control Flow Signals

Two special error types control validation flow without producing error output:

| Signal | Purpose | ValError Variant |
|--------|---------|------------------|
| `PydanticOmit` | Skip this value (e.g., in list validation) | `ValError::Omit` |
| `PydanticUseDefault` | Use the field's default value | `ValError::UseDefault` |

These are raised as Python exceptions but handled internally by validators. They are converted to `ValError::Omit` and `ValError::UseDefault` respectively, which validators interpret as control flow rather than validation errors.

**Usage Example**
```python
from pydantic_core import PydanticOmit

# In a list validator function
def filter_even(value):
    if value % 2 == 0:
        raise PydanticOmit  # Skip even numbers
    return value

# Result: [1, 2, 3, 4] -> [1, 3]
```

Sources: [src/errors/value_exception.rs:12-55](), [src/errors/validation_exception.rs:91-93](), [tests/test_errors.py:461-469]()

## Configuration Options

### Error URL Generation

Error messages include documentation URLs by default:
```
https://errors.pydantic.dev/{version}/v/{error_type}
```

**Control via Environment Variable:**
- `PYDANTIC_ERRORS_INCLUDE_URL=0` or `false` → disable URLs
- `PYDANTIC_ERRORS_INCLUDE_URL=1` or `true` → enable URLs (default)

The legacy `PYDANTIC_ERRORS_OMIT_URL` is deprecated but still supported with inverted logic.

**Control per Method Call:**
```python
error.errors(include_url=False)  # Exclude URLs
error.json(include_url=False)    # Exclude URLs
```

Sources: [src/errors/validation_exception.rs:199-245](), [tests/test_errors.py:1129-1174]()

### Hide Input Values

Input values can be hidden from error messages:

```python
# During ValidationError creation
ValidationError.from_exception_data(
    'Model',
    line_errors,
    hide_input=True  # Don't show input values in __str__()
)

# When calling error methods
error.errors(include_input=False)  # Exclude from dict output
error.json(include_input=False)    # Exclude from JSON output
```

Sources: [src/errors/validation_exception.rs:38-39](), [tests/test_errors.py:956-967](), [tests/test_errors.py:1097-1113]()

## Python Exception Cause Tracking

pydantic-core can preserve the original exception cause when a validation error occurs, which is useful for debugging:

```python
# With validation_error_cause=True in config
try:
    # Validation fails with ValueError raised inside a validator
    ...
except ValidationError as e:
    # e.__cause__ contains the original ValueError
    print(e.__cause__)
```

This feature can be enabled with the `validation_error_cause=True` configuration option and behaves differently depending on the Python version:
- Python 3.11+: Uses native exception groups
- Python <3.11: Uses the `exceptiongroup` backport package

Sources: [src/errors/validation_exception.rs:116-198](), [tests/test_errors.py:541-667]()

## Schema Errors

In addition to validation errors, pydantic-core also handles schema errors that occur when the schema itself is invalid:

```python
try:
    # Invalid schema definition
    SchemaValidator(invalid_schema)
except SchemaError as e:
    print(e)  # Prints schema error details
```

Schema errors extend from `PyException` and provide similar functionality to validation errors, but they're raised during schema creation rather than validation.

Sources: [src/build_tools.rs:55-156]()

---

# Page: Error Types

# Error Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/errors/types.rs](src/errors/types.rs)
- [src/errors/validation_exception.rs](src/errors/validation_exception.rs)
- [tests/test_errors.py](tests/test_errors.py)

</details>



This page documents the `ErrorType` enum and its 80+ variants, the `PydanticCustomError` and `PydanticKnownError` classes for raising errors, and the error context system used for rendering error messages.

## Overview

The error type system in pydantic-core provides a comprehensive set of validation error types that cover all validation scenarios. Each error type has an associated message template that can be rendered with context values to produce human-readable error messages. The system supports both Python and JSON input modes with different message templates where appropriate.

**ErrorType Enum Architecture**

```mermaid
graph TB
    subgraph "ErrorType Definition"
        error_types_macro["error_types! macro"]
        ErrorType["ErrorType enum<br/>(90+ variants)"]
        ERROR_TYPE_LOOKUP["ERROR_TYPE_LOOKUP<br/>HashMap&lt;String, ErrorType&gt;"]
    end
    
    subgraph "Error Context"
        Context["Context Fields<br/>(per variant)"]
        Number["Number enum<br/>Int/BigInt/Float/String"]
        context_dict["Option&lt;Py&lt;PyDict&gt;&gt;"]
    end
    
    subgraph "Message Rendering"
        message_template_python["message_template_python()"]
        message_template_json["message_template_json()"]
        render_message["render_message(py, input_type)"]
        py_dict["py_dict(py)"]
    end
    
    subgraph "Python-Exposed Classes"
        PydanticCustomError["PydanticCustomError<br/>Custom error type + message"]
        PydanticKnownError["PydanticKnownError<br/>Standard error + context"]
    end
    
    error_types_macro --> ErrorType
    ErrorType --> ERROR_TYPE_LOOKUP
    ErrorType --> Context
    Context --> Number
    Context --> context_dict
    
    ErrorType --> message_template_python
    ErrorType --> message_template_json
    ErrorType --> render_message
    ErrorType --> py_dict
    
    PydanticKnownError --> ErrorType
    PydanticCustomError --> ErrorType
```

Sources: [src/errors/types.rs:82-152](), [src/errors/types.rs:473-625](), [src/errors/value_exception.rs:57-189]()

## ErrorType Enum

The `ErrorType` enum defines all standard validation error types in pydantic-core. It is generated by the `error_types!` macro which creates an enum with 80+ variants, each containing optional context fields and an optional custom context dictionary.

**ErrorType Structure**

```mermaid
classDiagram
    class ErrorType {
        <<enum>>
        +NoSuchAttribute { attribute: String, context: Option~Py~PyDict~~ }
        +JsonInvalid { error: String, context: Option~Py~PyDict~~ }
        +Missing { context: Option~Py~PyDict~~ }
        +StringType { context: Option~Py~PyDict~~ }
        +IntType { context: Option~Py~PyDict~~ }
        +GreaterThan { gt: Number, context: Option~Py~PyDict~~ }
        +StringTooShort { min_length: usize, context: Option~Py~PyDict~~ }
        +CustomError { error_type: String, message_template: String, context: Option~Py~PyDict~~ }
        +"... 80+ more variants"
        +new(py, value, context) ErrorType
        +type_string() String
        +message_template_python() &str
        +message_template_json() &str
        +render_message(py, input_type) String
        +py_dict(py) Option~Py~PyDict~~
    }
    
    class Number {
        <<enum>>
        +Int(i64)
        +BigInt(BigInt)
        +Float(f64)
        +String(String)
    }
    
    ErrorType --> Number
```

Each `ErrorType` variant has:
- **Typed context fields**: Specific fields like `gt`, `min_length`, `class_name` that are required for the error message
- **Optional context dictionary**: Additional custom context that can be provided by users

Sources: [src/errors/types.rs:90-152](), [src/errors/types.rs:768-825]()

## Error Type Categories

The 80+ error types are organized into logical categories:

| Category | Error Types | Description |
|----------|-------------|-------------|
| **Assignment** | `NoSuchAttribute` | Attribute access errors |
| **JSON** | `JsonInvalid`, `JsonType`, `NeedsPythonObject` | JSON parsing and type errors |
| **Recursion** | `RecursionLoop` | Cyclic reference detection |
| **Model/Dict** | `Missing`, `FrozenField`, `FrozenInstance`, `ExtraForbidden`, `InvalidKey`, `GetAttributeError`, `ModelType`, `ModelAttributesType`, `DataclassType`, `DataclassExactType` | Field and model errors |
| **Comparison** | `GreaterThan`, `GreaterThanEqual`, `LessThan`, `LessThanEqual`, `MultipleOf`, `FiniteNumber` | Numeric constraint errors |
| **Length** | `TooShort`, `TooLong`, `StringTooShort`, `StringTooLong`, `BytesTooShort`, `BytesTooLong`, `UrlTooLong` | Length constraint errors |
| **String** | `StringType`, `StringSubType`, `StringUnicode`, `StringPatternMismatch` | String validation errors |
| **Collections** | `IterableType`, `IterationError`, `DictType`, `MappingType`, `ListType`, `TupleType`, `SetType`, `SetItemNotHashable`, `FrozenSetType` | Collection type errors |
| **Bool** | `BoolType`, `BoolParsing` | Boolean validation errors |
| **Int** | `IntType`, `IntParsing`, `IntParsingSize`, `IntFromFloat` | Integer validation errors |
| **Float** | `FloatType`, `FloatParsing` | Float validation errors |
| **Bytes** | `BytesType`, `BytesInvalidEncoding` | Bytes validation errors |
| **Date/Time** | `DateType`, `DateParsing`, `DateFromDatetimeParsing`, `DateFromDatetimeInexact`, `DatePast`, `DateFuture`, `TimeType`, `TimeParsing`, `DatetimeType`, `DatetimeParsing`, `DatetimeObjectInvalid`, `DatetimeFromDateParsing`, `DatetimePast`, `DatetimeFuture`, `TimeDeltaType`, `TimeDeltaParsing` | Temporal type errors |
| **Timezone** | `TimezoneNaive`, `TimezoneAware`, `TimezoneOffset` | Timezone validation errors |
| **Type Checks** | `IsInstanceOf`, `IsSubclassOf`, `CallableType` | Type introspection errors |
| **Union** | `UnionTagInvalid`, `UnionTagNotFound` | Union validation errors |
| **Arguments** | `ArgumentsType`, `MissingArgument`, `UnexpectedKeywordArgument`, `MissingKeywordOnlyArgument`, `UnexpectedPositionalArgument`, `MissingPositionalOnlyArgument`, `MultipleArgumentValues` | Function argument errors |
| **URL** | `UrlType`, `UrlParsing`, `UrlSyntaxViolation`, `UrlScheme` | URL validation errors |
| **UUID** | `UuidType`, `UuidParsing`, `UuidVersion` | UUID validation errors |
| **Decimal** | `DecimalType`, `DecimalParsing`, `DecimalMaxDigits`, `DecimalMaxPlaces`, `DecimalWholeDigits` | Decimal validation errors |
| **Complex** | `ComplexType`, `ComplexStrParsing` | Complex number errors |
| **Literals** | `LiteralError`, `Enum`, `MissingSentinelError` | Literal value errors |
| **Python Exceptions** | `ValueError`, `AssertionError` | Wrapped Python exceptions |
| **Custom** | `CustomError`, `DefaultFactoryNotCalled` | Custom and special errors |

Sources: [src/errors/types.rs:158-439](), [tests/test_errors.py:256-420]()

## Error Context System

Each error type has typed context fields that provide specific information about the validation failure. The context system supports multiple data types and enables precise error message rendering.

**Number Type for Numeric Context**

```mermaid
graph LR
    Number["Number enum"] --> Int["Int(i64)"]
    Number --> BigInt["BigInt(BigInt)"]
    Number --> Float["Float(f64)"]
    Number --> String["String(String)"]
    
    GreaterThan["GreaterThan { gt: Number }"] --> Number
    LessThan["LessThan { lt: Number }"] --> Number
    MultipleOf["MultipleOf { multiple_of: Number }"] --> Number
```

The `Number` enum allows numeric constraints to be represented as integers, big integers, floats, or string representations (e.g., for dates like "2020-01-01").

Sources: [src/errors/types.rs:768-825]()

### Context Field Extraction

When creating an `ErrorType` from a string and context dictionary, the `field_from_context` function extracts and validates context fields:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant new as "ErrorType::new()"
    participant field_from_context as "field_from_context()"
    participant PyDict as "Python Context Dict"
    
    User->>new: "greater_than", {"gt": 42}
    new->>field_from_context: context, "gt", "GreaterThan"
    field_from_context->>PyDict: get_item("gt")
    PyDict-->>field_from_context: 42
    field_from_context->>field_from_context: extract::<Number>()
    field_from_context-->>new: Number::Int(42)
    new-->>User: GreaterThan { gt: Number::Int(42), context }
```

The function validates that:
1. The required field exists in the context
2. The field value can be extracted to the expected type
3. Returns a type error if validation fails

Sources: [src/errors/types.rs:45-68](), [src/errors/types.rs:100-139]()

### Context in Error Messages

Context fields are used in two ways:

1. **Direct substitution in message templates**: Fields like `{gt}`, `{min_length}`, `{class_name}` are replaced with their values
2. **Returned as context dictionary**: All context (typed fields + custom context) is available via `py_dict()` method

Sources: [src/errors/types.rs:633-765]()

## PydanticCustomError

`PydanticCustomError` allows users to create custom error types with arbitrary error codes and message templates. This is the primary way to raise custom validation errors from Python validators.

**PydanticCustomError Structure**

```mermaid
classDiagram
    class PydanticCustomError {
        -String error_type
        -String message_template
        -Option~Py~PyDict~~ context
        +__new__(error_type, message_template, context) Self
        +error_type() &str
        +message_template() &str
        +context(py) Option~Py~PyDict~~
        +message() String
        +__str__() String
        +__repr__() String
        +into_val_error(input) ValError
    }
    
    class ErrorType {
        +CustomError variant
    }
    
    PydanticCustomError -.creates.-> ErrorType
```

**Usage Example from Tests:**

```python
# Create custom error with message template and context
e = PydanticCustomError(
    'my_error',
    'this is a custom error {missed} {foo} {bar} {spam}',
    {'foo': 'X', 'bar': 42, 'spam': []}
)

# Message rendering replaces placeholders
assert e.message() == 'this is a custom error {missed} X 42 []'
assert e.type == 'my_error'
assert e.context == {'foo': 'X', 'bar': 42, 'spam': []}
```

**Key Features:**
- Arbitrary `error_type` string
- Message template with `{placeholder}` syntax
- Optional context dictionary for placeholder values
- Missing placeholders remain as `{name}` in rendered message
- Can convert to `ValError` for use in validators

Sources: [src/errors/value_exception.rs:57-136](), [tests/test_errors.py:28-84]()

## PydanticKnownError

`PydanticKnownError` allows users to raise standard pydantic error types with custom context. This is useful when you want to raise a standard error type (like `greater_than`) from a custom validator.

**PydanticKnownError Structure**

```mermaid
classDiagram
    class PydanticKnownError {
        -ErrorType error_type
        +__new__(error_type_str, context) Self
        +error_type() &str
        +context() Option~Py~PyDict~~
        +message() String
        +__str__() String
        +__repr__() String
        +into_val_error(input) ValError
    }
    
    class ErrorType {
        +80+ standard variants
    }
    
    PydanticKnownError --> ErrorType
```

**Usage Example from Tests:**

```python
# Raise standard error type with context
e = PydanticKnownError('json_invalid', {'error': 'Test'})
assert e.message() == 'Invalid JSON: Test'
assert e.type == 'json_invalid'
assert e.context == {'error': 'Test'}

# Can omit context for errors that don't require it
e = PydanticKnownError('finite_number')
assert e.message() == 'Input should be a finite number'
```

**Key Features:**
- Must use a valid standard error type string (validated via `ERROR_TYPE_LOOKUP`)
- Automatically uses the standard message template for the error type
- Context must contain required fields for the error type (e.g., `gt` for `greater_than`)
- Context is validated when creating the error
- Can convert to `ValError` for use in validators

Sources: [src/errors/value_exception.rs:138-189](), [tests/test_errors.py:151-218]()

## Error Flow

The following diagram illustrates how errors flow through the pydantic-core system during validation:

```mermaid
flowchart TD
    subgraph "Validation Process"
        ValidatorStart["Validator Start"]
        ValidatorLogic["Validation Logic"]
        ErrorCheck{"Error?"}
    end
    
    subgraph "Error Creation"
        CreateValError["Create ValError"]
        CreateLineErrors["Create ValLineError(s)"]
        SetErrorType["Set ErrorType"]
        SetLocation["Set Location"]
    end
    
    subgraph "Error Conversion"
        ConvertToPyError["Convert to PyLineError"]
        CreateValidationError["Create ValidationError"]
        RaiseException["Raise Exception"]
    end
    
    ValidatorStart --> ValidatorLogic
    ValidatorLogic --> ErrorCheck
    ErrorCheck -->|"No"| ValidatorSuccess["Return Valid Value"]
    ErrorCheck -->|"Yes"| CreateValError
    
    CreateValError --> CreateLineErrors
    CreateLineErrors --> SetErrorType
    SetErrorType --> SetLocation
    
    SetLocation --> ConvertToPyError
    ConvertToPyError --> CreateValidationError
    CreateValidationError --> RaiseException
```

Sources: [src/errors/validation_exception.rs:50-93](), [src/errors/line_error.rs:72-98]()

## Error Type Examples

Below is a table of common error types and their usage:

| Error Type | Description | Example Context |
|------------|-------------|-----------------|
| `string_type` | Input should be a string | When a non-string value is provided for a string field |
| `int_type` | Input should be an integer | When a non-integer value is provided for an integer field |
| `float_type` | Input should be a float | When a non-float value is provided for a float field |
| `bool_type` | Input should be a boolean | When a non-boolean value is provided for a boolean field |
| `missing` | Field is required but missing | When a required field is not provided |
| `string_too_short` | String is shorter than required | When a string is shorter than the minimum length |
| `string_too_long` | String is longer than allowed | When a string is longer than the maximum length |
| `less_than` | Value is less than minimum | When a number is below the minimum value |
| `greater_than` | Value is greater than maximum | When a number is above the maximum value |
| `json_invalid` | Invalid JSON | When the JSON input cannot be parsed |
| `json_type` | Wrong JSON type | When JSON type doesn't match the expected type |
| `extra_forbidden` | Extra fields not allowed | When extra fields are provided but forbidden |

Sources: [tests/validators/test_typed_dict.py:71-74](), [tests/validators/test_typed_dict.py:179-181](), [tests/validators/test_typed_dict.py:255-257](), [tests/validators/test_typed_dict.py:309-311](), [tests/validators/test_typed_dict.py:331-333]()

## Creating Custom Errors

Custom errors can be created using the `PydanticCustomError` class. This allows for highly specific error messages with context.

Example format:
```
PydanticCustomError("custom_error_type", "Error message with {placeholder}", {"placeholder": "value"})
```

The message template supports placeholders that get replaced with values from the context dictionary.

Sources: [src/errors/value_exception.rs:57-136]()

## Error Handling in Practice

When handling errors in applications using pydantic-core, you'll typically:

1. Catch `ValidationError` exceptions
2. Access detailed error information through the `errors()` method
3. Either present these errors to users or handle them programmatically

The `errors()` method returns a list of dictionaries, each containing:
- `type`: The error type identifier
- `loc`: The location of the error (field path)
- `msg`: The human-readable error message
- `input`: The input value that caused the error (if included)
- `ctx`: Additional context for the error (if included)
- `url`: URL to documentation for the error type (if included)

Sources: [src/errors/validation_exception.rs:298-332](), [src/errors/validation_exception.rs:492-523]()

## Special Error Handling Features

Pydantic-core provides several special features in its error handling system:

1. **Error URLs**: Error messages can include links to documentation
2. **Error Causes**: For Python 3.11+, errors can be linked to their causes
3. **Error Hiding**: Input values can be hidden from error messages for security
4. **JSON Serialization**: Errors can be serialized to JSON for APIs
5. **Localization**: Error locations can be shown using field names or aliases

Sources: [src/errors/validation_exception.rs:116-198](), [src/errors/validation_exception.rs:334-382]()

---

# Page: Error Conversion and Reporting

# Error Conversion and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/errors/types.rs](src/errors/types.rs)
- [src/errors/validation_exception.rs](src/errors/validation_exception.rs)
- [tests/test_errors.py](tests/test_errors.py)

</details>



This document explains how validation errors are converted from Rust's internal representation to Python exceptions and formatted for user consumption. For information about the error types themselves and their context, see [Error Types](#6.1).

The error conversion and reporting system transforms internal Rust errors (`ValError`) into Python `ValidationError` exceptions with multiple presentation formats (dictionaries, JSON, human-readable strings) and optional exception chaining for debugging.

## Error Conversion Pipeline

The primary conversion happens in the `from_val_error` function, which transforms Rust errors into Python exceptions:

```mermaid
graph TB
    subgraph "Rust Error Space"
        VALERROR["ValError Enum"]
        LINEERRORS["LineErrors(Vec&lt;ValLineError&gt;)"]
        INTERNALERR["InternalErr(PyErr)"]
        OMIT["Omit"]
        USEDEFAULT["UseDefault"]
        
        VALERROR --> LINEERRORS
        VALERROR --> INTERNALERR
        VALERROR --> OMIT
        VALERROR --> USEDEFAULT
    end
    
    subgraph "Conversion Layer"
        FROM_VAL["from_val_error()"]
        CONVERT["PyLineError::from_val_line_error()"]
        
        FROM_VAL --> CONVERT
    end
    
    subgraph "Python Error Space"
        PYLINEERROR["PyLineError"]
        VALERR["ValidationError"]
        PYERR["PyErr"]
        
        CONVERT --> PYLINEERROR
        PYLINEERROR --> VALERR
    end
    
    LINEERRORS --> FROM_VAL
    INTERNALERR --> PYERR
    OMIT --> PYERR
    USEDEFAULT --> PYERR
    
    FROM_VAL --> VALERR
```

Sources: [src/errors/validation_exception.rs:51-94]()

### Conversion Function

The `ValidationError::from_val_error` function handles four cases:

| ValError Variant | Handling | Result |
|-----------------|----------|--------|
| `LineErrors(Vec<ValLineError>)` | Converts each `ValLineError` to `PyLineError`, creates `ValidationError` | Python exception with detailed errors |
| `InternalErr(PyErr)` | Returns wrapped Python error directly | Original Python exception |
| `Omit` | Generates schema error | `PydanticSchemaError` about uncaught Omit |
| `UseDefault` | Generates schema error | `PydanticSchemaError` about uncaught UseDefault |

The conversion process also applies outer location context when provided, prepending location information to each error:

```mermaid
graph LR
    VALLINEERROR["ValLineError<br/>{error_type, location, input_value}"]
    OUTER["outer_location"]
    WITHOUTER["with_outer_location()"]
    PYLINEERROR["PyLineError::from_val_line_error()"]
    RESULT["PyLineError<br/>{error_type, location, input_value}"]
    
    VALLINEERROR --> WITHOUTER
    OUTER --> WITHOUTER
    WITHOUTER --> PYLINEERROR
    PYLINEERROR --> RESULT
```

Sources: [src/errors/validation_exception.rs:51-94](), [src/errors/validation_exception.rs:62-71]()

## PyLineError Structure

`PyLineError` is the Python-exposed version of `ValLineError`, containing all information about a single validation error:

```mermaid
graph TB
    subgraph "PyLineError Fields"
        ERRORTYPE["error_type: ErrorType<br/>The specific error variant"]
        LOCATION["location: Location<br/>Path to the error"]
        INPUTVALUE["input_value: Py&lt;PyAny&gt;<br/>The invalid input"]
    end
    
    subgraph "ErrorType Structure"
        TYPEENUM["ErrorType Enum<br/>80+ variants"]
        CONTEXT["context: Option&lt;Py&lt;PyDict&gt;&gt;<br/>Additional error data"]
        TYPEENUM --> CONTEXT
    end
    
    subgraph "Location Structure"
        LOC["Location Enum"]
        EMPTY["Empty - root level"]
        LIST["List of LocItem"]
        LOC --> EMPTY
        LOC --> LIST
    end
    
    ERRORTYPE --> TYPEENUM
    LOCATION --> LOC
```

Sources: [src/errors/validation_exception.rs:423-431]()

### Conversion from ValLineError

The `PyLineError::from_val_line_error` function converts the Rust representation to Python:

- `error_type`: Copied directly (already an `ErrorType` enum)
- `location`: Copied directly (already a `Location`)
- `input_value`: Converted via `into_pyobject()` to create a Python object

Sources: [src/errors/validation_exception.rs:482-488]()

### Reverse Conversion

`PyLineError` can also be constructed from Python dictionaries for wrap functions that need to re-raise errors:

```mermaid
graph LR
    PYDICT["Python Dict<br/>{type, loc, input, ctx}"]
    TRYFER["TryFrom&lt;&amp;Bound&lt;PyAny&gt;&gt;"]
    PARSE["Parse type and context"]
    ERRORTYPE["ErrorType::new()"]
    LOCATION["Location::try_from()"]
    PYLINEERROR["PyLineError"]
    
    PYDICT --> TRYFER
    TRYFER --> PARSE
    PARSE --> ERRORTYPE
    PARSE --> LOCATION
    ERRORTYPE --> PYLINEERROR
    LOCATION --> PYLINEERROR
```

Sources: [src/errors/validation_exception.rs:444-479]()

## ValidationError Structure

`ValidationError` is the Python exception class that holds multiple `PyLineError` instances:

| Field | Type | Purpose |
|-------|------|---------|
| `line_errors` | `Vec<PyLineError>` | Individual validation errors |
| `title` | `Py<PyAny>` | Model/schema name |
| `input_type` | `InputType` | Python, JSON, or Strings |
| `hide_input` | `bool` | Whether to omit input in messages |

Sources: [src/errors/validation_exception.rs:31-39]()

## Error Formatting Methods

`ValidationError` provides three methods to format errors for different use cases:

```mermaid
graph TB
    VALERR["ValidationError"]
    
    ERRORS[".errors()"]
    JSON[".json()"]
    STR[".__str__() / .__repr__()"]
    
    ERRORS_OUT["List[Dict]<br/>Python dictionaries"]
    JSON_OUT["str<br/>JSON string"]
    STR_OUT["str<br/>Human-readable"]
    
    VALERR --> ERRORS
    VALERR --> JSON
    VALERR --> STR
    
    ERRORS --> ERRORS_OUT
    JSON --> JSON_OUT
    STR --> STR_OUT
    
    subgraph "Dictionary Fields"
        TYPE["type: str"]
        LOC["loc: tuple"]
        MSG["msg: str"]
        INPUT["input: Any"]
        CTX["ctx: dict (optional)"]
        URL["url: str (optional)"]
    end
    
    ERRORS_OUT --> TYPE
    ERRORS_OUT --> LOC
    ERRORS_OUT --> MSG
    ERRORS_OUT --> INPUT
    ERRORS_OUT --> CTX
    ERRORS_OUT --> URL
```

Sources: [src/errors/validation_exception.rs:254-407]()

### .errors() Method

Returns a list of Python dictionaries, one per error:

**Signature**: `.errors(*, include_url=True, include_context=True, include_input=True)`

**Implementation**: [src/errors/validation_exception.rs:296-330]()

The method iterates through `line_errors` and calls `PyLineError.as_dict()` to create each dictionary:

```mermaid
graph LR
    PYLINEERROR["PyLineError"]
    ASDICT["as_dict()"]
    DICT["PyDict"]
    
    SETTYPE["set_item('type', error_type.type_string())"]
    SETLOC["set_item('loc', &location)"]
    SETMSG["set_item('msg', render_message())"]
    SETINPUT["set_item('input', &input_value)"]
    SETCTX["set_item('ctx', context)"]
    SETURL["set_item('url', url_prefix + type)"]
    
    PYLINEERROR --> ASDICT
    ASDICT --> DICT
    DICT --> SETTYPE
    DICT --> SETLOC
    DICT --> SETMSG
    DICT --> SETINPUT
    DICT --> SETCTX
    DICT --> SETURL
```

Sources: [src/errors/validation_exception.rs:494-525]()

### .json() Method

Serializes errors to JSON using the `serde` serialization framework:

**Signature**: `.json(*, indent=None, include_url=True, include_context=True, include_input=True)`

**Implementation**: [src/errors/validation_exception.rs:332-384]()

The method uses custom `Serialize` implementations:

```mermaid
graph TB
    JSON_METHOD[".json()"]
    SER_STATE["SerializationState"]
    VER_SER["ValidationErrorSerializer"]
    LINE_SER["PyLineErrorSerializer"]
    
    SER_JSON["serde_json serializer"]
    BYTES["Vec&lt;u8&gt; bytes"]
    STR["PyString"]
    
    JSON_METHOD --> SER_STATE
    JSON_METHOD --> VER_SER
    VER_SER --> LINE_SER
    VER_SER --> SER_JSON
    LINE_SER --> SER_JSON
    SER_JSON --> BYTES
    BYTES --> STR
    
    subgraph "Serialization Features"
        INFER["infer_serialize for input"]
        ISO["ISO8601 date format"]
        UTF8["UTF-8 encoding"]
        CONST["Constants mode"]
    end
    
    LINE_SER --> INFER
```

Sources: [src/errors/validation_exception.rs:586-666]()

### .__str__() / .__repr__() Methods

Provides human-readable error messages for display:

**Format**:
```
{count} validation error{s} for {title}
{location}
  {message} [type={error_type}, input_value={input}, input_type={type}]
    For further information visit {url}
```

**Implementation**: [src/errors/validation_exception.rs:386-392](), [src/errors/validation_exception.rs:96-107]()

The `pretty_py_line_errors` function formats individual errors:

```mermaid
graph LR
    PYLINEERROR["PyLineError"]
    PRETTY["pretty()"]
    LOCATION["Format location"]
    MESSAGE["Format message"]
    INPUTREPR["safe_repr(input)"]
    TRUNCATE["write_truncated_to_limited_bytes()"]
    OUTPUT["Formatted string"]
    
    PYLINEERROR --> PRETTY
    PRETTY --> LOCATION
    PRETTY --> MESSAGE
    PRETTY --> INPUTREPR
    INPUTREPR --> TRUNCATE
    LOCATION --> OUTPUT
    MESSAGE --> OUTPUT
    TRUNCATE --> OUTPUT
```

Sources: [src/errors/validation_exception.rs:527-572](), [src/errors/validation_exception.rs:409-421]()

### Format Option Comparison

| Option | .errors() | .json() | .__str__() |
|--------|-----------|---------|-----------|
| `include_url` | ✓ | ✓ | Uses `include_url_env()` |
| `include_context` | ✓ | ✓ | Always included |
| `include_input` | ✓ | ✓ | Uses `hide_input` field |
| `indent` | N/A | ✓ | Fixed format |

## Exception Chaining

When `validation_error_cause=True` in `CoreConfig`, Python exceptions raised in validators are attached to the `ValidationError` as a cause:

```mermaid
graph TB
    VALERROR["ValidationError"]
    CAUSE["__cause__"]
    GROUP["ExceptionGroup<br/>(3.11+) or<br/>backport"]
    
    USERERR1["ValueError"]
    USERERR2["AssertionError"]
    NOTES["__notes__<br/>Location context"]
    
    VALERROR --> CAUSE
    CAUSE --> GROUP
    GROUP --> USERERR1
    GROUP --> USERERR2
    USERERR1 --> NOTES
    USERERR2 --> NOTES
    
    subgraph "Pre-3.11 Fallback"
        BACKPORT["exceptiongroup backport"]
        USERWARNING["UserWarning wrapper"]
    end
```

Sources: [src/errors/validation_exception.rs:117-196]()

### Implementation Details

The `maybe_add_cause` method processes `ValueError` and `AssertionError` from validation errors:

1. **Extract Python exceptions**: Scans `line_errors` for `ErrorType::ValueError` and `ErrorType::AssertionError` with non-None error context
2. **Add location notes**: Attaches location information as notes (Python 3.11+) or wraps in `UserWarning` (pre-3.11)
3. **Create ExceptionGroup**: Bundles all user exceptions into a group with title "Pydantic User Code Exceptions"
4. **Set as cause**: Uses `PyException_SetCause` FFI to attach the group to the `ValidationError`

Sources: [src/errors/validation_exception.rs:117-196]()

### Python Version Compatibility

| Python Version | Exception Group | Notes |
|---------------|----------------|-------|
| 3.11+ | Native `BaseExceptionGroup` | Uses `.add_note()` method |
| < 3.11 | `exceptiongroup` backport | Wraps in `UserWarning` |

When the backport is unavailable and `validation_error_cause=True`, an `ImportError` is raised:

Sources: [src/errors/validation_exception.rs:175-184]()

## URL Configuration

Error URLs point to https://errors.pydantic.dev/{version}/v/{error_type} for documentation. URL inclusion is controlled by environment variables:

```mermaid
graph TB
    CHECK["Check URL inclusion"]
    
    LEGACY["PYDANTIC_ERRORS_OMIT_URL"]
    MODERN["PYDANTIC_ERRORS_INCLUDE_URL"]
    
    CHECK --> LEGACY
    CHECK --> MODERN
    
    LEGACY_WARN["Emit deprecation warning"]
    LEGACY_LOGIC["URL included if var is empty"]
    
    MODERN_LOGIC["URL included if '1' or 'true'"]
    DEFAULT["Default: Include URLs"]
    
    LEGACY --> LEGACY_WARN
    LEGACY --> LEGACY_LOGIC
    
    MODERN --> MODERN_LOGIC
    MODERN --> DEFAULT
    
    CACHE["PyOnceLock&lt;bool&gt; cache"]
    
    LEGACY_LOGIC --> CACHE
    MODERN_LOGIC --> CACHE
    DEFAULT --> CACHE
```

Sources: [src/errors/validation_exception.rs:199-245]()

### Environment Variable Logic

The `include_url_env` function implements this logic:

1. Check `PYDANTIC_ERRORS_OMIT_URL` (legacy):
   - If exists but empty → include URLs
   - If exists and non-empty → omit URLs
   - Emits deprecation warning
2. Check `PYDANTIC_ERRORS_INCLUDE_URL`:
   - If "1" or "true" → include URLs
   - Otherwise → omit URLs
3. Default if neither set → include URLs

The result is cached in `URL_ENV_VAR: PyOnceLock<bool>` for performance.

Sources: [src/errors/validation_exception.rs:199-226]()

### URL Formatting

The URL is constructed from the Pydantic version:

```mermaid
graph LR
    VERSION["get_pydantic_version()"]
    PARSE["Split on '.'"]
    MAJOR_MINOR["Take first 2 parts"]
    FORMAT["Format URL"]
    CACHE["PyOnceLock&lt;String&gt;"]
    
    VERSION --> PARSE
    PARSE --> MAJOR_MINOR
    MAJOR_MINOR --> FORMAT
    FORMAT --> CACHE
    
    FALLBACK["'latest' if no version"]
    VERSION -.-> FALLBACK
    FALLBACK --> FORMAT
```

Format: `https://errors.pydantic.dev/{major}.{minor}/v/`

Sources: [src/errors/validation_exception.rs:228-245]()

## Pickle Support

`ValidationError` can be pickled and unpickled for serialization:

The `__reduce__` method returns the `from_exception_data` classmethod and the error data:

```mermaid
graph LR
    VALERR["ValidationError instance"]
    REDUCE["__reduce__()"]
    CALLABLE["from_exception_data classmethod"]
    ARGS["(title, errors(), input_type, hide_input)"]
    TUPLE["(callable, args) tuple"]
    
    VALERR --> REDUCE
    REDUCE --> CALLABLE
    REDUCE --> ARGS
    CALLABLE --> TUPLE
    ARGS --> TUPLE
    
    PICKLE["pickle.dumps()"]
    UNPICKLE["pickle.loads()"]
    
    TUPLE --> PICKLE
    PICKLE --> UNPICKLE
    UNPICKLE --> TUPLE
```

Sources: [src/errors/validation_exception.rs:394-406]()

## Error Type Display

Custom error types are handled differently in URLs and display:

| Error Type | URL Behavior | Type String |
|-----------|--------------|-------------|
| `ErrorType::{Variant}` | Included if `include_url=True` | Snake case variant name |
| `ErrorType::CustomError` | **Never included** | Custom `error_type` field |

This prevents custom errors from generating invalid documentation URLs.

Sources: [src/errors/validation_exception.rs:515-523](), [src/errors/validation_exception.rs:555-567]()

---

# Page: Serialization

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pydantic_core/__init__.py](python/pydantic_core/__init__.py)
- [python/pydantic_core/_pydantic_core.pyi](python/pydantic_core/_pydantic_core.pyi)
- [python/pydantic_core/core_schema.py](python/pydantic_core/core_schema.py)
- [src/serializers/config.rs](src/serializers/config.rs)
- [src/serializers/extra.rs](src/serializers/extra.rs)
- [src/serializers/infer.rs](src/serializers/infer.rs)
- [src/serializers/mod.rs](src/serializers/mod.rs)

</details>



The serialization system in pydantic-core enables converting Python objects into different formats, primarily Python objects (potentially transformed) and JSON. This system is implemented in Rust for performance but exposed through a Python API.

## Overview

The serialization system is distinct from but complementary to the validation system described in [Validation Flow](#2.3). While validation ensures data conforms to a schema, serialization transforms data according to specified rules.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "Python Interface"
        SchemaSerializer["SchemaSerializer class"]
        SerSchema["SerSchema types"]
        CoreConfig["CoreConfig class"]
    end
    
    subgraph "Rust Implementation"
        CombinedSerializer["CombinedSerializer struct"]
        ObTypeLookup["ObTypeLookup struct"]
        InferFunctions["infer_to_python/infer_serialize functions"]
    end
    
    subgraph "Data Flow"
        Input["Input Value"]
        Output["Serialized Output"]
    end
    
    SchemaSerializer --> CombinedSerializer : "contains"
    SerSchema --> CombinedSerializer : "configures"
    CoreConfig --> CombinedSerializer : "configures"
    
    Input --> SchemaSerializer : "to_python()/to_json()"
    SchemaSerializer --> Output
    
    CombinedSerializer --> ObTypeLookup : "uses"
    CombinedSerializer --> InferFunctions : "calls"
```

Sources: [python/pydantic_core/__init__.py:17-23](), [python/pydantic_core/_pydantic_core.pyi:282-387]()

## SchemaSerializer

`SchemaSerializer` is the primary class for serialization operations. It's created with a schema that defines how data should be serialized and optional configuration parameters.

```mermaid
classDiagram
    class SchemaSerializer {
        +CombinedSerializer serializer
        +to_python(value, mode, include, exclude, by_alias, exclude_unset, exclude_defaults, exclude_none, round_trip, warnings, fallback, serialize_as_any, context)
        +to_json(value, indent, include, exclude, by_alias, exclude_unset, exclude_defaults, exclude_none, round_trip, warnings, fallback, serialize_as_any, context)
    }
    
    class CoreSchema {
        <<interface>>
        +type: str
        +serialization: SerSchema
    }
    
    class CoreConfig {
        +ser_json_timedelta: str
        +ser_json_bytes: str
        +ser_json_inf_nan: str
    }
    
    SchemaSerializer --> CoreSchema : "created from"
    SchemaSerializer --> CoreConfig : "configured by"
```

Sources: [python/pydantic_core/_pydantic_core.pyi:282-387]()

### Main Methods

- `to_python(value, *, mode=None, include=None, exclude=None, by_alias=None, exclude_unset=False, exclude_defaults=False, exclude_none=False, round_trip=False, warnings=True, fallback=None, serialize_as_any=False, context=None)`: Serializes to a Python object
- `to_json(value, *, indent=None, include=None, exclude=None, by_alias=None, exclude_unset=False, exclude_defaults=False, exclude_none=False, round_trip=False, warnings=True, fallback=None, serialize_as_any=False, context=None)`: Serializes directly to JSON bytes

Sources: [python/pydantic_core/_pydantic_core.pyi:297-387]()

### Standalone Functions

The module also provides standalone functions for common serialization operations:

- `to_json(value, *, indent=None, include=None, exclude=None, by_alias=True, exclude_none=False, round_trip=False, timedelta_mode='iso8601', bytes_mode='utf8', inf_nan_mode='constants', serialize_unknown=False, fallback=None, serialize_as_any=False, context=None)`: Serialize directly to JSON bytes
- `to_jsonable_python(value, *, include=None, exclude=None, by_alias=True, exclude_none=False, round_trip=False, timedelta_mode='iso8601', bytes_mode='utf8', inf_nan_mode='constants', serialize_unknown=False, fallback=None, serialize_as_any=False, context=None)`: Serialize to JSON-compatible Python objects

Sources: [python/pydantic_core/_pydantic_core.pyi:389-517]()

## Serialization Schemas

The `SerSchema` types define how values should be serialized. These are created using helper functions in `core_schema.py`.

```mermaid
classDiagram
    class SerSchema {
        <<interface>>
    }
    
    class SimpleSerSchema {
        +type: ExpectedSerializationType
    }
    
    class PlainSerializerFunctionSerSchema {
        +type: "function-plain"
        +function: SerializerFunction
        +is_field_serializer: bool
        +info_arg: bool
        +return_schema: CoreSchema
        +when_used: WhenUsed
    }
    
    class WrapSerializerFunctionSerSchema {
        +type: "function-wrap"
        +function: WrapSerializerFunction
        +is_field_serializer: bool
        +info_arg: bool
        +schema: CoreSchema
        +return_schema: CoreSchema
        +when_used: WhenUsed
    }
    
    class FormatSerSchema {
        +type: "format"
        +formatting_string: str
        +when_used: WhenUsed
    }
    
    class ToStringSerSchema {
        +type: "to-string"
        +when_used: WhenUsed
    }
    
    class ModelSerSchema {
        +type: "model"
        +cls: type
        +schema: CoreSchema
    }
    
    SerSchema <|-- SimpleSerSchema : "type"
    SerSchema <|-- PlainSerializerFunctionSerSchema : "function-plain"
    SerSchema <|-- WrapSerializerFunctionSerSchema : "function-wrap" 
    SerSchema <|-- FormatSerSchema : "format"
    SerSchema <|-- ToStringSerSchema : "to-string"
    SerSchema <|-- ModelSerSchema : "model"
```

Sources: [python/pydantic_core/core_schema.py:226-435]()

### Schema Types and Creation Functions

1. **Simple Serialization Schema**:
   ```python
   simple_ser_schema(type: ExpectedSerializationType) -> SimpleSerSchema
   ```

2. **Function-Based Serialization Schemas**:
   ```python
   plain_serializer_function_ser_schema(
       function: SerializerFunction,
       *,
       is_field_serializer: bool = None,
       info_arg: bool = None,
       return_schema: CoreSchema = None,
       when_used: WhenUsed = 'always',
   ) -> PlainSerializerFunctionSerSchema
   
   wrap_serializer_function_ser_schema(
       function: WrapSerializerFunction,
       *,
       is_field_serializer: bool = None,
       info_arg: bool = None,
       schema: CoreSchema = None,
       return_schema: CoreSchema = None,
       when_used: WhenUsed = 'always',
   ) -> WrapSerializerFunctionSerSchema
   ```

3. **Format-Based Serialization Schema**:
   ```python
   format_ser_schema(
       formatting_string: str,
       *,
       when_used: WhenUsed = 'json-unless-none',
   ) -> FormatSerSchema
   ```

4. **To-String Serialization Schema**:
   ```python
   to_string_ser_schema(
       *,
       when_used: WhenUsed = 'json-unless-none',
   ) -> ToStringSerSchema
   ```

5. **Model Serialization Schema**:
   ```python
   model_ser_schema(
       cls: type[Any],
       schema: CoreSchema,
   ) -> ModelSerSchema
   ```

Sources: [python/pydantic_core/core_schema.py:230-425]()

## Serialization Process

The serialization process involves determining the type of the input value, applying schema rules, and transforming the value to the desired format.

```mermaid
flowchart TD
    A["Input Value"] --> B["SchemaSerializer.to_python/to_json"]
    B --> C["SerSystem"]
    C --> D["ObTypeLookup.get_type()"]
    D --> E["infer_to_python/infer_serialize"]
    E --> F["Type-Specific Serialization"]
    F --> G["Apply Filters (include/exclude)"]
    G --> H["Return Serialized Value"]
```

Sources: [src/serializers/infer.rs:27-34](), [src/serializers/infer.rs:324-346]()

### Type Detection with ObType

The system determines the type of the input value using `ObTypeLookup`, which maps Python types to an internal `ObType` enum:

```mermaid
classDiagram
    class ObTypeLookup {
        +get_type(value: &PyAny) -> ObType
        +lookup_by_ob_type(op_value: Option<&PyAny>, py_type: &PyType) -> ObType
        +fallback_isinstance(value: &PyAny) -> ObType
    }
    
    class ObType {
        <<enum>>
        None
        Int
        IntSubclass
        Bool
        Float
        FloatSubclass
        Decimal
        Str
        StrSubclass
        Bytes
        Bytearray
        List
        Tuple
        Set
        Frozenset
        Dict
        Datetime
        Date
        Time
        Timedelta
        Url
        MultiHostUrl
        PydanticSerializable
        Dataclass
        Enum
        Generator
        Path
        Pattern
        Uuid
        Unknown
        Complex
    }
    
    ObTypeLookup --> ObType : "returns"
```

Sources: [src/serializers/ob_type.rs:14-340](), [src/serializers/ob_type.rs:372-420]()

## SerializationInfo Protocol

During serialization, context and options are provided through the `SerializationInfo` protocol:

```mermaid
classDiagram
    class SerializationInfo {
        <<protocol>>
        +include: IncExCall
        +exclude: IncExCall
        +context: Any | None
        +mode: str
        +by_alias: bool
        +exclude_unset: bool
        +exclude_defaults: bool
        +exclude_none: bool
        +serialize_as_any: bool
        +round_trip: bool
        +mode_is_json() -> bool
    }
    
    class FieldSerializationInfo {
        <<protocol>>
        +field_name: str
    }
    
    SerializationInfo <|-- FieldSerializationInfo
```

Sources: [python/pydantic_core/core_schema.py:122-164]()

## Customizing Serialization

### Function-Based Serializers

Custom serialization can be implemented through function-based serializers:

#### Plain Serializer Functions

These directly transform a value:

```python
def to_uppercase(value):
    return value.upper()

# Schema with custom serializer
schema = core_schema.str_schema(
    serialization=core_schema.plain_serializer_function_ser_schema(to_uppercase)
)
```

#### Wrap Serializer Functions

These work with an inner serializer:

```python
def append_xyz(value, serializer):
    inner_value = serializer(value)  # Call inner serializer
    return f"{inner_value}_xyz"

# Schema with wrap serializer
schema = core_schema.str_schema(
    serialization=core_schema.wrap_serializer_function_ser_schema(append_xyz)
)
```

Sources: [python/pydantic_core/core_schema.py:247-369]()

### Serialization Configuration

Configuration options in `CoreConfig` control how special values are serialized:

| Option | Description | Possible Values |
|--------|-------------|----------------|
| `ser_json_timedelta` | Timedelta serialization format | 'iso8601', 'float' |
| `ser_json_bytes` | Bytes serialization format | 'utf8', 'base64', 'hex' |
| `ser_json_inf_nan` | Infinity/NaN serialization | 'null', 'constants', 'strings' |

Example:

```python
from pydantic_core import SchemaSerializer, core_schema

# Create a serializer with custom configuration
serializer = SchemaSerializer(
    core_schema.any_schema(),
    core_schema.CoreConfig(
        ser_json_bytes='base64',
        ser_json_timedelta='float',
        ser_json_inf_nan='strings'
    )
)
```

Sources: [python/pydantic_core/core_schema.py:43-116]()

## Serialization Control Parameters

The `to_python()` and `to_json()` methods accept parameters to control serialization:

| Parameter | Description |
|-----------|-------------|
| `include` | Fields to include in the output |
| `exclude` | Fields to exclude from the output |
| `by_alias` | Whether to use field aliases |
| `exclude_unset` | Whether to exclude unset fields |
| `exclude_defaults` | Whether to exclude fields with default values |
| `exclude_none` | Whether to exclude None values |
| `round_trip` | Enable serialization and validation round-trip support |
| `warnings` | How to handle invalid fields ('none', 'warn', 'error') |
| `fallback` | Function to call for unknown types |
| `serialize_as_any` | Whether to use duck-typing serialization |
| `context` | Context data passed to serializer functions |

Sources: [python/pydantic_core/_pydantic_core.pyi:297-387]()

## Examples

### Basic Serialization

```python
from pydantic_core import SchemaSerializer, core_schema

serializer = SchemaSerializer(core_schema.any_schema())

# Python serialization
result = serializer.to_python({'a': 1, 'b': 'hello'})
# Result: {'a': 1, 'b': 'hello'}

# JSON serialization
json_result = serializer.to_json({'a': 1, 'b': 'hello'})
# Result: b'{"a":1,"b":"hello"}'
```

### Serialization with Include/Exclude

```python
from pydantic_core import SchemaSerializer, core_schema

serializer = SchemaSerializer(core_schema.any_schema())

# Include only certain fields
result = serializer.to_python({'a': 1, 'b': 2, 'c': 3}, include={'a', 'c'})
# Result: {'a': 1, 'c': 3}

# Exclude certain fields
result = serializer.to_python({'a': 1, 'b': 2, 'c': 3}, exclude={'b'})
# Result: {'a': 1, 'c': 3}
```

### Handling Special Types

```python
from datetime import datetime, timedelta
from pydantic_core import SchemaSerializer, core_schema

serializer = SchemaSerializer(core_schema.any_schema())

# Datetime serialization
dt = datetime(2022, 1, 1, 12, 0, 0)
json_dt = serializer.to_json(dt)  # b'"2022-01-01T12:00:00"'

# Timedelta serialization (ISO 8601 by default)
td = timedelta(hours=2)
json_td = serializer.to_json(td)  # b'"PT2H"'

# Custom timedelta serialization (float)
serializer_float_td = SchemaSerializer(
    core_schema.any_schema(),
    core_schema.CoreConfig(ser_json_timedelta='float')
)
json_td_float = serializer_float_td.to_json(td)  # b'7200.0'
```

Sources: [tests/serializers/test_any.py:87-197]()

---

# Page: Serialization Architecture

# Serialization Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pydantic_core/__init__.py](python/pydantic_core/__init__.py)
- [python/pydantic_core/_pydantic_core.pyi](python/pydantic_core/_pydantic_core.pyi)
- [python/pydantic_core/core_schema.py](python/pydantic_core/core_schema.py)
- [src/serializers/config.rs](src/serializers/config.rs)
- [src/serializers/extra.rs](src/serializers/extra.rs)
- [src/serializers/infer.rs](src/serializers/infer.rs)
- [src/serializers/mod.rs](src/serializers/mod.rs)

</details>



## Purpose and Scope

This page documents the high-level architecture of the serialization system in pydantic-core. It explains how the system is organized into schema-based and inference-based approaches, the core components involved, and how data flows through the serialization pipeline. 

For details on type inference and `ObType` dispatch, see [Type Inference](#7.2). For information about `SerializationState`, `Extra` constants, and include/exclude filtering, see [Serialization Context](#7.3). For details on custom serialization schemas, see [Custom Serializers](#7.4).

## Two Serialization Approaches

The serialization system provides two distinct paths for converting Python objects to output formats:

| Approach | Entry Point | Use Case | Type Safety |
|----------|-------------|----------|-------------|
| **Schema-Based** | `SchemaSerializer` | When a pre-compiled schema is available (e.g., Pydantic models) | Full validation and type conversion according to schema |
| **Inference-Based** | `to_json()`, `to_jsonable_python()` | When no schema is available or for general-purpose serialization | Type inference at runtime based on Python object type |

**Schema-Based Serialization** uses a compiled `CombinedSerializer` tree built from a `CoreSchema` definition. This approach provides precise control over output format, validates types match the schema, and can apply custom serializers defined in the schema.

**Inference-Based Serialization** examines Python objects at runtime using the `ObType` enum to determine their types, then applies appropriate serialization logic without requiring a pre-defined schema. This is used by standalone functions and as a fallback when schema-based serialization encounters unknown types.

Sources: [src/serializers/mod.rs:1-296](), [src/serializers/infer.rs:1-50](), Diagram 4 from high-level architecture

## Schema-Based Serialization Components

### SchemaSerializer Class

The `SchemaSerializer` is the main Python-facing class for schema-based serialization. It is constructed from a `CoreSchema` dictionary and optional configuration:

```python
from pydantic_core import SchemaSerializer

serializer = SchemaSerializer(schema, config)
```

**Key attributes:**
- `serializer`: An `Arc<CombinedSerializer>` containing the compiled serialization tree
- `definitions`: A `Definitions<Arc<CombinedSerializer>>` map for resolving recursive references
- `expected_json_size`: An `AtomicUsize` for JSON buffer size optimization
- `config`: A `SerializationConfig` with temporal, bytes, and inf/nan serialization modes

Sources: [src/serializers/mod.rs:38-57](), [python/pydantic_core/_pydantic_core.pyi:294-307]()

### SchemaSerializer Methods

#### to_python

Serializes a value to Python objects, optionally converting to JSON-compatible types when `mode='json'`:

```rust
pub fn to_python(
    &self,
    py: Python,
    value: &Bound<'_, PyAny>,
    mode: Option<&str>,
    include: Option<Bound<'_, PyAny>>,
    exclude: Option<Bound<'_, PyAny>>,
    by_alias: Option<bool>,
    exclude_unset: bool,
    exclude_defaults: bool,
    exclude_none: bool,
    exclude_computed_fields: bool,
    round_trip: bool,
    warnings: WarningsArg,
    fallback: Option<&Bound<'_, PyAny>>,
    serialize_as_any: bool,
    context: Option<&Bound<'_, PyAny>>,
) -> PyResult<Py<PyAny>>
```

The method constructs a `SerializationState` with an `Extra` struct containing all parameters, then calls the compiled serializer's `to_python` method.

Sources: [src/serializers/mod.rs:78-123](), [python/pydantic_core/_pydantic_core.pyi:309-356]()

#### to_json

Serializes a value directly to JSON bytes using the `serde` framework:

```rust
pub fn to_json(
    &self,
    py: Python,
    value: &Bound<'_, PyAny>,
    indent: Option<usize>,
    ensure_ascii: Option<bool>,
    // ... same parameters as to_python except mode
) -> PyResult<Py<PyAny>>
```

This method always operates in JSON mode and uses `to_json_bytes` to serialize through serde's JSON serializer, producing `bytes` output.

Sources: [src/serializers/mod.rs:125-181](), [python/pydantic_core/_pydantic_core.pyi:357-406]()

### CombinedSerializer

The `CombinedSerializer` is an enum that dispatches to specific serializer implementations. It is built during schema compilation and forms a tree structure mirroring the schema structure. Each variant corresponds to a schema type (e.g., `Int`, `Str`, `List`, `Model`, `Union`).

The serializer implements methods for both output modes:
- `to_python(&self, value, state) -> PyResult<Py<PyAny>>`
- `serialize(&self, value, serializer, state) -> Result<S::Ok, S::Error>` (for serde JSON serialization)

Sources: [src/serializers/type_serializers/mod.rs]() (referenced), Diagram 4 from high-level architecture

## Inference-Based Serialization Components

### Standalone Functions

The module exports two main standalone functions that operate without schemas:

#### to_json

```rust
#[pyfunction]
pub fn to_json(
    py: Python,
    value: &Bound<'_, PyAny>,
    indent: Option<usize>,
    ensure_ascii: Option<bool>,
    include: Option<Bound<'_, PyAny>>,
    exclude: Option<Bound<'_, PyAny>>,
    by_alias: bool,
    exclude_none: bool,
    round_trip: bool,
    timedelta_mode: &str,
    temporal_mode: &str,
    bytes_mode: &str,
    inf_nan_mode: &str,
    serialize_unknown: bool,
    fallback: Option<&Bound<'_, PyAny>>,
    serialize_as_any: bool,
    context: Option<&Bound<'_, PyAny>>,
) -> PyResult<Py<PyAny>>
```

This function creates a `SerializationConfig` from the mode arguments, constructs an `Extra` with `SerMode::Json`, and uses `AnySerializer` to serialize the value through type inference.

Sources: [src/serializers/mod.rs:200-252](), [python/pydantic_core/_pydantic_core.pyi:408-464]()

#### to_jsonable_python

```rust
#[pyfunction]
pub fn to_jsonable_python(
    py: Python,
    value: &Bound<'_, PyAny>,
    include: Option<Bound<'_, PyAny>>,
    exclude: Option<Bound<'_, PyAny>>,
    by_alias: bool,
    exclude_none: bool,
    round_trip: bool,
    timedelta_mode: &str,
    temporal_mode: &str,
    bytes_mode: &str,
    inf_nan_mode: &str,
    serialize_unknown: bool,
    fallback: Option<&Bound<'_, PyAny>>,
    serialize_as_any: bool,
    context: Option<&Bound<'_, PyAny>>,
) -> PyResult<Py<PyAny>>
```

Similar to `to_json`, but returns Python objects instead of JSON bytes. It uses `infer_to_python` to perform type inference and convert to JSON-compatible Python types (e.g., `datetime` → string, `bytes` → string).

Sources: [src/serializers/mod.rs:254-295](), [python/pydantic_core/_pydantic_core.pyi:495-547]()

### Type Inference Functions

The inference system has two main entry points in [src/serializers/infer.rs]():

**infer_to_python**: Returns Python objects, applying JSON conversion logic when `state.extra.mode == SerMode::Json`:

```rust
pub(crate) fn infer_to_python<'py>(
    value: &Bound<'py, PyAny>,
    state: &mut SerializationState<'_, 'py>,
) -> PyResult<Py<PyAny>>
```

**infer_serialize**: Serializes through serde for JSON output:

```rust
pub(crate) fn infer_serialize<'py, S: Serializer>(
    value: &Bound<'py, PyAny>,
    serializer: S,
    state: &mut SerializationState<'_, 'py>,
) -> Result<S::Ok, S::Error>
```

Both use `state.extra.ob_type_lookup.get_type(value)` to determine the `ObType`, then dispatch to type-specific logic. See [Type Inference](#7.2) for details on the `ObType` system.

Sources: [src/serializers/infer.rs:32-300]()

## Serialization State and Configuration

### SerializationState Structure

The `SerializationState` struct maintains mutable state throughout serialization:

```rust
pub(crate) struct SerializationState<'a, 'py> {
    pub warnings: CollectWarnings,
    pub rec_guard: RecursionState,
    pub config: SerializationConfig,
    pub model: Option<Bound<'py, PyAny>>,
    pub field_name: Option<FieldName<'py>>,
    pub check: SerCheck,
    pub include_exclude: (Option<Bound<'py, PyAny>>, Option<Bound<'py, PyAny>>),
    pub extra: Extra<'a, 'py>,
}
```

Key responsibilities:
- **Recursion detection**: Uses `rec_guard` to track visited objects and prevent infinite loops
- **Warning collection**: Accumulates serialization warnings for unexpected types
- **Field context**: Tracks the current model and field name for error messages
- **Include/exclude filtering**: Maintains the current include/exclude scope

The state is constructed once at the start of serialization and passed through the entire tree traversal by mutable reference.

Sources: [src/serializers/extra.rs:25-82](), [Serialization Context](#7.3)

### Extra Constants

The `Extra` struct contains immutable serialization parameters:

```rust
pub(crate) struct Extra<'a, 'py> {
    pub mode: &'a SerMode,
    pub ob_type_lookup: &'a ObTypeLookup,
    pub by_alias: Option<bool>,
    pub exclude_unset: bool,
    pub exclude_defaults: bool,
    pub exclude_none: bool,
    pub exclude_computed_fields: bool,
    pub round_trip: bool,
    pub serialize_unknown: bool,
    pub fallback: Option<&'a Bound<'py, PyAny>>,
    pub serialize_as_any: bool,
    pub context: Option<&'a Bound<'py, PyAny>>,
}
```

These parameters control serialization behavior globally and are immutable once serialization begins. They are created from the user's function arguments.

Sources: [src/serializers/extra.rs:164-217]()

### SerializationConfig

The `SerializationConfig` struct determines how specific types are serialized:

```rust
pub(crate) struct SerializationConfig {
    pub temporal_mode: TemporalMode,
    pub bytes_mode: BytesMode,
    pub inf_nan_mode: InfNanMode,
}
```

**Configuration modes:**

| Config | Options | Purpose |
|--------|---------|---------|
| `temporal_mode` | `iso8601`, `seconds`, `milliseconds` | How to serialize datetime/date/time/timedelta |
| `bytes_mode` | `utf8`, `base64`, `hex` | How to serialize bytes |
| `inf_nan_mode` | `null`, `constants`, `strings` | How to serialize Infinity and NaN floats |

Configuration is loaded from `CoreConfig` for schema-based serialization or from function arguments for standalone functions.

Sources: [src/serializers/config.rs:21-64]()

## Output Modes

### SerMode Enum

Serialization behavior differs based on the `SerMode`:

```rust
pub(crate) enum SerMode {
    Python,
    Json,
    Other(String),
}
```

**Python Mode** (`SerMode::Python`):
- Returns Python objects with their native types preserved
- `datetime` remains a `datetime` object
- `set` remains a `set`
- `bytes` remains `bytes`
- Complex numbers remain `complex`

**JSON Mode** (`SerMode::Json`):
- Converts all types to JSON-compatible primitives
- `datetime` → string (ISO8601) or float (seconds/milliseconds)
- `set` → list
- `bytes` → string (UTF-8, base64, or hex)
- Complex numbers → string representation
- Dictionaries must have string keys

**Other Modes**: Custom mode strings can be used for specialized serialization logic.

Sources: [src/serializers/extra.rs:351-383]()

### Mode-Specific Behavior Examples

The inference system uses different logic based on mode. For example, in [src/serializers/infer.rs:92-221]():

```rust
let value = match state.extra.mode {
    SerMode::Json => match ob_type {
        ObType::Tuple => {
            let elements = serialize_seq_filter!(PyTuple);
            PyList::new(py, elements)?.into()  // Tuple → List
        }
        ObType::Set => {
            let elements = serialize_seq!(PySet);
            PyList::new(py, elements)?.into()  // Set → List
        }
        ObType::Bytes => state.config.bytes_mode
            .bytes_to_string(py, ...)?.into_py_any(py)?,  // bytes → str
        // ...
    },
    _ => match ob_type {
        ObType::Tuple => {
            let elements = serialize_seq_filter!(PyTuple);
            PyTuple::new(py, elements)?.into()  // Tuple → Tuple
        }
        ObType::Set => {
            let elements = serialize_seq!(PySet);
            PySet::new(py, &elements)?.into()  // Set → Set
        }
        // ...
    }
}
```

Sources: [src/serializers/infer.rs:92-269]()

## Serialization Data Flow

### Schema-Based Flow

```mermaid
graph TD
    User["User Code"] --> |"serializer.to_python(value)"| SchemaSerializer["SchemaSerializer"]
    User --> |"serializer.to_json(value)"| SchemaSerializer
    
    SchemaSerializer --> CreateState["Create SerializationState<br/>+ Extra + Config"]
    CreateState --> CombinedSer["CombinedSerializer::to_python()<br/>or<br/>CombinedSerializer::serialize()"]
    
    CombinedSer --> Dispatch{"Serializer<br/>Type?"}
    
    Dispatch --> |"Int"| IntSer["IntSerializer"]
    Dispatch --> |"Model"| ModelSer["ModelSerializer"]
    Dispatch --> |"List"| ListSer["ListSerializer"]
    Dispatch --> |"Union"| UnionSer["UnionSerializer"]
    Dispatch --> |"..."| OtherSer["Other Serializers"]
    
    ModelSer --> Fields["Iterate Fields"]
    Fields --> FieldSer["Field Serializers"]
    FieldSer --> Recursive["Recursive<br/>CombinedSerializer calls"]
    
    ListSer --> Items["Iterate Items"]
    Items --> ItemSer["Item Serializer"]
    ItemSer --> Recursive
    
    UnionSer --> TryBranches["Try Union Branches"]
    TryBranches --> Recursive
    
    Recursive --> CombinedSer
    
    IntSer --> Output["Output<br/>(Python or JSON)"]
    Recursive --> Output
    
    Output --> Warnings["Check Warnings"]
    Warnings --> Return["Return to User"]
```

**Title:** Schema-Based Serialization Data Flow

Sources: [src/serializers/mod.rs:78-181](), [src/serializers/shared.rs]() (referenced)

### Inference-Based Flow

```mermaid
graph TD
    User["User Code"] --> |"to_json(value)"| StandaloneFunc["Standalone Function<br/>(to_json or to_jsonable_python)"]
    
    StandaloneFunc --> CreateState["Create SerializationState<br/>+ Extra (with AnySerializer)"]
    CreateState --> InferEntry{"Entry Point"}
    
    InferEntry --> |"to_python"| InferToPy["infer_to_python()"]
    InferEntry --> |"serialize"| InferSer["infer_serialize()"]
    
    InferToPy --> GetType["ob_type_lookup.get_type(value)"]
    InferSer --> GetType
    
    GetType --> ObType["ObType Enum<br/>(Int, Str, Dict, List, etc.)"]
    
    ObType --> TypeSwitch{"Switch on<br/>ObType"}
    
    TypeSwitch --> |"Simple"| SimpleSer["Direct Serialization<br/>(int, str, bool, None)"]
    TypeSwitch --> |"Collection"| CollectionSer["Iterate Collection<br/>Recursively infer items"]
    TypeSwitch --> |"Dict"| DictSer["Iterate Dict<br/>Infer keys and values"]
    TypeSwitch --> |"Dataclass"| DataclassSer["Extract fields<br/>Serialize pairs"]
    TypeSwitch --> |"PydanticSerializable"| PydSer["Call __pydantic_serializer__"]
    TypeSwitch --> |"Unknown"| UnknownSer["Try fallback<br/>or serialize_unknown"]
    
    CollectionSer --> RecurInfer["Recursive infer calls"]
    DictSer --> RecurInfer
    DataclassSer --> RecurInfer
    PydSer --> SchemaBasedSer["Delegate to<br/>SchemaSerializer.to_python()"]
    
    RecurInfer --> InferToPy
    RecurInfer --> InferSer
    
    SimpleSer --> Output["Output<br/>(Python or JSON)"]
    RecurInfer --> Output
    SchemaBasedSer --> Output
    UnknownSer --> Output
    
    Output --> Return["Return to User"]
```

**Title:** Inference-Based Serialization Data Flow

Sources: [src/serializers/infer.rs:32-477](), [src/serializers/mod.rs:200-295]()

## Integration Between Approaches

The two approaches are not entirely separate - they integrate in several ways:

### Schema Calling Inference

When a schema-based serializer encounters a value that doesn't match the expected type and no strict checking is enabled, it may fall back to inference-based serialization:

```rust
// In a type serializer when serialization fails:
if state.extra.serialize_as_any {
    return infer_to_python(value, state);
}
```

Sources: Referenced behavior from serializer implementations

### Inference Calling Schema

When inference encounters a value with a `__pydantic_serializer__` attribute (i.e., a Pydantic model), it delegates to the schema-based serializer:

```rust
ObType::PydanticSerializable => {
    call_pydantic_serializer(value, state, serialize_to_python())?
}
```

The `call_pydantic_serializer` function extracts the `SchemaSerializer` from the object and calls its `to_python` method:

```rust
pub(crate) fn call_pydantic_serializer<'py, T, E: From<PyErr>>(
    value: &Bound<'py, PyAny>,
    state: &mut SerializationState<'_, 'py>,
    do_serialize: impl DoSerialize<'py, T, E>,
) -> Result<T, E> {
    let py = value.py();
    let py_serializer = value.getattr(intern!(py, "__pydantic_serializer__"))?;
    let extracted_serializer: PyRef<SchemaSerializer> = py_serializer.extract()?;
    // ... delegate to schema serializer
}
```

Sources: [src/serializers/infer.rs:611-660]()

### Recursion Detection

Both approaches share the same `RecursionState` through `SerializationState`, ensuring that circular references are detected regardless of which path is taken:

```rust
let mut guard = match state.recursion_guard(value, def_ref_id) {
    Ok(v) => v,
    Err(e) => return Err(e),
};
```

Sources: [src/serializers/extra.rs:85-94](), [src/serializers/infer.rs:51-60]()

## Compilation and Construction

### Schema Compilation

When a `SchemaSerializer` is created, it compiles the schema into a tree of `CombinedSerializer` instances:

```rust
#[new]
pub fn py_new(schema: Bound<'_, PyDict>, config: Option<&Bound<'_, PyDict>>) -> PyResult<Self> {
    let mut definitions_builder = DefinitionsBuilder::new();
    let serializer = CombinedSerializer::build_base(
        schema.downcast()?, 
        config, 
        &mut definitions_builder
    )?;
    Ok(Self {
        serializer,
        definitions: definitions_builder.finish()?,
        expected_json_size: AtomicUsize::new(1024),
        config: SerializationConfig::from_config(config)?,
        py_schema: schema.into(),
        py_config: match config {
            Some(c) if !c.is_empty() => Some(c.clone().into()),
            _ => None,
        },
    })
}
```

The `build_base` method reads the schema dictionary, extracts the `'type'` field, and dispatches to the appropriate serializer builder. Recursive schemas are handled by the `DefinitionsBuilder`, which assigns IDs to definitions and resolves references.

Sources: [src/serializers/mod.rs:60-76](), [Schema Compilation](#3.3)

### Serializer Building

Each serializer type has a `build` method that constructs it from a schema dictionary. For example, a model serializer extracts field information:

```rust
// Pseudocode representing the build process
fn build_model_serializer(schema: &PyDict, config: Option<&PyDict>, definitions: &mut DefinitionsBuilder) -> PyResult<CombinedSerializer> {
    let cls = schema.get_as("cls")?;
    let fields_schema = schema.get_as("schema")?;
    let field_serializers = build_field_serializers(fields_schema, config, definitions)?;
    Ok(CombinedSerializer::Model(ModelSerializer {
        cls,
        fields: field_serializers,
        // ...
    }))
}
```

This recursive building process creates the complete serializer tree before any serialization occurs.

Sources: [src/serializers/type_serializers/]() (serializer build implementations)

## Component Location Summary

| Component | Rust Location | Python API |
|-----------|---------------|------------|
| `SchemaSerializer` | [src/serializers/mod.rs:38-198]() | [python/pydantic_core/_pydantic_core.pyi:294-406]() |
| `CombinedSerializer` | [src/serializers/shared.rs]() (referenced) | Not exposed |
| `to_json` function | [src/serializers/mod.rs:200-252]() | [python/pydantic_core/_pydantic_core.pyi:408-464]() |
| `to_jsonable_python` function | [src/serializers/mod.rs:254-295]() | [python/pydantic_core/_pydantic_core.pyi:495-547]() |
| `infer_to_python` | [src/serializers/infer.rs:32-270]() | Not exposed |
| `infer_serialize` | [src/serializers/infer.rs:294-477]() | Not exposed |
| `SerializationState` | [src/serializers/extra.rs:25-162]() | Not exposed |
| `Extra` | [src/serializers/extra.rs:164-217]() | Not exposed |
| `SerializationConfig` | [src/serializers/config.rs:21-65]() | Configured via `CoreConfig` |
| `SerMode` | [src/serializers/extra.rs:351-383]() | String parameter (`mode`) |

Sources: File locations listed in table

---

# Page: Type Inference

# Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serializers/extra.rs](src/serializers/extra.rs)
- [src/serializers/infer.rs](src/serializers/infer.rs)
- [src/serializers/mod.rs](src/serializers/mod.rs)

</details>



Type inference is the serialization system's mechanism for automatically determining how to serialize Python objects without explicit schema definitions. This system powers the standalone `to_json()` and `to_jsonable_python()` functions and serves as a fallback when schema-based serialization encounters unknown types.

For schema-based serialization using `SchemaSerializer`, see [Serialization Architecture](#7.1). For serialization configuration and context management, see [Serialization Context](#7.3).

## Overview

The type inference system operates through runtime type detection, where Python objects are inspected to determine their type, then dispatched to appropriate handlers. This contrasts with schema-based serialization, which uses pre-compiled serializers defined by the user's schema.

The inference process involves three main components:

1. **Type Detection**: Runtime identification of Python object types via `ObType` enum and `ObTypeLookup`
2. **Dispatch Logic**: Pattern matching on detected types to select serialization handlers  
3. **Recursive Processing**: Traversing nested structures while detecting circular references

Sources: [src/serializers/infer.rs:1-682](), [src/serializers/extra.rs:1-587]()

## Type Detection System

### ObType Enum

The `ObType` enum categorizes Python objects into specific types that require different serialization handling. Each variant corresponds to a Python type or group of related types:

| ObType Variant | Python Types | Notes |
|----------------|--------------|-------|
| `None` | `NoneType` | Singleton value |
| `Bool` | `bool` | Cannot be subclassed |
| `Int` | `int` (exact) | Exact type match |
| `IntSubclass` | `int` subclasses | Requires extraction |
| `Float` | `float` (exact) | Exact type match |
| `FloatSubclass` | `float` subclasses | Requires extraction |
| `Str` | `str` (exact) | Exact type match |
| `StrSubclass` | `str` subclasses | Must upcast for JSON |
| `Bytes` | `bytes` | Immutable bytes |
| `Bytearray` | `bytearray` | Mutable bytes |
| `Decimal` | `decimal.Decimal` | High-precision numeric |
| `Complex` | `complex` | Complex numbers |
| `List` | `list` | Mutable sequence |
| `Tuple` | `tuple` | Immutable sequence |
| `Set` | `set` | Mutable set |
| `Frozenset` | `frozenset` | Immutable set |
| `Dict` | `dict` | Mapping type |
| `Datetime` | `datetime.datetime` | Date and time |
| `Date` | `datetime.date` | Date only |
| `Time` | `datetime.time` | Time only |
| `Timedelta` | `datetime.timedelta` | Duration |
| `Uuid` | `uuid.UUID` | UUID objects |
| `Url` | `pydantic.AnyUrl` | URL types |
| `MultiHostUrl` | `pydantic.MultiHostUrl` | Multi-host URLs |
| `Path` | `pathlib.Path` | File paths |
| `Ipv4Address` | `ipaddress.IPv4Address` | IPv4 addresses |
| `Ipv6Address` | `ipaddress.IPv6Address` | IPv6 addresses |
| `Ipv4Network` | `ipaddress.IPv4Network` | IPv4 networks |
| `Ipv6Network` | `ipaddress.IPv6Network` | IPv6 networks |
| `Pattern` | `re.Pattern` | Compiled regex |
| `Enum` | `enum.Enum` | Enum types |
| `Dataclass` | `@dataclass` | Dataclasses |
| `Generator` | `Generator/Iterator` | Lazy sequences |
| `PydanticSerializable` | Has `__pydantic_serializer__` | Pydantic models |
| `Unknown` | All others | Fallback category |

Sources: [src/serializers/infer.rs:28-29](), [src/serializers/ob_type.rs]()

### ObTypeLookup

`ObTypeLookup` provides cached, fast type detection for Python objects. It is stored in the `Extra` constants and shared across serialization operations within the same context.

```mermaid
graph TB
    subgraph "Type Detection Flow"
        PY_OBJ["Python Object<br/>Bound&lt;PyAny&gt;"]
        LOOKUP["ObTypeLookup::get_type()"]
        CACHE["Type Cache<br/>(per Python session)"]
        OBTYPE["ObType enum"]
    end
    
    subgraph "Usage Sites"
        INFER_PY["infer_to_python()"]
        INFER_SER["infer_serialize()"]
        INFER_KEY["infer_json_key()"]
    end
    
    PY_OBJ --> LOOKUP
    LOOKUP --> CACHE
    CACHE --> OBTYPE
    
    OBTYPE --> INFER_PY
    OBTYPE --> INFER_SER
    OBTYPE --> INFER_KEY
    
    EXTRA["Extra<br/>state.extra.ob_type_lookup"] -.contains.-> LOOKUP
```

Sources: [src/serializers/extra.rs:16](), [src/serializers/extra.rs:167-180](), [src/serializers/infer.rs:36]()

## Core Inference Functions

The type inference system provides three primary entry points, each serving a different serialization target:

### infer_to_python

Serializes Python objects to Python objects, with optional JSON-compatible transformations when `mode=SerMode::Json`.

```mermaid
graph LR
    START["infer_to_python()"] --> DETECT["state.extra.ob_type_lookup.get_type()"]
    DETECT --> KNOWN["infer_to_python_known()"]
    KNOWN --> RECURSION["state.recursion_guard()"]
    RECURSION --> MATCH["match ob_type"]
    
    MATCH --> JSON_MODE{"mode == SerMode::Json?"}
    MATCH --> PY_MODE{"mode != SerMode::Json?"}
    
    JSON_MODE -->|Yes| JSON_HANDLERS["JSON-compatible handlers<br/>Tuple→List, Set→List<br/>Decimal→str, etc."]
    PY_MODE -->|No| PY_HANDLERS["Native Python handlers<br/>Preserve exact types"]
    
    JSON_HANDLERS --> RESULT["Py&lt;PyAny&gt;"]
    PY_HANDLERS --> RESULT
```

**Key characteristics**:
- Entry point: [src/serializers/infer.rs:32-37]()
- Core logic: [src/serializers/infer.rs:43-270]()
- Returns `PyResult<Py<PyAny>>`
- Handles include/exclude filtering via `AnyFilter`
- Different behavior based on `SerMode` (JSON vs Python)

Sources: [src/serializers/infer.rs:32-270]()

### infer_serialize

Serializes Python objects to JSON through the `serde` framework, producing JSON bytes via a `Serializer` trait implementation.

```mermaid
graph TB
    START["infer_serialize()"] --> DETECT["state.extra.ob_type_lookup.get_type()"]
    DETECT --> KNOWN["infer_serialize_known()"]
    KNOWN --> GUARD["state.recursion_guard()"]
    GUARD --> MATCH["match ob_type"]
    
    MATCH --> PRIMITIVE["Primitives<br/>Int, Str, Bool, Float"]
    MATCH --> COLLECTION["Collections<br/>List, Dict, Set"]
    MATCH --> TEMPORAL["Temporal<br/>Datetime, Date, Time"]
    MATCH --> SPECIAL["Special Types<br/>Dataclass, Enum, UUID"]
    
    PRIMITIVE --> SERDE["serializer.serialize_*()"]
    COLLECTION --> SEQ["serializer.serialize_seq()<br/>serializer.serialize_map()"]
    TEMPORAL --> CONFIG["state.config.temporal_mode"]
    SPECIAL --> CUSTOM["Type-specific logic"]
    
    SERDE --> RESULT["Result&lt;S::Ok, S::Error&gt;"]
    SEQ --> RESULT
    CONFIG --> SERDE
    CUSTOM --> SERDE
```

**Key characteristics**:
- Entry point: [src/serializers/infer.rs:294-300]()
- Core logic: [src/serializers/infer.rs:302-477]()
- Uses `serde::ser::Serializer` trait
- Returns `Result<S::Ok, S::Error>`
- Wrapped by `SerializeInfer` struct for recursive calls

Sources: [src/serializers/infer.rs:272-477]()

### infer_json_key

Converts Python objects to JSON-compatible string keys for use in JSON object serialization.

**Supported key types**:
- Primitives: `None`, `int`, `float`, `bool`, `str`, `Decimal`
- Bytes: `bytes`, `bytearray`
- Temporal: `datetime`, `date`, `time`, `timedelta`, `UUID`
- Special: `Url`, `Path`, IP addresses, `Enum`, `tuple` (converted to string representation)
- Complex: `Pattern` (uses pattern string), hashable `Dataclass`/`PydanticSerializable`

**Unsupported key types** (raise `PyTypeError`):
- Collections: `list`, `set`, `frozenset`, `dict`, `Generator`

Sources: [src/serializers/infer.rs:504-609]()

## Mode-Specific Behavior

The serialization mode (`SerMode::Json` vs `SerMode::Python`) significantly affects how types are processed:

| Type | JSON Mode | Python Mode |
|------|-----------|-------------|
| `tuple` | → `list` [infer.rs:130-131]() | → `tuple` [infer.rs:223-226]() |
| `set` / `frozenset` | → `list` [infer.rs:137-143]() | → `set` / `frozenset` [infer.rs:231-237]() |
| `Decimal` | → `str` [infer.rs:111]() | → value unchanged [infer.rs:266]() |
| `complex` | → `str` representation [infer.rs:204-208]() | → `complex` object [infer.rs:254-257]() |
| `int` subclass | Extract to `int` [infer.rs:97-103]() | Value unchanged [infer.rs:266]() |
| `str` subclass | Upcast to `str` [infer.rs:112]() | Value unchanged [infer.rs:266]() |
| `float` (NaN/Inf) | → `None` if `inf_nan_mode==Null` [infer.rs:104-109]() | Value unchanged [infer.rs:266]() |
| `bytes` / `bytearray` | → string via `bytes_mode` [infer.rs:113-128]() | Value unchanged [infer.rs:266]() |
| `Generator` | Consume to `list` [infer.rs:189-203]() | Wrap in `SerializationIterator` [infer.rs:245-253]() |

Sources: [src/serializers/infer.rs:92-268]()

## Type-Specific Handlers

### Collection Handlers

Collections are processed recursively with support for include/exclude filtering:

```mermaid
graph TB
    COLLECTION["Collection Type<br/>(List, Tuple, Set, etc.)"]
    
    FILTER_CHECK{"Include/Exclude<br/>filtering enabled?"}
    
    COLLECTION --> FILTER_CHECK
    
    FILTER_CHECK -->|Yes| FILTER["serialize_seq_filter!<br/>AnyFilter::index_filter()"]
    FILTER_CHECK -->|No| NO_FILTER["serialize_seq!<br/>Process all elements"]
    
    FILTER --> SCOPE["state.scoped_include_exclude()"]
    NO_FILTER --> SCOPE
    
    SCOPE --> RECURSIVE["infer_to_python(element)<br/>or<br/>SerializeInfer::new(element)"]
    
    RECURSIVE --> OUTPUT["PyList / PyTuple / PySet<br/>or<br/>serde sequence"]
```

**Implementation details**:
- Macro `serialize_seq!` for unfiltered sequences: [src/serializers/infer.rs:63-72](), [src/serializers/infer.rs:330-341]()
- Macro `serialize_seq_filter!` for filtered sequences: [src/serializers/infer.rs:74-90](), [src/serializers/infer.rs:343-360]()
- `AnyFilter` manages include/exclude logic for each index
- Scoped state preserves nested include/exclude context

Sources: [src/serializers/infer.rs:63-90](), [src/serializers/infer.rs:129-143](), [src/serializers/infer.rs:223-237](), [src/serializers/infer.rs:330-360]()

### Dictionary and Dataclass Handlers

Dictionaries and dataclasses serialize key-value pairs with filtering:

**For `infer_to_python` (JSON mode)**:
```rust
serialize_pairs_python(
    py,
    dict.iter().map(Ok),  // or any_dataclass_iter(value)
    state,
    |k, state| Ok(PyString::new(py, &infer_json_key(&k, state)?).into_any())
)
```

**For `infer_serialize` (JSON via serde)**:
```rust
serialize_pairs_json(
    dict.iter().map(Ok),  // or any_dataclass_iter(value)
    dict.len(),
    serializer,
    state
)
```

Both functions:
1. Use `AnyFilter::key_filter()` to check each key against include/exclude
2. Apply scoped include/exclude for nested values
3. Transform keys via `infer_json_key` for JSON mode

Sources: [src/serializers/infer.rs:145-150](), [src/serializers/infer.rs:182-184](), [src/serializers/infer.rs:239-244](), [src/serializers/infer.rs:397-400](), [src/serializers/infer.rs:431-434](), [src/serializers/infer.rs:638-681]()

### Temporal Type Handlers

Temporal types (datetime, date, time, timedelta) are serialized according to `state.config.temporal_mode`:

```mermaid
graph LR
    TEMPORAL["Temporal Type<br/>(datetime, date, time, timedelta)"]
    CONFIG["state.config.temporal_mode"]
    
    TEMPORAL --> CONFIG
    
    CONFIG --> ISO["ISO 8601 format<br/>(default)"]
    CONFIG --> TIMESTAMP["Unix timestamp"]
    CONFIG --> FLOAT["Float seconds"]
    
    ISO --> JSON_MODE{"SerMode::Json?"}
    TIMESTAMP --> JSON_MODE
    FLOAT --> JSON_MODE
    
    JSON_MODE -->|Yes| STR_OUTPUT["String output"]
    JSON_MODE -->|No| PY_OBJ["Python object<br/>(round_trip support)"]
```

Sources: [src/serializers/infer.rs:151-169](), [src/serializers/infer.rs:405-420]()

### PydanticSerializable Handler

Objects with `__pydantic_serializer__` attribute use schema-based serialization via `call_pydantic_serializer`:

```mermaid
graph TB
    OBJ["Object with<br/>__pydantic_serializer__"]
    
    OBJ --> GETATTR["value.getattr('__pydantic_serializer__')"]
    GETATTR --> EXTRACT["Extract SchemaSerializer"]
    EXTRACT --> NEW_STATE["Create new SerializationState<br/>with extracted config"]
    NEW_STATE --> SERIALIZE["serializer.to_python()<br/>or use do_serialize trait"]
    SERIALIZE --> RESULT["Serialized output"]
```

**Key behavior**:
- Extracts the `SchemaSerializer` from the `__pydantic_serializer__` attribute
- Creates a new `SerializationState` with the extracted serializer's config
- Uses the `DoSerialize` trait to avoid immediately falling back to inference
- Preserves warnings, recursion guards, and other state context

Sources: [src/serializers/infer.rs:181](), [src/serializers/infer.rs:243](), [src/serializers/infer.rs:428-430](), [src/serializers/infer.rs:614-636]()

## Special Cases

### Unknown Types

When an object's type is not recognized (`ObType::Unknown`), the system applies a fallback chain:

```mermaid
graph TB
    UNKNOWN["ObType::Unknown"]
    
    UNKNOWN --> FALLBACK_CHECK{"state.extra.fallback<br/>defined?"}
    
    FALLBACK_CHECK -->|Yes| CALL_FALLBACK["fallback.call1((value,))"]
    FALLBACK_CHECK -->|No| SERIALIZE_UNKNOWN_CHECK{"state.extra.serialize_unknown?"}
    
    CALL_FALLBACK --> RECURSE["infer_to_python(next_value)<br/>or infer_serialize(next_value)"]
    
    SERIALIZE_UNKNOWN_CHECK -->|Yes| STR_REPR["serialize_unknown()<br/>value.str() or qualname"]
    SERIALIZE_UNKNOWN_CHECK -->|No, JSON mode| ERROR["PydanticSerializationError"]
    SERIALIZE_UNKNOWN_CHECK -->|No, Python mode| PASSTHROUGH["Return value unchanged"]
    
    RECURSE --> RESULT["Result"]
    STR_REPR --> RESULT
    ERROR --> RESULT
    PASSTHROUGH --> RESULT
```

**`serialize_unknown` implementation**: [src/serializers/infer.rs:494-502]()
- Attempts `value.str()` 
- Falls back to `<Unserializable {qualname} object>` format
- Returns string representation for JSON mode

Sources: [src/serializers/infer.rs:210-220](), [src/serializers/infer.rs:258-266](), [src/serializers/infer.rs:459-474](), [src/serializers/infer.rs:598-607]()

### Recursion Detection

All inference functions protect against infinite recursion using `state.recursion_guard()`:

**Constants**:
- `INFER_DEF_REF_ID = usize::MAX` - Special ID for inference recursion tracking [infer.rs:41]()
- Different from schema-based recursion IDs which start at 0

**Behavior on recursion detection**:
- **JSON mode**: Returns error immediately [infer.rs:54-55](), [infer.rs:312-316]()
- **Python mode (`infer_to_python`)**: Returns the value unchanged [infer.rs:56-58]()
- **JSON serialization (`infer_serialize`)**: Serializes as `"..."` if `serialize_unknown=true` [infer.rs:313]()

Sources: [src/serializers/infer.rs:41](), [src/serializers/infer.rs:51-60](), [src/serializers/infer.rs:309-319]()

### Enum Handling

Enums are serialized by extracting and serializing their `.value` attribute:

```python
# Python side
class Color(Enum):
    RED = 1
    GREEN = 2

# Serialization
# infer_to_python(Color.RED) → infer_to_python(1) → 1
```

**Implementation**:
- Extract value: `value.getattr(intern!(py, "value"))` [infer.rs:186](), [infer.rs:440]()
- Recursively serialize the value
- Works for any enum value type

Sources: [src/serializers/infer.rs:185-188](), [src/serializers/infer.rs:439-442](), [src/serializers/infer.rs:584-587]()

## Integration with Schema-Based Serialization

The inference system integrates with schema-based serialization through multiple pathways:

### Standalone Functions

The module exports two standalone functions that use inference exclusively:

**`to_json()`** [src/serializers/mod.rs:206-252]():
- Uses `AnySerializer::get()` (which delegates to inference)
- Calls `to_json_bytes()` with `infer_serialize`
- Supports all inference configuration options

**`to_jsonable_python()`** [src/serializers/mod.rs:259-295]():
- Calls `infer::infer_to_python()` directly
- Produces JSON-compatible Python objects
- Used for intermediate representation before JSON encoding

Sources: [src/serializers/mod.rs:206-295]()

### Fallback Mechanism

Schema serializers can fall back to inference when:

1. **Union disambiguation**: When multiple union variants match, inference helps select the best match
2. **Any/Unknown types**: When schema explicitly requests inference via `AnySerializer`
3. **Unexpected types**: When an object doesn't match its expected schema type and fallback is allowed

The `SerializeInfer` struct wraps inference for use with `serde`:

```mermaid
graph TB
    SCHEMA["CombinedSerializer"]
    ANY["AnySerializer"]
    INFER_STRUCT["SerializeInfer"]
    
    SCHEMA -.fallback.-> ANY
    ANY --> INFER_STRUCT
    
    INFER_STRUCT --> VALUE["value: &Bound&lt;PyAny&gt;"]
    INFER_STRUCT --> STATE["state: RefCell&lt;&mut SerializationState&gt;"]
    
    INFER_STRUCT --> TRAIT["impl Serialize"]
    TRAIT --> SERIALIZE["fn serialize&lt;S&gt;()"]
    SERIALIZE --> DETECT["ob_type_lookup.get_type()"]
    DETECT --> KNOWN["infer_serialize_known()"]
```

Sources: [src/serializers/infer.rs:272-292](), [src/serializers/extra.rs:152-157]()

### SerializationState Integration

The `SerializationState` provides a convenience method for creating `SerializeInfer` instances:

```rust
impl SerializationState {
    pub fn serialize_infer<'slf>(
        &'slf mut self,
        value: &'slf Bound<'py, PyAny>,
    ) -> super::infer::SerializeInfer<'slf, 'a, 'py> {
        super::infer::SerializeInfer::new(value, self)
    }
}
```

This allows any serializer to easily delegate to inference when needed.

Sources: [src/serializers/extra.rs:152-157]()

---

# Page: Serialization Context

# Serialization Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serializers/extra.rs](src/serializers/extra.rs)
- [src/serializers/infer.rs](src/serializers/infer.rs)
- [src/serializers/mod.rs](src/serializers/mod.rs)

</details>



This document describes the serialization context system in pydantic-core, which manages state, configuration, and control flow during the serialization process. The context tracks recursion, warnings, field filtering, and other runtime information as data is converted to Python objects or JSON.

For information about the serialization architecture and output modes, see [Serialization Architecture](#7.1). For details about type-specific serialization handlers, see [Type Inference](#7.2) and [Custom Serializers](#7.4).

## Overview

The serialization context consists of two main structures:

- **`SerializationState`**: Mutable state that changes as serialization progresses through the object tree (recursion tracking, current field, warnings)
- **`Extra`**: Immutable global configuration that remains constant throughout serialization (mode, filtering rules, fallback handlers)

Together, these structures provide the runtime context needed to serialize complex Python objects while handling edge cases like circular references, field filtering, and type coercion.

Sources: [src/serializers/extra.rs:25-82](), [src/serializers/extra.rs:167-217]()

## SerializationState Structure

### Core Fields

The `SerializationState` struct maintains runtime state during serialization:

| Field | Type | Purpose |
|-------|------|---------|
| `warnings` | `CollectWarnings` | Accumulates serialization warnings |
| `rec_guard` | `RecursionState` | Detects circular references |
| `config` | `SerializationConfig` | Type-specific serialization settings (temporal modes, bytes encoding) |
| `model` | `Option<Bound<'py, PyAny>>` | Current model instance being serialized |
| `field_name` | `Option<FieldName<'py>>` | Current field name for error context |
| `check` | `SerCheck` | Union branch validation strictness |
| `include_exclude` | `(Option<...>, Option<...>)` | Current include/exclude filters |
| `extra` | `Extra<'a, 'py>` | Global immutable settings |

Sources: [src/serializers/extra.rs:25-38]()

### State Lifecycle

```mermaid
graph TB
    subgraph "Entry Points"
        TO_PY["to_python()"]
        TO_JSON["to_json()"]
        TO_JSONABLE["to_jsonable_python()"]
    end
    
    subgraph "State Creation"
        NEW["SerializationState::new()"]
        EXTRA["Extra::new()"]
        WARNINGS["CollectWarnings::new()"]
    end
    
    subgraph "Serialization Execution"
        SER["serializer.to_python()<br/>or serializer.serialize()"]
        INFER["infer_to_python()"]
        REC_GUARD["recursion_guard()"]
        SCOPED["scoped_include_exclude()"]
    end
    
    subgraph "State Modification"
        MODEL["Set model reference"]
        FIELD["Set field_name"]
        FILTERS["Update include/exclude"]
        CHECKS["Set SerCheck mode"]
    end
    
    subgraph "Completion"
        FINAL["warnings.final_check()"]
        RESULT["Return serialized value"]
    end
    
    TO_PY --> EXTRA
    TO_JSON --> EXTRA
    TO_JSONABLE --> EXTRA
    
    EXTRA --> NEW
    WARNINGS --> NEW
    
    NEW --> SER
    NEW --> INFER
    
    SER --> MODEL
    SER --> FIELD
    SER --> FILTERS
    SER --> CHECKS
    
    MODEL --> REC_GUARD
    FIELD --> REC_GUARD
    FILTERS --> SCOPED
    
    REC_GUARD --> FINAL
    SCOPED --> FINAL
    
    FINAL --> RESULT
```

Sources: [src/serializers/extra.rs:62-82](), [src/serializers/mod.rs:78-123](), [src/serializers/mod.rs:125-181]()

## Extra Constants

The `Extra` struct holds immutable configuration that applies globally across the entire serialization process:

### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `mode` | `&'a SerMode` | `Python` | Output format: `Python`, `Json`, or custom |
| `ob_type_lookup` | `&'a ObTypeLookup` | Cached | Fast type detection for inference |
| `by_alias` | `Option<bool>` | `None` | Use field aliases instead of field names |
| `exclude_unset` | `bool` | `false` | Exclude fields not explicitly set |
| `exclude_defaults` | `bool` | `false` | Exclude fields with default values |
| `exclude_none` | `bool` | `false` | Exclude fields with `None` values |
| `exclude_computed_fields` | `bool` | `false` | Exclude computed (property) fields |
| `round_trip` | `bool` | `false` | Enable lossless round-trip serialization |
| `serialize_unknown` | `bool` | `false` | Serialize unknown types as strings |
| `fallback` | `Option<&'a Bound<'py, PyAny>>` | `None` | Custom fallback function for unknown types |
| `serialize_as_any` | `bool` | `false` | Skip schema-based serialization |
| `context` | `Option<&'a Bound<'py, PyAny>>` | `None` | User-provided context dict |

Sources: [src/serializers/extra.rs:167-217]()

### SerMode Enumeration

```mermaid
graph LR
    subgraph "SerMode Variants"
        PYTHON["Python<br/>Preserve Python types"]
        JSON["Json<br/>JSON-compatible output"]
        OTHER["Other(String)<br/>Custom mode name"]
    end
    
    subgraph "Mode Effects"
        PY_TYPES["Complex → complex<br/>Tuple → tuple<br/>Generator → iterator"]
        JSON_TYPES["Complex → str<br/>Tuple → list<br/>Generator → list"]
    end
    
    PYTHON --> PY_TYPES
    JSON --> JSON_TYPES
    OTHER --> JSON_TYPES
```

Sources: [src/serializers/extra.rs:353-397]()

## Recursion Detection

The `RecursionGuard` prevents infinite loops when serializing circular data structures:

```mermaid
graph TB
    subgraph "Recursion Guard Entry"
        VALUE["Value to serialize"]
        PTR["value.as_ptr() as usize"]
        DEF_ID["Validator/serializer ID"]
    end
    
    subgraph "RecursionState Tracking"
        CHECK["Check (ptr, def_id) in state"]
        DEPTH["Check depth limit"]
        SET["Add to recursion set"]
    end
    
    subgraph "Guard Lifecycle"
        SERIALIZE["Execute serialization"]
        DROP["RecursionGuard drops"]
        REMOVE["Remove from recursion set"]
    end
    
    subgraph "Error Cases"
        DEPTH_ERR["RecursionError::Depth"]
        CYCLIC_ERR["RecursionError::Cyclic"]
        PY_ERR["PyValueError<br/>'Circular reference detected'"]
    end
    
    VALUE --> PTR
    PTR --> CHECK
    DEF_ID --> CHECK
    
    CHECK -->|"Not in set"| DEPTH
    CHECK -->|"In set"| CYCLIC_ERR
    
    DEPTH -->|"< limit"| SET
    DEPTH -->|">= limit"| DEPTH_ERR
    
    SET --> SERIALIZE
    SERIALIZE --> DROP
    DROP --> REMOVE
    
    DEPTH_ERR --> PY_ERR
    CYCLIC_ERR --> PY_ERR
```

Sources: [src/serializers/extra.rs:85-94](), [src/serializers/infer.rs:51-60](), [src/serializers/infer.rs:309-318]()

### Recursion Guard Usage

In inference-based serialization, the recursion guard uses a special ID:

```rust
// src/serializers/infer.rs:41-42
const INFER_DEF_REF_ID: usize = usize::MAX;
```

This distinguishes inference recursion from schema-based recursion (which uses definition reference IDs starting at 0).

Sources: [src/serializers/infer.rs:39-60]()

## Include/Exclude Filtering

The context supports hierarchical field filtering through `include` and `exclude` parameters:

```mermaid
graph TB
    subgraph "Filter Input"
        INC["include: dict/set/None"]
        EXC["exclude: dict/set/None"]
    end
    
    subgraph "Filter Application"
        ANY_FILTER["AnyFilter::new()"]
        KEY_FILTER["filter.key_filter(key, state)"]
        INDEX_FILTER["filter.index_filter(index, state, len)"]
    end
    
    subgraph "Nested Context"
        NEXT["(next_include, next_exclude)"]
        SCOPED["state.scoped_include_exclude()"]
        SERIALIZE["Serialize with new filters"]
    end
    
    subgraph "Scoped State"
        SAVE["Save current filters"]
        RESTORE["Restore on drop"]
    end
    
    INC --> ANY_FILTER
    EXC --> ANY_FILTER
    
    ANY_FILTER --> KEY_FILTER
    ANY_FILTER --> INDEX_FILTER
    
    KEY_FILTER --> NEXT
    INDEX_FILTER --> NEXT
    
    NEXT --> SCOPED
    SCOPED --> SAVE
    SCOPED --> SERIALIZE
    SERIALIZE --> RESTORE
```

Sources: [src/serializers/extra.rs:136-162](), [src/serializers/infer.rs:638-658](), [src/serializers/infer.rs:660-681]()

### Scoped State Pattern

The `ScopedSetState` struct provides RAII-style temporary state modifications:

```rust
// Example: scoped_include_exclude creates temporary filter context
pub fn scoped_include_exclude<'scope>(
    &'scope mut self,
    next_include: Option<Bound<'py, PyAny>>,
    next_exclude: Option<Bound<'py, PyAny>>,
) -> ScopedIncludeExcludeState<'scope, 'a, 'py>
```

When the returned `ScopedIncludeExcludeState` drops, the original `include_exclude` values are automatically restored.

Sources: [src/serializers/extra.rs:136-162](), [src/serializers/extra.rs:539-587]()

## Warning Management

The `CollectWarnings` system accumulates type mismatch warnings during serialization:

### WarningsMode Enumeration

| Mode | Behavior |
|------|----------|
| `None` | Warnings are not collected or reported |
| `Warn` | Warnings are emitted as Python `UserWarning` |
| `Error` | Warnings cause `PydanticSerializationError` |

Sources: [src/serializers/extra.rs:399-435]()

### Warning Flow

```mermaid
graph TB
    subgraph "Warning Generation"
        FALLBACK["Type doesn't match schema"]
        CUSTOM["PydanticSerializationUnexpectedValue"]
        REGISTER["warnings.register_warning()"]
    end
    
    subgraph "Warning Accumulation"
        MODE["Check warnings_mode"]
        STORE["Store in warnings Vec"]
        SKIP["Skip if mode == None"]
    end
    
    subgraph "Warning Reporting"
        FINAL["warnings.final_check()"]
        FORMAT["Format warning messages"]
        WARN["PyErr::warn() with PyUserWarning"]
        ERROR["Raise PydanticSerializationError"]
    end
    
    FALLBACK --> CUSTOM
    CUSTOM --> REGISTER
    
    REGISTER --> MODE
    MODE -->|"!= None"| STORE
    MODE -->|"== None"| SKIP
    
    STORE --> FINAL
    FINAL --> FORMAT
    
    FORMAT -->|"mode == Warn"| WARN
    FORMAT -->|"mode == Error"| ERROR
```

Sources: [src/serializers/extra.rs:437-531]()

### Fallback Warning Context

When a value doesn't match the expected schema type, warnings include:

- Field name (from `state.field_name`)
- Expected type (from schema)
- Actual value (the mismatched Python object)
- SerCheck mode (affects whether warning becomes error)

Sources: [src/serializers/extra.rs:96-108](), [src/serializers/extra.rs:458-510]()

## SerCheck for Union Disambiguation

The `SerCheck` enum controls type validation strictness, primarily used in union serialization to select the correct branch:

```mermaid
graph TB
    subgraph "SerCheck Modes"
        NONE["None<br/>No type checking"]
        STRICT["Strict<br/>Exact type match only"]
        LAX["Lax<br/>Allow subclasses"]
    end
    
    subgraph "Union Branch Selection"
        TRY["Try each union branch"]
        CHECK["Serialize with check mode"]
        SUCCESS["Branch matches"]
        FAILURE["Type mismatch warning/error"]
    end
    
    subgraph "Check Behavior"
        NONE_OK["Always accepts"]
        STRICT_SUBCLASS["Rejects subclasses"]
        LAX_SUBCLASS["Accepts subclasses"]
    end
    
    TRY --> CHECK
    
    CHECK -->|"check == None"| NONE_OK
    CHECK -->|"check == Strict"| STRICT_SUBCLASS
    CHECK -->|"check == Lax"| LAX_SUBCLASS
    
    NONE_OK --> SUCCESS
    STRICT_SUBCLASS -->|"Exact match"| SUCCESS
    STRICT_SUBCLASS -->|"Subclass"| FAILURE
    LAX_SUBCLASS -->|"Match or subclass"| SUCCESS
    LAX_SUBCLASS -->|"Unrelated"| FAILURE
```

Sources: [src/serializers/extra.rs:221-234](), [src/serializers/extra.rs:458-510]()

## Field Context Tracking

The context tracks the current model and field name for error reporting and custom serialization:

### FieldName Type

```rust
pub enum FieldName<'py> {
    Root,                         // Top-level serialization
    Regular(Bound<'py, PyString>), // Named field
}
```

This information is used to:
- Generate informative warning messages
- Provide context to custom serializers
- Track nested serialization paths

Sources: [src/serializers/extra.rs:40-59]()

### Model and Field Usage

```mermaid
graph LR
    subgraph "Context Setup"
        MODEL_SET["Set state.model"]
        FIELD_SET["Set state.field_name"]
    end
    
    subgraph "Serializer Access"
        MODEL_REF["Custom serializers access state.model"]
        FIELD_REF["Error messages include field_name"]
    end
    
    subgraph "Example: ModelSerializer"
        MODEL_SER["ModelSerializer sets model"]
        FIELD_LOOP["For each field: set field_name"]
        VALUE_SER["Serialize field value"]
    end
    
    MODEL_SET --> MODEL_REF
    FIELD_SET --> FIELD_REF
    
    MODEL_SER --> MODEL_SET
    FIELD_LOOP --> FIELD_SET
    FIELD_SET --> VALUE_SER
```

Sources: [src/serializers/extra.rs:29-32]()

## ExtraOwned for Serializer Storage

The `ExtraOwned` struct provides a Python-GC-compatible version of serialization context for storage in `SchemaSerializer`:

### Ownership Transfer

| `SerializationState` Field | `ExtraOwned` Field | Conversion |
|---------------------------|-------------------|------------|
| `&'a SerMode` | `SerMode` | Clone |
| `&'a Bound<'py, PyAny>` | `Py<PyAny>` | Convert to owned handle |
| Borrowed references | Owned `Py<T>` | Increment refcount |

This enables serializers to be stored long-term while maintaining GC safety.

Sources: [src/serializers/extra.rs:238-349]()

## Context in Entry Points

The serialization functions create and configure the context from user parameters:

```mermaid
graph TB
    subgraph "SchemaSerializer.to_python()"
        PARAMS["mode, include, exclude, by_alias,<br/>exclude_unset, exclude_defaults,<br/>exclude_none, round_trip, warnings,<br/>fallback, serialize_as_any, context"]
        
        EXTRA_NEW["Extra::new(py, &mode, by_alias, ...)"]
        STATE_NEW["SerializationState::new(config, warnings_mode, ...)"]
    end
    
    subgraph "Standalone to_json()"
        PARAMS2["timedelta_mode, temporal_mode,<br/>bytes_mode, inf_nan_mode,<br/>serialize_unknown, ..."]
        
        CONFIG["SerializationConfig::from_args()"]
        EXTRA_NEW2["Extra::new() with serialize_unknown"]
        STATE_NEW2["SerializationState::new()"]
    end
    
    subgraph "Serialization"
        SERIALIZE["serializer.to_python(value, &mut state)"]
        CHECK["state.warnings.final_check()"]
        RETURN["Return result"]
    end
    
    PARAMS --> EXTRA_NEW
    EXTRA_NEW --> STATE_NEW
    STATE_NEW --> SERIALIZE
    
    PARAMS2 --> CONFIG
    CONFIG --> EXTRA_NEW2
    EXTRA_NEW2 --> STATE_NEW2
    STATE_NEW2 --> SERIALIZE
    
    SERIALIZE --> CHECK
    CHECK --> RETURN
```

Sources: [src/serializers/mod.rs:78-123](), [src/serializers/mod.rs:125-181](), [src/serializers/mod.rs:200-252](), [src/serializers/mod.rs:254-295]()

## Context Usage Examples

### Example 1: Type Inference with Recursion Guard

When `infer_to_python` serializes a value, it wraps the operation in a recursion guard:

```rust
// src/serializers/infer.rs:43-62
pub(crate) fn infer_to_python_known<'py>(
    ob_type: ObType,
    value: &Bound<'py, PyAny>,
    state: &mut SerializationState<'_, 'py>,
) -> PyResult<Py<PyAny>> {
    let mut guard = match state.recursion_guard(value, INFER_DEF_REF_ID) {
        Ok(v) => v,
        Err(e) => {
            return match mode {
                SerMode::Json => Err(e),  // Error in JSON mode
                _ => Ok(value.clone().unbind()),  // Return as-is in Python mode
            };
        }
    };
    let state = guard.state();
    // ... serialization logic
}
```

Sources: [src/serializers/infer.rs:43-62]()

### Example 2: Dict Serialization with Filtering

When serializing a dict, the context applies include/exclude filters:

```rust
// src/serializers/infer.rs:638-658
fn serialize_pairs_python<'py>(
    py: Python,
    pairs_iter: impl Iterator<Item = PyResult<(Bound<'py, PyAny>, Bound<'py, PyAny>)>>,
    state: &mut SerializationState<'_, 'py>,
    key_transform: impl Fn(...) -> ...,
) -> PyResult<Py<PyAny>> {
    let filter = AnyFilter::new();
    
    for result in pairs_iter {
        let (k, v) = result?;
        let op_next = filter.key_filter(&k, state)?;
        if let Some((next_include, next_exclude)) = op_next {
            // Create scoped context with nested filters
            let state = &mut state.scoped_include_exclude(next_include, next_exclude);
            let k = key_transform(k, state)?;
            let v = infer_to_python(&v, state)?;
            new_dict.set_item(k, v)?;
        }  // Scoped state automatically restored here
    }
}
```

Sources: [src/serializers/infer.rs:638-658]()

### Example 3: Custom Fallback Handler

When serializing an unknown type with a fallback function:

```rust
// src/serializers/infer.rs:210-220
ObType::Unknown => {
    if let Some(fallback) = state.extra.fallback {
        let next_value = fallback.call1((value,))?;
        let next_result = infer_to_python(&next_value, state);
        return next_result;
    } else if state.extra.serialize_unknown {
        serialize_unknown(value).into_py_any(py)?
    } else {
        return Err(unknown_type_error(value));
    }
}
```

The fallback function receives the original value and returns a replacement that is then serialized recursively.

Sources: [src/serializers/infer.rs:210-220](), [src/serializers/infer.rs:459-474]()

---

# Page: Custom Serializers

# Custom Serializers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pydantic_core/__init__.py](python/pydantic_core/__init__.py)
- [python/pydantic_core/_pydantic_core.pyi](python/pydantic_core/_pydantic_core.pyi)
- [python/pydantic_core/core_schema.py](python/pydantic_core/core_schema.py)
- [src/serializers/config.rs](src/serializers/config.rs)

</details>



Custom serializers in pydantic-core provide a powerful mechanism for controlling how data is transformed during the serialization process. This page documents the different types of custom serializers available, how they work, and how to implement them. For information about the general serialization system architecture, see [Serialization System](#6.1).

## Overview

The pydantic-core serialization system supports two primary types of custom serializers:

1. **Plain Function Serializers**: Simple functions that transform input values directly
2. **Wrap Function Serializers**: More powerful functions that receive access to the inner serializer

These custom serializers can be applied at the schema level to customize serialization behavior for specific data types or model fields.

```mermaid
flowchart TB
    subgraph "Serialization Process"
        Input["Input Value"] --> CustomSerializer
        CustomSerializer --> TransformedValue["Transformed Value"]
        TransformedValue --> FinalOutput["Serialized Output"]
    end

    subgraph "Custom Serializer Types"
        Plain["Plain Function Serializer"]
        Wrap["Wrap Function Serializer"]
    end

    CustomSerializer --> Plain
    CustomSerializer --> Wrap

    subgraph "Context Information"
        SerInfo["SerializationInfo"]
    end

    Plain --> SerInfo
    Wrap --> SerInfo
```

Sources: [src/serializers/type_serializers/function.rs:74-182](). [tests/serializers/test_functions.py:20-53]()

## Plain Function Serializers

Plain function serializers are simple functions that directly transform input values. They don't have access to the inner serializer that would normally handle the value, making them suitable for straightforward transformation needs.

### Function Signature

Plain serializers can have one of two signatures:

```
def plain_serializer(value: Any) -> Any:
    # Transform the value
    return transformed_value

# Or with serialization info
def plain_serializer_with_info(value: Any, info: SerializationInfo) -> Any:
    # Transform the value using context information
    return transformed_value
```

### Example Usage

```mermaid
sequenceDiagram
    participant Input as "Input Value"
    participant Serializer as "PlainSerializer"
    participant Output as "Serialized Output"
    
    Input->>Serializer: Value
    Note over Serializer: def repr_function(value, _info)<br>return repr(value)
    Serializer->>Output: Transformed Value
```

Sources: [tests/serializers/test_functions.py:20-53](), [src/serializers/type_serializers/function.rs:76-189]()

## Wrap Function Serializers

Wrap function serializers are more powerful as they receive both the input value and a callable representing the inner serializer. This allows for more complex transformations where you might want to use the default serialization behavior as part of your custom logic.

### Function Signature

Wrap serializers can have one of two signatures:

```
def wrap_serializer(value: Any, serialize: SerializationCallable) -> Any:
    # Use serialize function to handle inner values
    return processed_value

# Or with serialization info
def wrap_serializer_with_info(value: Any, serialize: SerializationCallable, info: SerializationInfo) -> Any:
    # Transform with context information
    return processed_value
```

### Example Usage

```mermaid
sequenceDiagram
    participant Input as "Input Value"
    participant WrapSerializer as "WrapSerializer"
    participant InnerSerializer as "InnerSerializer"
    participant Output as "Serialized Output"
    
    Input->>WrapSerializer: Value
    WrapSerializer->>InnerSerializer: Call with value
    InnerSerializer-->>WrapSerializer: Serialized inner value
    Note over WrapSerializer: Process with both original<br>and inner serialized values
    WrapSerializer->>Output: Final transformed value
```

Sources: [tests/serializers/test_functions.py:342-383](), [src/serializers/type_serializers/function.rs:329-435]()

## Creating Custom Serializers

Custom serializers are created using schema functions from the `core_schema` module:

### Plain Serializer Schema

```
core_schema.plain_serializer_function_ser_schema(
    function,              # The serializer function
    info_arg=False,        # Whether to pass SerializationInfo as argument
    return_schema=None,    # Optional schema for the return value
    when_used='always'     # When to apply this serializer
)
```

### Wrap Serializer Schema

```
core_schema.wrap_serializer_function_ser_schema(
    function,              # The serializer function
    info_arg=False,        # Whether to pass SerializationInfo as argument
    schema=None,           # Schema for the inner serializer
    return_schema=None,    # Optional schema for the return value
    when_used='always'     # When to apply this serializer
)
```

Sources: [tests/serializers/test_functions.py:28-53](), [tests/serializers/test_functions.py:342-383]()

## SerializationInfo

The `SerializationInfo` class provides contextual information about the current serialization process. It's available when `info_arg=True` is set in the serializer schema.

### Available Properties

```mermaid
classDiagram
    class "SerializationInfo" {
        +include: Optional[Any]
        +exclude: Optional[Any]
        +context: Optional[Any]
        +mode: str
        +by_alias: Optional[bool]
        +exclude_unset: bool
        +exclude_defaults: bool
        +exclude_none: bool
        +round_trip: bool
        +serialize_as_any: bool
        +mode_is_json(): bool
    }
```

The `mode` property indicates the serialization mode ('python', 'json', etc.), and the various exclude flags provide information about what should be excluded during serialization.

Sources: [src/serializers/type_serializers/function.rs:538-690]()

## SerializationCallable

For wrap serializers, the second argument is a `SerializationCallable` object that represents the inner serializer. This callable can be invoked with the input value to perform the standard serialization that would have occurred without your custom serializer.

```mermaid
classDiagram
    class "SerializationCallable" {
        +__call__(value, index_key=None): Optional[PyObject]
        +__repr__(): String
    }
```

The callable can also take an optional `index_key` argument, which is useful when serializing with collection types and you need to access specific elements.

Sources: [src/serializers/type_serializers/function.rs:437-536]()

## Advanced Features

### Controlling When Serializers Are Used

Custom serializers can be configured to run only in specific scenarios using the `when_used` parameter:

- `'always'`: The serializer is always used (default)
- `'json'`: The serializer is only used when serializing to JSON
- `'unless-none'`: The serializer is used unless the value is None

```mermaid
flowchart TD
    Input["Input Value"] --> WhenCheck{"when_used?"}
    
    WhenCheck -->|"always"| AlwaysUsed["Use Serializer"]
    WhenCheck -->|"json"| JsonCheck{"mode == 'json'?"}
    WhenCheck -->|"unless-none"| NoneCheck{"value == None?"}
    
    JsonCheck -->|"Yes"| UseSerializer["Use Serializer"]
    JsonCheck -->|"No"| UseFallback["Use Fallback"]
    
    NoneCheck -->|"Yes"| PassThrough["Pass Through None"]
    NoneCheck -->|"No"| UseSerializer2["Use Serializer"]
    
    UseSerializer --> ReturnSchema{"return_schema?"}
    UseSerializer2 --> ReturnSchema
    AlwaysUsed --> ReturnSchema
    
    ReturnSchema -->|"Yes"| Validate["Validate with Schema"]
    ReturnSchema -->|"No"| ReturnValue["Return Value"]
```

Sources: [tests/serializers/test_functions.py:284-314]()

### Return Schemas

You can specify a `return_schema` to validate and further serialize the output of your custom serializer:

```python
core_schema.plain_serializer_function_ser_schema(
    function,
    return_schema=core_schema.str_schema()  # Ensures output is serialized as a string
)
```

If the serializer returns a value that doesn't match the return schema, a warning is issued but serialization will continue with the value returned by your function.

Sources: [tests/serializers/test_functions.py:193-219](), [tests/serializers/test_functions.py:317-340]()

### Working with Collections

Wrap serializers are particularly useful when working with collections, as they allow you to process each item individually:

```python
def serialize_deque(value, serializer, info):
    items = []
    for index, item in enumerate(value):
        try:
            v = serializer(item, index)  # Use index for filtering
        except PydanticOmit:
            pass  # Skip items that should be omitted
        else:
            items.append(v)
    if info.mode_is_json():
        return items  # Return list for JSON
    else:
        return deque(items)  # Return deque for Python
```

Sources: [tests/serializers/test_functions.py:445-474]()

## Error Handling

Custom serializers can handle errors in several ways:

1. **Regular Exceptions**: These are wrapped in a `PydanticSerializationError`
2. **PydanticSerializationUnexpectedValue**: Generates a warning but allows serialization to continue
3. **PydanticOmit**: Signals to omit a value (useful in collections)

```mermaid
flowchart TD
    Call["Call Custom Serializer"] --> Result{"Result?"}
    
    Result -->|"Success"| Return["Return Value"]
    Result -->|"Exception"| ExcType{"Exception Type?"}
    
    ExcType -->|"PydanticSerializationUnexpectedValue"| Warning["Generate Warning"]
    ExcType -->|"PydanticOmit"| Omit["Omit Value"]
    ExcType -->|"Other Exception"| Error["Raise PydanticSerializationError"]
    
    Warning --> Fallback["Use Default Serialization"]
    Omit --> Skip["Skip Value"]
```

Sources: [src/serializers/type_serializers/function.rs:191-209](), [tests/serializers/test_functions.py:604-626]()

## Implementation Details

The serializer implementations in Rust handle the Python function calls and manage the integration with the rest of the serialization system. The `FunctionPlainSerializer` and `FunctionWrapSerializer` structs maintain the function references and control how they're invoked during serialization.

Both serializers implement the `TypeSerializer` trait, which defines methods for different serialization modes (`to_python`, `json_key`, `serde_serialize`).

Sources: [src/serializers/type_serializers/function.rs:211-286](), [src/serializers/type_serializers/function.rs:76-189](), [src/serializers/type_serializers/function.rs:329-435]()

## Performance Considerations

Custom serializers introduce additional function calls, which can impact performance in critical code paths. When performance is critical, consider using built-in serializers instead or applying custom serializers only where necessary.

For wrap serializers with expensive operations, consider using the return schema to validate and transform the data in a more efficient way.

Sources: [src/serializers/type_serializers/function.rs:97-140](), [src/serializers/type_serializers/function.rs:341-383]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [README.md](README.md)
- [build.rs](build.rs)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides a guide for developers working on the pydantic-core codebase. It covers the build system, testing procedures, CI/CD pipeline, and performance optimization workflows. For information about the overall architecture, see [Architecture](#2). For details on specific subsystems like validators or serializers, see [Validators](#5) and [Serialization](#7).

## Build System Overview

pydantic-core uses a hybrid Rust/Python build system centered around `maturin`, which compiles the Rust code into a Python extension module and packages it with pure Python modules. The build system is configured through `Cargo.toml` for Rust dependencies and `pyproject.toml` for Python packaging.

```mermaid
graph TB
    subgraph "Build Configuration Files"
        CARGO["Cargo.toml<br/>Rust package config<br/>80+ dependencies"]
        PYPROJECT["pyproject.toml<br/>Python package config<br/>maturin backend"]
        BUILD_RS["build.rs<br/>Compile-time setup<br/>pyo3_build_config"]
    end
    
    subgraph "Build Tools"
        UV["uv<br/>Python dependency manager<br/>uv.lock"]
        MATURIN["maturin<br/>Hybrid build tool<br/>PEP 517 backend"]
        CARGO_BUILD["cargo build<br/>Rust compiler<br/>rustc"]
    end
    
    subgraph "Makefile Targets"
        BUILD_DEV["make build-dev<br/>Fast iteration"]
        BUILD_PROD["make build-prod<br/>Optimized release"]
        BUILD_PGO["make build-pgo<br/>Profile-guided optimization"]
        BUILD_COV["make build-coverage<br/>Instrumented build"]
        BUILD_WASM["make build-wasm<br/>WebAssembly target"]
    end
    
    subgraph "Output Artifacts"
        SO["_pydantic_core.*.so<br/>Compiled extension<br/>python/pydantic_core/"]
        WHEEL["*.whl<br/>Binary wheel<br/>dist/"]
        SDIST["*.tar.gz<br/>Source distribution<br/>dist/"]
    end
    
    CARGO --> BUILD_RS
    PYPROJECT --> MATURIN
    BUILD_RS --> CARGO_BUILD
    UV --> MATURIN
    CARGO_BUILD --> MATURIN
    
    MATURIN --> BUILD_DEV
    MATURIN --> BUILD_PROD
    MATURIN --> BUILD_PGO
    MATURIN --> BUILD_COV
    MATURIN --> BUILD_WASM
    
    BUILD_DEV --> SO
    BUILD_PROD --> WHEEL
    BUILD_PROD --> SDIST
    BUILD_WASM --> WHEEL
    
    style MATURIN fill:#e1ffe1
    style MAKEFILE fill:#e1f5ff
```

**Sources**: [Cargo.toml:1-107](), [pyproject.toml:1-172](), [build.rs:1-17](), [Makefile:1-138]()

### Core Build Components

The build system consists of three primary configuration files:

**Cargo.toml Configuration**
- Package metadata: name `pydantic-core`, version, license (MIT), Rust MSRV 1.75
- Library type: `cdylib` (C-compatible dynamic library) and `rlib` (Rust library)
- Key dependencies: `pyo3` 0.26 (Python bindings), `jiter` 0.11.1 (JSON parsing), `serde` 1.0 (serialization)
- Release profile: LTO enabled (`lto = "fat"`), single codegen unit, stripped binaries
- Clippy lints: pedantic level with specific allows for false positives

**pyproject.toml Configuration**
- Build backend: `maturin` as PEP 517 backend requiring version >=1.9.4
- Python source directory: `python-source = "python"`
- Module name: `module-name = "pydantic_core._pydantic_core"`
- Dependency groups: `dev`, `testing`, `linting`, `wasm`, `codspeed`
- Python version requirement: `>=3.9`

**build.rs Compile-Time Setup**
- Calls `pyo3_build_config::use_pyo3_cfgs()` for PyO3 configuration
- Detects coverage attribute support via `version_check`
- Detects PGO profile-use flag in `RUSTFLAGS`
- Exports build profile to environment variable

**Sources**: [Cargo.toml:1-25](), [Cargo.toml:27-49](), [Cargo.toml:51-69](), [pyproject.toml:1-3](), [pyproject.toml:96-99](), [build.rs:1-17]()

## Building Locally

### Quick Start Commands

```mermaid
graph LR
    INSTALL["make install<br/>Install all deps + pre-commit"]
    BUILD["make build-dev<br/>Fast debug build"]
    TEST["make test<br/>Run pytest"]
    LINT["make lint<br/>Check code quality"]
    ALL["make all<br/>format + build + lint + test"]
    
    INSTALL --> BUILD
    BUILD --> TEST
    BUILD --> LINT
    TEST --> ALL
    LINT --> ALL
    
    style ALL fill:#e1ffe1
```

The `Makefile` provides convenient targets for common development tasks:

**Installation**: `make install` - Runs `uv sync --frozen --group all` to install all dependencies and sets up pre-commit hooks

**Development Build**: `make build-dev` - Removes existing `.so` files and runs `uv run maturin develop --uv` for fast iteration without optimizations

**Testing**: `make test` - Executes `uv run pytest` to run the full test suite

**Linting**: `make lint` - Runs both Python linting (`ruff`, `griffe`, `mypy.stubtest`) and Rust linting (`cargo fmt --check`, `cargo clippy`)

**Clean**: `make clean` - Removes all build artifacts, caches, and compiled extensions

**Sources**: [Makefile:17-20](), [Makefile:35-38](), [Makefile:100-102](), [Makefile:93-94](), [Makefile:116-131]()

### Build Variants

```mermaid
graph TB
    subgraph "Development Builds"
        DEV["build-dev<br/>maturin develop<br/>No optimizations<br/>Fast compilation"]
        DEBUG["Debug mode<br/>RUSTFLAGS: default<br/>Strip: false"]
    end
    
    subgraph "Release Builds"
        PROD["build-prod<br/>maturin develop --release<br/>Full optimizations<br/>LTO + strip"]
        PROFILING["build-profiling<br/>Profile: profiling<br/>Debug symbols + optimized"]
    end
    
    subgraph "Instrumented Builds"
        COV["build-coverage<br/>RUSTFLAGS: -C instrument-coverage<br/>For llvm-cov"]
        PGO_PROFILE["build-pgo Step 1<br/>RUSTFLAGS: -Cprofile-generate<br/>Generate profdata"]
        PGO_USE["build-pgo Step 2<br/>RUSTFLAGS: -Cprofile-use<br/>Use profdata for optimization"]
    end
    
    subgraph "WASM Build"
        WASM["build-wasm<br/>Target: wasm32-unknown-emscripten<br/>Python 3.12 only"]
    end
    
    DEV --> DEBUG
    PROD -.optimized for.-> "Production deployment"
    PROFILING -.used for.-> "Performance analysis"
    COV -.used for.-> "Coverage reporting"
    PGO_PROFILE --> "Run pytest tests/benchmarks"
    "Run pytest tests/benchmarks" --> "llvm-profdata merge"
    "llvm-profdata merge" --> PGO_USE
    PGO_USE -.produces.-> "PGO-optimized wheel"
    WASM -.produces.-> "Pyodide-compatible wheel"
    
    style PGO_USE fill:#e1ffe1
    style WASM fill:#ffe1e1
```

**Sources**: [Makefile:35-48](), [Makefile:50-64](), [Makefile:67-71](), [Cargo.toml:55-69]()

#### Development Build (`build-dev`)

The fastest build for local development:
- Command: `uv run maturin develop --uv`
- Optimization level: 0 (debug)
- Compilation time: ~30 seconds on modern hardware
- Use case: Rapid iteration during development

**Sources**: [Makefile:35-38]()

#### Production Build (`build-prod`)

Fully optimized release build:
- Command: `uv run maturin develop --uv --release`
- Optimization level: 3 with LTO
- Link-time optimization: `lto = "fat"` (whole-program optimization)
- Codegen units: 1 (maximum optimization, slower compilation)
- Binary stripping: enabled (`strip = true`)
- Compilation time: ~5 minutes on modern hardware

**Sources**: [Makefile:40-43](), [Cargo.toml:55-58]()

#### Profiling Build (`build-profiling`)

Release build with debug symbols for performance profiling:
- Command: `uv run maturin develop --uv --profile profiling`
- Profile configuration: `inherits = "release"`, `debug = true`, `strip = false`
- Use case: Performance analysis with tools like `perf`, `flamegraph`
- Debug symbols: preserved for readable stack traces

**Sources**: [Makefile:45-48](), [Cargo.toml:66-69]()

#### Coverage Build (`build-coverage`)

Instrumented build for code coverage analysis:
- Command: `RUSTFLAGS='-C instrument-coverage' uv run maturin develop --uv --release`
- Instrumentation: LLVM source-based coverage
- Use case: Generating coverage reports with `cargo llvm-cov`
- Integration: Python coverage via `coverage.py`, Rust coverage via `llvm-cov`

**Sources**: [Makefile:50-53]()

#### PGO Build (`build-pgo`)

Profile-Guided Optimization build (two-phase process):

**Phase 1 - Profile Generation**:
```bash
RUSTFLAGS='-Cprofile-generate=$(PROFDATA)' uv run maturin develop --uv --release
pytest tests/benchmarks
```
- Generates `.profraw` files during benchmark execution
- Collects runtime profile data

**Phase 2 - Profile Use**:
```bash
$(LLVM_PROFDATA) merge -o $(PROFDATA)/merged.profdata $(PROFDATA)
RUSTFLAGS='-Cprofile-use=$(PROFDATA)/merged.profdata' uv run maturin develop --uv --release
```
- Merges profile data with `llvm-profdata`
- Recompiles with profile-guided optimizations
- Performance improvement: typically 10-20% over standard release builds
- Used for official PyPI releases

**Sources**: [Makefile:55-64]()

#### WASM Build (`build-wasm`)

WebAssembly build for browser environments:
- Command: `uv run maturin build --release --target wasm32-unknown-emscripten --out dist -i 3.12`
- Target triple: `wasm32-unknown-emscripten`
- Python version: 3.12 only (Pyodide compatibility)
- Emscripten version: 3.1.58 (matches Pyodide)
- Output: wheels compatible with Pyodide runtime

**Sources**: [Makefile:67-71](), [.github/workflows/ci.yml:315-364]()

## Testing

### Local Testing

```mermaid
graph TB
    subgraph "Python Tests"
        PYTEST["pytest<br/>Command: uv run pytest<br/>Directory: tests/"]
        PYTEST_COV["pytest with coverage<br/>coverage run -m pytest"]
        PYTEST_BENCH["pytest benchmarks<br/>tests/benchmarks/<br/>--benchmark-only"]
    end
    
    subgraph "Rust Tests"
        CARGO_TEST["cargo test<br/>Unit tests in src/**/*.rs<br/>#[test] functions"]
    end
    
    subgraph "Type Checking"
        PYRIGHT["pyright<br/>Type checking<br/>python/pydantic_core/"]
        MYPY["mypy.stubtest<br/>Stub validation<br/>_pydantic_core.pyi"]
    end
    
    subgraph "Docstring Tests"
        DOCTEST["pytest-examples<br/>Validates docstring examples<br/>tests/test_docstrings.py"]
    end
    
    BUILD_DEV["make build-dev"] --> PYTEST
    BUILD_DEV --> CARGO_TEST
    BUILD_DEV --> PYRIGHT
    BUILD_COV["make build-coverage"] --> PYTEST_COV
    PYTEST_COV --> "coverage.py report"
    PYTEST_COV --> "llvm-cov report"
    BUILD_PROD --> PYTEST_BENCH
    
    style PYTEST fill:#e1ffe1
    style CARGO_TEST fill:#ffe1e1
```

**Sources**: [Makefile:100-102](), [Makefile:104-111](), [Makefile:96-98](), [pyproject.toml:120-141]()

### Test Configuration

**pytest Configuration** (pyproject.toml):
- Test paths: `testpaths = 'tests'`
- Timeout: 30 seconds per test (`timeout = 30`)
- Strict xfail: `xfail_strict = true`
- Benchmark settings: min/mean/stddev/outliers/rounds/iterations columns
- Benchmarks disabled by default, enabled with `make benchmark`

**Test Filters**:
- Error filtering: errors become failures except for specific deprecation warnings
- Python 3.9-specific: allows implicit float-to-int conversion warnings

**Coverage Configuration** (pyproject.toml):
- Source: `source = ['pydantic_core']`
- Branch coverage: `branch = true`
- Precision: 2 decimal places
- Exclusions: `pragma: no cover`, `if TYPE_CHECKING:`, `@overload`, `raise NotImplementedError`

**Sources**: [pyproject.toml:120-141](), [pyproject.toml:142-154]()

### Test Matrix

The test suite validates compatibility across:
- **Python versions**: 3.9, 3.10, 3.11, 3.12, 3.13, 3.14, 3.14t (free-threaded)
- **Python implementations**: CPython, PyPy 3.10-3.11, GraalPy 3.11-3.12
- **Operating systems**: Linux, macOS, Windows
- **Architectures**: x86_64, aarch64, i686, armv7, ppc64le, s390x

**Sources**: [.github/workflows/ci.yml:60-112](), [.github/workflows/ci.yml:114-146]()

## CI/CD Pipeline

### Workflow Overview

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["Push to main"]
        TAG["Tag: v*"]
        PR["Pull Request"]
    end
    
    subgraph "Quality Checks"
        COVERAGE["coverage job<br/>llvm-cov + coverage.py<br/>Upload to codecov"]
        LINT["lint job<br/>ruff + mypy + pyright<br/>clippy + rustfmt"]
        TEST_PY["test-python matrix<br/>11 Python versions<br/>ubuntu-latest"]
        TEST_OS["test-os matrix<br/>linux, macos, windows"]
        TEST_DEBUG["test-debug<br/>Debug build validation"]
        BENCH["bench job<br/>cargo bench<br/>Rust benchmarks"]
    end
    
    subgraph "Build Jobs"
        BUILD_SDIST["build-sdist<br/>maturin sdist"]
        BUILD["build matrix<br/>Platform-specific wheels<br/>maturin build"]
        BUILD_PGO["build-pgo matrix<br/>PGO-optimized wheels<br/>7 Python versions × 4 OS"]
        BUILD_WASM["build-wasm-emscripten<br/>Pyodide wheels"]
    end
    
    subgraph "Testing Builds"
        TEST_ARCH["test-builds-arch<br/>armv7, s390x, ppc64le, aarch64<br/>QEMU emulation"]
        TEST_OS_BUILD["test-builds-os<br/>Install + test wheels"]
    end
    
    subgraph "Release"
        CHECK["check job<br/>alls-green<br/>Branch protection"]
        RELEASE["release job<br/>Trusted publishing<br/>PyPI + GitHub"]
    end
    
    PUSH --> COVERAGE
    PUSH --> LINT
    PUSH --> TEST_PY
    TAG --> BUILD
    TAG --> BUILD_PGO
    
    BUILD --> TEST_ARCH
    BUILD_PGO --> TEST_OS_BUILD
    BUILD_SDIST --> TEST_OS_BUILD
    
    COVERAGE --> CHECK
    TEST_PY --> CHECK
    TEST_OS --> CHECK
    TEST_DEBUG --> CHECK
    LINT --> CHECK
    BENCH --> CHECK
    BUILD_WASM --> CHECK
    
    CHECK --> RELEASE
    TEST_ARCH --> RELEASE
    TEST_OS_BUILD --> RELEASE
    
    RELEASE -.publishes to.-> "PyPI"
    RELEASE -.uploads to.-> "GitHub Releases"
    
    style RELEASE fill:#e1ffe1
    style CHECK fill:#ffe1e1
```

**Sources**: [.github/workflows/ci.yml:1-730]()

### Main CI Workflow (ci.yml)

**Coverage Job** (`coverage`):
- Runner: `ubuntu-latest`
- Rust toolchain: nightly (for `#[coverage(off)]` attribute)
- Steps:
  1. Install `cargo-llvm-cov` via `taiki-e/install-action`
  2. Build with coverage: `RUSTFLAGS="-C instrument-coverage" make build-dev`
  3. Run tests: `uv run coverage run -m pytest`
  4. Generate reports: `cargo llvm-cov --codecov --output-path=codecov.json`
  5. Upload to Codecov via `codecov/codecov-action@v5`

**Sources**: [.github/workflows/ci.yml:16-59]()

**Test Python Matrix** (`test-python`):
- Matrix dimensions: 11 Python versions
  - CPython: 3.9, 3.10, 3.11, 3.12, 3.13, 3.14, 3.14t
  - PyPy: 3.10, 3.11
  - GraalPy: 3.11, 3.12
- Runner: `ubuntu-latest`
- Environment: `HYPOTHESIS_PROFILE=slow` for thorough testing
- Special handling: free-threaded Python 3.14t runs with `--parallel-threads=2`

**Sources**: [.github/workflows/ci.yml:60-113]()

**Lint Job** (`lint`):
- Python linting: `uv run ruff check`, `uv run ruff format --check`, `uv run griffe dump`
- Stub validation: `mypy.stubtest pydantic_core._pydantic_core`
- Rust linting: `cargo fmt --all -- --check`, `cargo clippy --tests -- -D warnings`
- JavaScript linting: `npm install && npm run lint` (for WASM tests)

**Sources**: [.github/workflows/ci.yml:260-293]()

**Build Job** (`build`):
- Trigger: only on tags (`refs/tags/`) or main branch or PR with "Full Build" label
- Matrix: OS × target × manylinux variant
  - Linux: x86_64, aarch64, i686, armv7, ppc64le, s390x (manylinux + musllinux)
  - macOS: x86_64, aarch64
  - Windows: x86_64, i686, aarch64
- Interpreter matrix: `3.9 3.10 3.11 3.12 3.13 3.14 3.14t pypy3.10 pypy3.11`
- Tool: `PyO3/maturin-action@v1` with `--release --out dist`
- Validation: `twine check --strict dist/*`

**Sources**: [.github/workflows/ci.yml:404-517]()

**PGO Build Job** (`build-pgo`):
- Matrix: 4 platforms × 7 Python versions (excluding 3.9 on macOS arm)
- Platforms:
  - `linux`: `ubuntu-latest`
  - `linux_aarch64`: `ubuntu-24.04-arm`
  - `windows`: `windows-latest`
  - `macos`: `macos-latest`
- Custom action: `./.github/actions/build-pgo-wheel`
- Steps:
  1. Install Rust with `llvm-tools` component
  2. Phase 1: Build with profile generation, run benchmarks
  3. Phase 2: Merge profdata, rebuild with profile use

**Sources**: [.github/workflows/ci.yml:518-568]()

**WASM Build Job** (`build-wasm-emscripten`):
- Rust toolchain: `nightly-2025-02-17` with `rust-src` and `wasm32-unknown-emscripten` target
- Emscripten: version 3.1.58 (matches Pyodide platform)
- Build: `make build-wasm` produces wheels for Python 3.12
- Testing: Node.js 18 with Pyodide integration tests via `npm run test`
- Artifact: uploaded as `wasm_wheels` for GitHub release

**Sources**: [.github/workflows/ci.yml:315-364]()

### Test Builds Jobs

**Architecture Testing** (`test-builds-arch`):
- Uses QEMU emulation via `uraimo/run-on-arch-action@v3.0.1`
- Targets: armv7, s390x, ppc64le (ubuntu22.04), aarch64 (alpine_latest)
- Steps:
  1. Download artifacts from build job
  2. Install Python via apt-get (Debian) or apk (Alpine)
  3. Install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
  4. Sync dependencies: `uv sync --frozen --group testing --no-install-project`
  5. Install wheel: `uv pip install pydantic-core --no-index --find-links dist`
  6. Run tests: `uv run pytest --ignore=tests/test_docstrings.py`

**Sources**: [.github/workflows/ci.yml:600-651]()

**OS Testing** (`test-builds-os`):
- Matrix: linux, linux_aarch64, windows, windows_aarch64, macos
- Verifies wheels work on actual hardware (not emulated)
- Downloads all artifacts (both regular and PGO builds)
- Tests installation and runs pytest

**Sources**: [.github/workflows/ci.yml:652-685]()

### Release Process

**Check Job** (`check`):
- Uses `re-actors/alls-green@release/v1` for aggregate status
- Required for branch protection
- Allows `coverage` job to fail (marked as `allowed-failures`)
- Runs always: `if: always()`

**Sources**: [.github/workflows/ci.yml:366-385]()

**Release Job** (`release`):
- Trigger: only on tags (`refs/tags/`)
- Requires: `test-builds-arch`, `test-builds-os`, `build-sdist`, `check` jobs
- Environment: `release` (GitHub environment with protection rules)
- Permissions: `id-token: write` (OIDC), `contents: write` (GitHub Releases)

**Release Steps**:
1. **Version Check**: `uv run .github/check_version.py` validates tag matches package version
2. **Download Artifacts**: all `pypi_files_*` artifacts merged
3. **Integrity Check**: `for whl in dist/*.whl; do unzip -qt "$whl"; done`
4. **PyPI Upload**: `uv publish --trusted-publishing always` (no credentials needed)
5. **WASM Upload**: downloads `wasm_wheels`, uploads to GitHub release via `softprops/action-gh-release@v2`

**Trusted Publishing**:
- Uses OpenID Connect (OIDC) token from GitHub Actions
- No PyPI credentials stored in repository
- Configured at PyPI: https://pypi.org/manage/account/publishing/

**Sources**: [.github/workflows/ci.yml:686-730]()

## Performance Testing

### Benchmarking System

```mermaid
graph TB
    subgraph "Benchmark Execution"
        PYTEST_BENCH["pytest<br/>tests/benchmarks/<br/>--benchmark-only"]
        CODSPEED["CodSpeed instrumentation<br/>pytest-codspeed<br/>--codspeed"]
    end
    
    subgraph "PGO Workflow"
        PGO_GEN["Profile Generation<br/>RUSTFLAGS: -Cprofile-generate<br/>Run benchmarks"]
        PGO_MERGE["Profile Merge<br/>llvm-profdata merge"]
        PGO_USE["Profile Use<br/>RUSTFLAGS: -Cprofile-use<br/>Rebuild with optimization"]
    end
    
    subgraph "CI Integration"
        CODSPEED_CI["codspeed.yml workflow<br/>Python 3.13<br/>ubuntu-22.04"]
        PGO_CI["build-pgo job in ci.yml<br/>7 Python versions<br/>4 platforms"]
    end
    
    subgraph "Results"
        LOCAL["Local benchmarks<br/>pytest-benchmark output<br/>JSON results"]
        CODSPEED_WEB["CodSpeed Dashboard<br/>Performance tracking<br/>Regression detection"]
    end
    
    PYTEST_BENCH --> LOCAL
    PYTEST_BENCH --> PGO_GEN
    PGO_GEN --> PGO_MERGE
    PGO_MERGE --> PGO_USE
    
    CODSPEED --> CODSPEED_CI
    CODSPEED_CI --> CODSPEED_WEB
    
    PGO_USE --> PGO_CI
    PGO_CI -.produces.-> "Optimized release wheels"
    
    style PGO_USE fill:#e1ffe1
    style CODSPEED_WEB fill:#ffe1e1
```

**Sources**: [.github/workflows/codspeed.yml:1-67](), [Makefile:55-64]()

### Local Benchmarking

**pytest-benchmark Configuration**:
- Benchmark directory: `tests/benchmarks/`
- Default: benchmarks disabled (`--benchmark-disable` in pytest addopts)
- Enable: run `pytest tests/benchmarks --benchmark-only`
- Output columns: min, mean, stddev, outliers, rounds, iterations
- Grouping: by `group` attribute
- Warmup: enabled (`--benchmark-warmup on`)

**Benchmark Organization**:
- Tests use `@pytest.mark.benchmark` decorator
- Benchmark fixtures track operations per second
- Results saved to `.benchmark/` directory (gitignored)

**Sources**: [pyproject.toml:120-141]()

### CodSpeed Integration

**Workflow** (codspeed.yml):
- Trigger: push to main, pull requests, workflow_dispatch
- Runner: `ubuntu-22.04` (stable kernel for consistent performance)
- Python: 3.13
- Environment: `UV_FROZEN=true`, `UV_PYTHON=3.13`

**Build Process**:
1. Install dependencies: `uv sync --group testing`
2. Adjust packages: `uv pip uninstall pytest-speed`, `uv pip install pytest-benchmark==4.0.0 pytest-codspeed`
3. Build PGO wheel: uses `./.github/actions/build-pgo-wheel` custom action
4. Environment variables:
   - `CARGO_PROFILE_RELEASE_DEBUG: "line-tables-only"` (preserve line info)
   - `CARGO_PROFILE_RELEASE_STRIP: false` (keep debug symbols)

**Execution**:
- Action: `CodSpeedHQ/action@v4` with `mode: instrumentation`
- Command: `uv run --group=codspeed pytest tests/benchmarks/ --codspeed`
- Results: automatically uploaded to CodSpeed dashboard

**Sources**: [.github/workflows/codspeed.yml:1-67]()

### PGO Optimization Process

**Profile-Guided Optimization Workflow**:

1. **Profile Generation Phase**:
   ```bash
   RUSTFLAGS='-Cprofile-generate=$(PROFDATA)' maturin develop --release
   pytest tests/benchmarks
   ```
   - Creates temporary directory for `.profraw` files
   - Executes benchmarks to generate runtime profile
   - Captures hot paths, branch predictions, cache patterns

2. **Profile Merging**:
   ```bash
   $(LLVM_PROFDATA) merge -o $(PROFDATA)/merged.profdata $(PROFDATA)
   ```
   - Locates `llvm-profdata` tool from Rust toolchain
   - Merges all `.profraw` files into single `.profdata` file
   - Resolves `llvm-profdata` path: `$RUSTUP_HOME/toolchains/$RUSTUP_TOOLCHAIN/lib/rustlib/$(rustc -Vv | grep host)/bin/llvm-profdata`

3. **Optimized Compilation**:
   ```bash
   RUSTFLAGS='-Cprofile-use=$(PROFDATA)/merged.profdata' maturin develop --release
   ```
   - Recompiles with profile data
   - Compiler applies optimizations:
     - Inline hot functions
     - Optimize branch predictions
     - Improve instruction cache locality
     - Dead code elimination for cold paths

**Performance Impact**:
- Typical speedup: 10-20% over non-PGO release builds
- Most benefit in validators with complex branching
- Used for all official PyPI releases

**Sources**: [Makefile:55-64](), [.github/workflows/ci.yml:518-568]()

### Rust Benchmarks

**Cargo Bench Workflow**:
- Job: `bench` in ci.yml
- Rust toolchain: nightly (required for `#[bench]` attribute)
- Command: `cargo bench`
- Setup: installs `typing_extensions` for Python integration

**Benchmark Organization**:
- Located in Rust source with `#[bench]` attributes
- Measures core validation/serialization performance
- Independent of Python overhead

**Sources**: [.github/workflows/ci.yml:294-314]()

## Development Workflow Summary

**Typical Development Cycle**:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant UV as uv
    participant Maturin as maturin
    participant Cargo as cargo
    participant PyTest as pytest
    
    Dev->>Make: make install
    Make->>UV: uv sync --group all
    UV-->>Make: Dependencies installed
    Make->>Dev: pre-commit hooks installed
    
    Dev->>Make: make build-dev
    Make->>Maturin: maturin develop --uv
    Maturin->>Cargo: cargo build
    Cargo-->>Maturin: _pydantic_core.so
    Maturin-->>Make: Extension installed
    
    Dev->>Make: make test
    Make->>PyTest: uv run pytest
    PyTest-->>Make: Test results
    
    Dev->>Make: make lint
    Make->>Make: ruff + mypy + clippy
    Make-->>Dev: Lint results
    
    Dev->>Dev: Edit code
    Dev->>Make: make all
    Make->>Make: format + build + lint + test
    Make-->>Dev: All checks passed
```

**Quick Reference Commands**:

| Command | Purpose | Time |
|---------|---------|------|
| `make install` | Initial setup | ~2 min |
| `make build-dev` | Fast debug build | ~30 sec |
| `make build-prod` | Optimized build | ~5 min |
| `make build-pgo` | PGO optimized | ~10 min |
| `make test` | Run all tests | ~2 min |
| `make lint` | Check code quality | ~30 sec |
| `make all` | Format + build + lint + test | ~3 min |
| `make clean` | Remove artifacts | ~5 sec |

**Sources**: [Makefile:1-138]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [README.md](README.md)
- [build.rs](build.rs)
- [pyproject.toml](pyproject.toml)
- [tests/test_docstrings.py](tests/test_docstrings.py)
- [uv.lock](uv.lock)

</details>



This document describes the build system, local development setup, and testing infrastructure for pydantic-core. It covers the hybrid Rust/Python build process using `maturin`, the `make` targets for common development tasks, and the testing frameworks for both Rust and Python code.

For information about specialized build variants (PGO, coverage, WASM), see [Build Variants](#8.2). For CI/CD workflows and release processes, see [CI/CD Pipeline](#8.3).

## Build System Overview

pydantic-core uses a hybrid build system that compiles Rust code into a Python extension module and packages it with pure Python modules. The build process coordinates three main tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **maturin** | Rust-Python bridge, builds extension module | [pyproject.toml:96-99]() |
| **cargo** | Rust compilation and dependency management | [Cargo.toml:1-107]() |
| **uv** | Python dependency management | [pyproject.toml:167-171]() |

```mermaid
graph TB
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml<br/>Build backend: maturin"]
        CARGO["Cargo.toml<br/>Rust dependencies"]
        BUILD_RS["build.rs<br/>Compile-time config"]
        UV_LOCK["uv.lock<br/>Python dependencies"]
    end
    
    subgraph "Build Process"
        UV["uv<br/>Python deps"]
        MATURIN["maturin develop/build<br/>Hybrid builder"]
        CARGO_BUILD["cargo build<br/>Rust compiler"]
    end
    
    subgraph "Build Artifacts"
        SO["_pydantic_core.so<br/>Extension module"]
        PY_FILES["Python source files<br/>python/pydantic_core/"]
        WHEEL["Wheel package<br/>.whl file"]
    end
    
    PYPROJECT --> MATURIN
    CARGO --> CARGO_BUILD
    BUILD_RS --> CARGO_BUILD
    UV_LOCK --> UV
    
    UV --> MATURIN
    CARGO_BUILD --> MATURIN
    
    MATURIN --> SO
    MATURIN --> WHEEL
    PY_FILES --> WHEEL
```

**Build System Architecture**

Sources: [pyproject.toml:1-99](), [Cargo.toml:1-107](), [Makefile:1-138]()

### Build Backend Configuration

The [pyproject.toml:1-3]() specifies `maturin>=1.9.4,<2` as the PEP 517 build backend. The maturin configuration at [pyproject.toml:96-99]() sets:

- `python-source = "python"` - Pure Python files location
- `module-name = "pydantic_core._pydantic_core"` - Extension module name
- `bindings = 'pyo3'` - PyO3 FFI bindings

### Rust Build Configuration

The [Cargo.toml:1-107]() defines the Rust package and its dependencies:

- **Package**: `pydantic-core` version `2.41.5`, edition `2021`, MSRV `1.75`
- **Library type**: [Cargo.toml:51-53]() `crate-type = ["cdylib", "rlib"]`
  - `cdylib` - Dynamic library for Python extension
  - `rlib` - Rust library for cargo test
- **Key dependencies**: [Cargo.toml:27-49]()
  - `pyo3 = { version = "0.26", features = ["generate-import-lib", "num-bigint", "py-clone"] }`
  - `jiter = { version = "0.11.1", features = ["python"] }`
  - `serde = { version = "1.0.219", features = ["derive"] }`
  - `serde_json = { version = "1.0.145", features = ["arbitrary_precision"] }`
- **Build dependencies**: [Cargo.toml:74-77]()
  - `version_check = "0.9.5"` - Rust version detection
  - `pyo3-build-config = { version = "0.26" }` - PyO3 build configuration

The [build.rs:1-16]() script runs at compile time to:
- Configure PyO3 via `pyo3_build_config::use_pyo3_cfgs()`
- Detect coverage attribute support
- Detect profile-guided optimization flags
- Set environment variables for conditional compilation

Sources: [Cargo.toml:1-107](), [build.rs:1-16](), [pyproject.toml:96-99]()

## Development Environment Setup

### Initial Installation

The [Makefile:17-20]() provides the `install` target for setting up a complete development environment:

```bash
make install
```

This executes:
1. `uv sync --frozen --group all` - Installs all dependency groups from [uv.lock:1-11]()
2. `uv run pre-commit install --install-hooks` - Sets up pre-commit hooks

The [pyproject.toml:50-94]() defines dependency groups:

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| `dev` | Core development | `maturin` |
| `testing` | Test execution | `pytest`, `hypothesis`, `coverage`, `dirty-equals` |
| `linting` | Code quality | `ruff`, `mypy`, `pyright`, `pre-commit` |
| `wasm` | WebAssembly build | `ruff` |
| `codspeed` | Performance benchmarking | `pytest-codspeed` |

### UV Configuration

The [pyproject.toml:167-171]() configures `uv`:
- `package = false` - Prevents automatic building (requires explicit `make` commands)
- `required-version = '>=0.7.2'` - Minimum uv version

Sources: [Makefile:17-20](), [pyproject.toml:50-94](), [pyproject.toml:167-171]()

## Building the Package

### Development Build

The [Makefile:35-38]() `build-dev` target creates an unoptimized build for fast iteration:

```bash
make build-dev
```

This executes:
1. `rm -f python/pydantic_core/*.so` - Removes existing extension modules
2. `uv run maturin develop --uv` - Builds and installs in development mode

Development builds use default cargo profile (debug mode) with:
- No optimizations
- Debug symbols included
- Fast compilation time (~30 seconds on typical hardware)

### Production Build

The [Makefile:40-43]() `build-prod` target creates an optimized release build:

```bash
make build-prod
```

This executes:
- `uv run maturin develop --uv --release` - Builds with `--release` flag

Release builds use [Cargo.toml:55-58]() profile settings:
- `lto = "fat"` - Link-time optimization across all crates
- `codegen-units = 1` - Single codegen unit for maximum optimization
- `strip = true` - Strips debug symbols

### Profiling Build

The [Makefile:45-48]() `build-profiling` target creates a build for performance profiling:

```bash
make build-profiling
```

Uses the [Cargo.toml:66-69]() profiling profile:
- `inherits = "release"` - Based on release optimizations
- `debug = true` - Includes debug info for profilers
- `strip = false` - Keeps symbols for stack traces

```mermaid
graph LR
    subgraph "Build Targets"
        DEV["make build-dev"]
        PROD["make build-prod"]
        PROF["make build-profiling"]
        COV["make build-coverage"]
        PGO["make build-pgo"]
    end
    
    subgraph "Cargo Profiles"
        DEBUG["debug<br/>No optimization"]
        RELEASE["release<br/>lto=fat,codegen-units=1"]
        PROFILING["profiling<br/>release+debug=true"]
        INSTRUMENT["release<br/>RUSTFLAGS=-C instrument-coverage"]
        PGO_PROF["Two-phase build<br/>profile-generate→profile-use"]
    end
    
    subgraph "Artifacts"
        SO_DEV["_pydantic_core.so<br/>~15MB unoptimized"]
        SO_PROD["_pydantic_core.so<br/>~5MB optimized"]
        SO_PROF["_pydantic_core.so<br/>~8MB with symbols"]
        SO_COV["_pydantic_core.so<br/>Instrumented"]
        SO_PGO["_pydantic_core.so<br/>PGO optimized"]
    end
    
    DEV --> DEBUG
    PROD --> RELEASE
    PROF --> PROFILING
    COV --> INSTRUMENT
    PGO --> PGO_PROF
    
    DEBUG --> SO_DEV
    RELEASE --> SO_PROD
    PROFILING --> SO_PROF
    INSTRUMENT --> SO_COV
    PGO_PROF --> SO_PGO
```

**Build Target Flow and Artifacts**

Sources: [Makefile:35-64](), [Cargo.toml:55-69]()

## Testing

### Python Tests

The primary test suite uses pytest with configuration in [pyproject.toml:120-140]():

```bash
make test
```

This executes `uv run pytest` which:
- Discovers tests in [pyproject.toml:121]() `testpaths = 'tests'`
- Applies timeout of [pyproject.toml:129]() `timeout = 30` seconds per test
- Uses [pyproject.toml:130]() `xfail_strict = true` - Treats unexpected passes as failures

#### Test Configuration

Key pytest options from [pyproject.toml:132-140]():
- `--benchmark-columns min,mean,stddev,outliers,rounds,iterations` - Benchmark reporting
- `--benchmark-group-by group` - Groups benchmark results
- `--benchmark-warmup on` - Runs warmup iterations
- `--benchmark-disable` - Disabled by default (enabled by benchmark commands)

#### Test Dependencies

From [pyproject.toml:52-74]() testing group:

| Package | Purpose |
|---------|---------|
| `pytest` | Test framework |
| `pytest-mock` | Mock fixtures |
| `pytest-timeout` | Test timeouts |
| `pytest-speed` | Speed annotations |
| `pytest-run-parallel` | Parallel execution |
| `pytest-examples` | Docstring example testing |
| `hypothesis` | Property-based testing |
| `dirty-equals` | Flexible assertions |
| `coverage` | Code coverage |

#### Docstring Tests

The [tests/test_docstrings.py:1-39]() runs pytest-examples on documentation:
- Tests examples in [tests/test_docstrings.py:16]() `python/pydantic_core/core_schema.py`
- Tests examples in [tests/test_docstrings.py:30]() `README.md`
- Skipped on [tests/test_docstrings.py:15]() non-Linux/macOS platforms

### Rust Tests

Cargo test runs unit and integration tests in the Rust codebase:

```bash
cargo test
```

The [Cargo.toml:71-72]() includes dev-dependencies:
- `pyo3 = { version = "0.26", features = ["auto-initialize"] }` - Auto-initializes Python interpreter for tests

### Coverage Testing

The [Makefile:104-111]() `testcov` target generates coverage reports:

```bash
make testcov
```

Execution flow:
1. [Makefile:105]() `build-coverage` - Builds with [Makefile:51-53]() `RUSTFLAGS='-C instrument-coverage'`
2. [Makefile:108]() `coverage run -m pytest` - Runs tests with Python coverage
3. [Makefile:109]() `coverage report` - Displays coverage summary
4. [Makefile:110]() `coverage html -d htmlcov/python` - Generates Python HTML report
5. [Makefile:111]() `coverage-prepare html python/pydantic_core/*.so` - Generates Rust HTML report

Coverage configuration from [pyproject.toml:142-153]():
- Source: [pyproject.toml:143]() `source = ['pydantic_core']`
- Branch coverage: [pyproject.toml:144]() `branch = true`
- Precision: [pyproject.toml:147]() `precision = 2`
- Exclusions: [pyproject.toml:148-153]() `pragma: no cover`, `TYPE_CHECKING`, `@overload`

```mermaid
graph TB
    subgraph "Test Execution"
        MAKE_TEST["make test"]
        CARGO_TEST["cargo test"]
        MAKE_TESTCOV["make testcov"]
    end
    
    subgraph "Test Frameworks"
        PYTEST["pytest<br/>Python test runner"]
        CARGO_TEST_BIN["cargo test<br/>Rust test runner"]
        COVERAGE["coverage<br/>Python coverage"]
        COV_PREPARE["coverage-prepare<br/>Rust coverage"]
    end
    
    subgraph "Test Sources"
        TESTS_PY["tests/**/*.py<br/>Python tests"]
        TESTS_RS["src/**/tests<br/>Rust unit tests"]
        DOCTESTS["core_schema.py<br/>Docstring examples"]
    end
    
    subgraph "Test Reports"
        PYTEST_OUT["pytest output<br/>Pass/fail results"]
        CARGO_OUT["cargo test output<br/>Rust test results"]
        COV_HTML["htmlcov/<br/>Coverage reports"]
    end
    
    MAKE_TEST --> PYTEST
    CARGO_TEST --> CARGO_TEST_BIN
    MAKE_TESTCOV --> COVERAGE
    MAKE_TESTCOV --> COV_PREPARE
    
    PYTEST --> TESTS_PY
    PYTEST --> DOCTESTS
    CARGO_TEST_BIN --> TESTS_RS
    COVERAGE --> TESTS_PY
    COV_PREPARE --> TESTS_RS
    
    PYTEST --> PYTEST_OUT
    CARGO_TEST_BIN --> CARGO_OUT
    COVERAGE --> COV_HTML
    COV_PREPARE --> COV_HTML
```

**Test Execution Architecture**

Sources: [Makefile:100-111](), [pyproject.toml:120-153](), [tests/test_docstrings.py:1-39]()

## Quality Checks

### Python Linting

The [Makefile:79-84]() `lint-python` target runs multiple checks:

```bash
make lint-python
```

Executes:
1. [Makefile:81]() `uv run ruff check $(sources)` - Linting with ruff
2. [Makefile:82]() `uv run ruff format --check $(sources)` - Format checking
3. [Makefile:83]() `uv run griffe dump -f -d google -LWARNING -o/dev/null python/pydantic_core` - API documentation validation
4. [Makefile:84]() `$(mypy-stubtest)` - Type stub validation

The [Makefile:2]() defines `sources = python/pydantic_core tests wasm-preview/run_tests.py`

Ruff configuration from [pyproject.toml:101-118]():
- Line length: [pyproject.toml:102]() `line-length = 120`
- Target: [pyproject.toml:103]() `target-version = 'py39'`
- Rules: [pyproject.toml:106]() `extend-select = ['Q', 'RUF100', 'C90', 'I', 'UP']`
- Quotes: [pyproject.toml:110]() `inline-quotes = 'single'`

### Rust Linting

The [Makefile:86-91]() `lint-rust` target runs Rust checks:

```bash
make lint-rust
```

Executes:
1. [Makefile:88-89]() `cargo fmt --all -- --check` - Format checking
2. [Makefile:90-91]() `cargo clippy --tests -- -D warnings` - Linting with clippy

Clippy configuration from [Cargo.toml:79-106]():
- Warnings: [Cargo.toml:80-81]() `dbg_macro = "warn"`, `print_stdout = "warn"`
- Pedantic: [Cargo.toml:85]() `pedantic = { level = "warn", priority = -1 }`
- Allowances: [Cargo.toml:86-106]() 21 pedantic lints explicitly allowed

### Type Checking

The [Makefile:96-98]() `pyright` target runs static type checking:

```bash
make pyright
```

Configuration from [pyproject.toml:160-162]():
- Include: [pyproject.toml:161]() `['python/pydantic_core', 'tests/test_typing.py']`
- Reports: [pyproject.toml:162]() `reportUnnecessaryTypeIgnoreComment = true`

### Formatting

The [Makefile:73-77]() `format` target auto-formats code:

```bash
make format
```

Executes:
1. [Makefile:75]() `uv run ruff check --fix $(sources)` - Auto-fix Python issues
2. [Makefile:76]() `uv run ruff format $(sources)` - Format Python code
3. [Makefile:77]() `cargo fmt` - Format Rust code

Sources: [Makefile:73-98](), [pyproject.toml:101-118](), [pyproject.toml:160-162](), [Cargo.toml:79-106]()

## Common Development Workflows

### Standard Development Cycle

The [Makefile:113-114]() `all` target runs the standard CI checks locally:

```bash
make all
```

Executes in sequence:
1. `format` - Auto-format all code
2. `build-dev` - Build development version
3. `lint` - Run all linters
4. `test` - Run all tests

### Clean Build Artifacts

The [Makefile:116-130]() `clean` target removes all build artifacts:

```bash
make clean
```

Removes:
- [Makefile:118]() `__pycache__` directories
- [Makefile:119]() `*.py[co]` compiled Python files
- [Makefile:120-121]() Temporary files (`*~`, `.*~`)
- [Makefile:122]() `.cache` directory
- [Makefile:123]() `htmlcov` coverage reports
- [Makefile:124]() `.pytest_cache` pytest cache
- [Makefile:125]() `*.egg-info` package metadata
- [Makefile:126-127]() `.coverage` files
- [Makefile:128]() `build` directory
- [Makefile:129]() `perf.data*` profiling data
- [Makefile:130]() `python/pydantic_core/*.so` extension modules

### Makefile Target Reference

```mermaid
graph TB
    subgraph "Entry Points"
        ALL["all<br/>Complete CI check"]
        INSTALL["install<br/>Setup environment"]
        CLEAN["clean<br/>Remove artifacts"]
    end
    
    subgraph "Build Targets"
        BUILD_DEV["build-dev<br/>Fast iteration"]
        BUILD_PROD["build-prod<br/>Optimized"]
        BUILD_PROF["build-profiling<br/>With symbols"]
        BUILD_COV["build-coverage<br/>Instrumented"]
        BUILD_PGO["build-pgo<br/>Two-phase PGO"]
        BUILD_WASM["build-wasm<br/>Emscripten target"]
    end
    
    subgraph "Test Targets"
        TEST["test<br/>Run pytest"]
        TESTCOV["testcov<br/>Coverage report"]
    end
    
    subgraph "Quality Targets"
        FORMAT["format<br/>Auto-format"]
        LINT["lint<br/>Python + Rust"]
        LINT_PY["lint-python<br/>ruff + mypy"]
        LINT_RS["lint-rust<br/>clippy + fmt"]
        PYRIGHT["pyright<br/>Type checking"]
    end
    
    ALL --> FORMAT
    ALL --> BUILD_DEV
    ALL --> LINT
    ALL --> TEST
    
    LINT --> LINT_PY
    LINT --> LINT_RS
    
    TESTCOV --> BUILD_COV
    TESTCOV --> TEST
```

**Makefile Target Dependency Graph**

Sources: [Makefile:1-138]()

## Environment Variables and Configuration

### Cargo Environment

The [Makefile:6-8]() sets `CARGO_TERM_COLOR`:
```makefile
export CARGO_TERM_COLOR=$(shell (test -t 0 && echo "always") || echo "auto")
```

Enables color output in CI environments where TTY detection fails.

### Maturin Detection

The [Makefile:9-11]() checks for maturin in virtual environment:
```makefile
USE_MATURIN = $(shell [ "$$VIRTUAL_ENV" != "" ] && (which maturin))
```

Determines whether to use maturin directly or through uv.

### Build Script Configuration

The [build.rs:1-16]() configures compile-time settings:

- [build.rs:2]() `pyo3_build_config::use_pyo3_cfgs()` - Enables PyO3 conditional compilation
- [build.rs:3-5]() Coverage attribute detection:
  ```rust
  if let Some(true) = version_check::supports_feature("coverage_attribute") {
      println!("cargo:rustc-cfg=has_coverage_attribute");
  }
  ```
- [build.rs:8-13]() PGO detection:
  ```rust
  if std::env::var("RUSTFLAGS")
      .unwrap_or_default()
      .contains("-Cprofile-use=")
  {
      println!("cargo:rustc-cfg=specified_profile_use");
  }
  ```

Sources: [Makefile:6-11](), [build.rs:1-16]()

## Troubleshooting Common Build Issues

### Extension Module Not Found

**Symptom**: `ImportError: cannot import name '_pydantic_core'`

**Solution**: Rebuild the extension module:
```bash
rm python/pydantic_core/*.so
make build-dev
```

### Rust Compilation Errors

**Symptom**: Cargo compilation fails with MSRV errors

**Solution**: Check Rust version meets [Cargo.toml:25]() `rust-version = "1.75"` requirement:
```bash
rustc --version
rustup update stable
```

### PyO3 Configuration Issues

**Symptom**: `pyo3-build-config` errors during build

**Solution**: Ensure Python development headers are installed and `PYTHON_SYS_EXECUTABLE` is set if needed:
```bash
# Ubuntu/Debian
sudo apt-get install python3-dev

# macOS
brew install python@3.11
```

### UV Sync Failures

**Symptom**: `uv sync` fails with dependency resolution errors

**Solution**: Rebuild lock file:
```bash
make rebuild-lockfiles
```

This executes [Makefile:22-24]() `uv lock --upgrade`.

Sources: [Makefile:35-38](), [Cargo.toml:25](), [Makefile:22-24]()

---

# Page: Build Variants

# Build Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [build.rs](build.rs)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the different build configurations available for pydantic-core. Each build variant serves a specific purpose in the development lifecycle, from rapid local iteration to optimized production releases. For information about the overall build system and CI/CD pipeline, see [Building and Testing](#8.1) and [CI/CD Pipeline](#8.3).

## Overview

pydantic-core supports six primary build variants, each optimized for different use cases. These variants are configured through `maturin` commands and Rust compiler flags (`RUSTFLAGS`), producing binary wheels with different performance characteristics and instrumentation.

```mermaid
graph TD
    SOURCE["Source Code<br/>Rust + Python"]
    
    DEV["build-dev<br/>Fast iteration<br/>Debug symbols"]
    PROD["build-prod<br/>Release optimized<br/>No debug info"]
    PROF["build-profiling<br/>Profiling symbols<br/>Limited optimization"]
    COV["build-coverage<br/>Coverage instrumentation<br/>Release mode"]
    PGO["build-pgo<br/>Two-phase PGO<br/>Maximum performance"]
    WASM["build-wasm<br/>WebAssembly target<br/>Emscripten"]
    
    SOURCE --> DEV
    SOURCE --> PROD
    SOURCE --> PROF
    SOURCE --> COV
    SOURCE --> PGO
    SOURCE --> WASM
    
    DEV --> LOCAL_DEV["Local Development<br/>CI Testing"]
    PROD --> MANUAL["Manual Testing<br/>Non-PGO platforms"]
    PROF --> PERF_ANALYSIS["Performance Analysis<br/>Flamegraphs"]
    COV --> COVERAGE_REPORT["Coverage Reports<br/>Codecov"]
    PGO --> PYPI["PyPI Release<br/>x86_64, aarch64, windows"]
    WASM --> GITHUB_RELEASE["GitHub Releases<br/>Pyodide/Browser"]
```

**Sources:** [Makefile:35-71](), [.github/workflows/ci.yml:1-730]()

## Build Variant Comparison

| Variant | Optimization | Debug Info | Instrumentation | Use Case | Build Time |
|---------|--------------|------------|-----------------|----------|------------|
| `build-dev` | None | Full | None | Local development, CI tests | Fastest |
| `build-prod` | Full | None | None | Manual testing, non-PGO platforms | Fast |
| `build-profiling` | Partial | Profiling | None | Performance profiling | Fast |
| `build-coverage` | Full | Line tables | Coverage | Test coverage analysis | Medium |
| `build-pgo` | Full + PGO | None | Profile-guided | Production releases | Slowest (2-phase) |
| `build-wasm` | Full | None | None | Browser/Pyodide | Medium |

**Sources:** [Makefile:35-71](), [pyproject.toml:1-172]()

## Development Build

The development build (`build-dev`) is optimized for fast iteration during local development. It compiles without optimizations and includes full debug symbols.

### Configuration

```bash
# Makefile command
make build-dev

# Underlying command
maturin develop --uv
```

This build uses Rust's default debug profile, which:
- Compiles significantly faster than release builds
- Includes debug assertions
- Preserves full symbol information
- Disables most optimizations

### Usage in CI

The development build is used in multiple CI workflows for testing:

```mermaid
graph LR
    TEST_PYTHON["test-python job"]
    TEST_OS["test-os job"]
    TEST_DEBUG["test-debug job"]
    LINT["lint job"]
    
    BUILD_DEV["build-dev target"]
    
    TEST_PYTHON --> BUILD_DEV
    TEST_DEBUG --> BUILD_DEV
    LINT --> BUILD_DEV
    TEST_OS --> INSTALL["uv pip install -e ."]
    
    BUILD_DEV --> PYTEST["pytest tests"]
    INSTALL --> PYTEST
```

**Sources:** [Makefile:35-38](), [.github/workflows/ci.yml:60-216](), [.github/workflows/ci.yml:260-293]()

## Production Build

The production build (`build-prod`) applies full release optimizations without additional instrumentation. This is used for manual testing and on platforms where PGO builds are not produced.

### Configuration

```bash
# Makefile command
make build-prod

# Underlying command
maturin develop --uv --release
```

The `--release` flag activates Cargo's release profile with:
- Level 3 optimizations (`opt-level = 3`)
- Link-time optimization (LTO)
- Codegen units = 1 for better optimization
- No debug assertions

### Difference from PGO Build

While both use release mode, the production build lacks profile-guided optimizations. PGO builds analyze actual runtime behavior to make better inlining and branch prediction decisions, typically yielding 10-30% better performance for validation-heavy workloads.

**Sources:** [Makefile:40-43](), [Cargo.toml profile configuration (not shown)]()

## Profiling Build

The profiling build (`build-profiling`) uses a custom Cargo profile that balances performance with profiling symbol retention. This enables performance analysis tools like `perf`, `flamegraph`, and `py-spy` to provide accurate call stacks and timing information.

### Configuration

```bash
# Makefile command
make build-profiling

# Underlying command
maturin develop --uv --profile profiling
```

The profiling profile (defined in `Cargo.toml`) typically includes:
- Partial optimizations (opt-level = 2 or 3)
- Debug symbols enabled (`debug = true`)
- Frame pointers preserved for stack unwinding

### Use Cases

This build is used for:
- Identifying performance bottlenecks with `perf record`
- Generating flamegraphs from Python or Rust code
- Profiling with sampling profilers that need symbol information

**Sources:** [Makefile:45-48]()

## Coverage Build

The coverage build (`build-coverage`) instruments the Rust code for LLVM-based coverage collection. Despite being a release build, it includes line-level coverage instrumentation that tracks which code paths are executed during tests.

### Configuration

```bash
# Makefile command
make build-coverage

# Underlying command with RUSTFLAGS
RUSTFLAGS='-C instrument-coverage' maturin develop --uv --release
```

### Two-Component Coverage System

pydantic-core's coverage system tracks both Python and Rust code:

```mermaid
graph TB
    subgraph "Coverage Build Process"
        RUSTFLAGS["-C instrument-coverage"]
        MATURIN["maturin develop<br/>--release"]
        RUSTFLAGS --> MATURIN
    end
    
    subgraph "Test Execution"
        PYTEST["pytest with<br/>coverage run"]
        CARGO_LLVM_COV["cargo llvm-cov"]
        
        PYTEST --> PY_COVERAGE["Python coverage data<br/>.coverage"]
        CARGO_LLVM_COV --> RUST_COVERAGE["Rust coverage data<br/>*.profraw"]
    end
    
    subgraph "Report Generation"
        PY_COVERAGE --> COV_XML["coverage xml"]
        RUST_COVERAGE --> LLVM_CODECOV["llvm-cov --codecov"]
        
        COV_XML --> PYTHON_XML["coverage.xml"]
        LLVM_CODECOV --> RUST_JSON["codecov.json"]
        
        PYTHON_XML --> CODECOV_UPLOAD["Upload to Codecov"]
        RUST_JSON --> CODECOV_UPLOAD
    end
    
    MATURIN --> PYTEST
    MATURIN --> CARGO_LLVM_COV
```

### CI Workflow

The coverage job in CI performs the following steps:

1. Install `cargo-llvm-cov` tool for Rust coverage
2. Set up coverage environment variables with `cargo llvm-cov show-env`
3. Build with coverage instrumentation
4. Run tests with Python coverage and Rust profiling active
5. Generate separate reports for Python and Rust
6. Upload both to Codecov

**Sources:** [Makefile:50-53](), [.github/workflows/ci.yml:16-59](), [build.rs:1-16]()

## Profile-Guided Optimization (PGO) Build

The PGO build is a two-phase process that uses runtime profiling data to optimize the final binary. This is the build variant used for PyPI releases on major platforms (Linux x86_64/aarch64, macOS x86_64/arm64, Windows x86_64/arm64).

### Two-Phase Build Process

```mermaid
graph TB
    subgraph "Phase 1: Profile Generation"
        SOURCE1["Source Code"]
        RUSTFLAGS_GEN["-Cprofile-generate<br/>PROFDATA=/tmp/pgo-data"]
        BUILD1["maturin develop<br/>--release"]
        INSTRUMENTED["Instrumented Binary<br/>with profiling hooks"]
        
        SOURCE1 --> RUSTFLAGS_GEN
        RUSTFLAGS_GEN --> BUILD1
        BUILD1 --> INSTRUMENTED
    end
    
    subgraph "Profile Collection"
        INSTRUMENTED --> BENCHMARKS["pytest tests/benchmarks"]
        BENCHMARKS --> PROFRAW["*.profraw files<br/>in PROFDATA dir"]
    end
    
    subgraph "Profile Merge"
        PROFRAW --> LLVM_PROFDATA["llvm-profdata merge"]
        LLVM_PROFDATA --> MERGED["merged.profdata"]
    end
    
    subgraph "Phase 2: Optimized Build"
        SOURCE2["Source Code"]
        RUSTFLAGS_USE["-Cprofile-use<br/>merged.profdata"]
        BUILD2["maturin develop<br/>--release"]
        OPTIMIZED["PGO-optimized Binary<br/>faster validation"]
        
        SOURCE2 --> RUSTFLAGS_USE
        MERGED --> RUSTFLAGS_USE
        RUSTFLAGS_USE --> BUILD2
        BUILD2 --> OPTIMIZED
    end
```

### Makefile Implementation

The local PGO build is orchestrated by the Makefile:

```bash
build-pgo:
    # Clean previous builds
    @rm -f python/pydantic_core/*.so
    
    # Create temporary directory for profile data
    $(eval PROFDATA := $(shell mktemp -d))
    
    # Phase 1: Build with profile generation
    RUSTFLAGS='-Cprofile-generate=$(PROFDATA)' \
        maturin develop --uv --release
    
    # Run benchmarks to collect profile data
    pytest tests/benchmarks
    
    # Find llvm-profdata tool
    $(eval LLVM_PROFDATA := $(shell rustup run stable bash -c \
        'echo $$RUSTUP_HOME/toolchains/$$RUSTUP_TOOLCHAIN/lib/rustlib/\
        $$(rustc -Vv | grep host | cut -d " " -f 2)/bin/llvm-profdata'))
    
    # Merge profile data
    $(LLVM_PROFDATA) merge -o $(PROFDATA)/merged.profdata $(PROFDATA)
    
    # Phase 2: Rebuild with profile-use
    RUSTFLAGS='-Cprofile-use=$(PROFDATA)/merged.profdata' \
        maturin develop --uv --release
    
    # Cleanup temporary directory
    @rm -rf $(PROFDATA)
```

### CI PGO Build

The CI system uses a dedicated GitHub Action for PGO builds that handles the two-phase process and produces wheels:

```mermaid
graph TB
    TRIGGER["CI Trigger<br/>main push or tag"]
    
    subgraph "PGO Matrix"
        LINUX_X64["Linux x86_64<br/>ubuntu-latest"]
        LINUX_ARM["Linux aarch64<br/>ubuntu-24.04-arm"]
        MACOS["macOS arm64<br/>macos-latest"]
        WINDOWS["Windows x86_64<br/>windows-latest"]
    end
    
    subgraph "build-pgo-wheel Action"
        SETUP["Setup Rust<br/>with llvm-tools"]
        PHASE1["Phase 1: Generate"]
        COLLECT["Run benchmarks"]
        MERGE["Merge profiles"]
        PHASE2["Phase 2: Build wheel"]
    end
    
    TRIGGER --> LINUX_X64
    TRIGGER --> LINUX_ARM
    TRIGGER --> MACOS
    TRIGGER --> WINDOWS
    
    LINUX_X64 --> SETUP
    LINUX_ARM --> SETUP
    MACOS --> SETUP
    WINDOWS --> SETUP
    
    SETUP --> PHASE1
    PHASE1 --> COLLECT
    COLLECT --> MERGE
    MERGE --> PHASE2
    
    PHASE2 --> WHEELS["PGO-optimized wheels<br/>for PyPI"]
```

### Platform Coverage

PGO builds are produced for:
- **Linux**: x86_64, aarch64 (manylinux and musllinux)
- **macOS**: x86_64, arm64 (3.10-3.14, 3.14t)
- **Windows**: x86_64, arm64 (3.9-3.14, 3.14t)

Python versions 3.9-3.14 and 3.14t (free-threaded) are built for most platforms.

**Sources:** [Makefile:55-64](), [.github/workflows/ci.yml:518-567](), [build.rs:8-14]()

## WebAssembly (WASM) Build

The WASM build targets the `wasm32-unknown-emscripten` platform, enabling pydantic-core to run in browser environments via Pyodide. This build requires the Emscripten SDK and produces wheels compatible with the Pyodide Python distribution.

### Configuration

```bash
# Makefile command
make build-wasm

# Underlying command
maturin build --release \
    --target wasm32-unknown-emscripten \
    --out dist \
    -i 3.12
```

### Build Environment

The WASM build requires specific toolchain versions:

```mermaid
graph LR
    subgraph "Toolchain Setup"
        RUST["Rust nightly<br/>nightly-2025-02-17"]
        RUST_SRC["rust-src component"]
        EMSCRIPTEN["Emscripten 3.1.58"]
        
        RUST --> RUST_SRC
        RUST --> WASM_TARGET["wasm32-unknown-emscripten"]
    end
    
    subgraph "Build Process"
        SOURCE["Rust + Python Source"]
        MATURIN["maturin build"]
        WHEEL["WASM wheel<br/>*.whl"]
        
        SOURCE --> MATURIN
        WASM_TARGET --> MATURIN
        EMSCRIPTEN --> MATURIN
        MATURIN --> WHEEL
    end
    
    subgraph "Testing"
        WHEEL --> NODE["Node.js + Pyodide"]
        NODE --> TESTS["npm run test"]
    end
```

### Emscripten Version Constraint

The Emscripten version must match the version used to build Pyodide. This is verified by checking `node_modules/pyodide/pyodide-lock.json`:

```bash
# Extract Pyodide's platform info
cat node_modules/pyodide/pyodide-lock.json | jq .info.platform
# Returns: "Emscripten 3.1.58"
```

### CI Workflow

The WASM build in CI:

1. Installs Rust nightly with `wasm32-unknown-emscripten` target
2. Sets up Emscripten SDK 3.1.58
3. Builds WASM wheel with `maturin`
4. Tests the wheel with Node.js and Pyodide
5. Uploads wheel as artifact (not to PyPI)
6. Attaches wheel to GitHub Releases

**Sources:** [Makefile:67-71](), [.github/workflows/ci.yml:315-363]()

## Build Script Configuration

The `build.rs` script runs at compile time to configure conditional compilation features based on the build environment.

### Feature Detection

```rust
fn main() {
    // Configure PyO3 bindings
    pyo3_build_config::use_pyo3_cfgs();
    
    // Check if coverage_attribute is supported
    if let Some(true) = version_check::supports_feature("coverage_attribute") {
        println!("cargo:rustc-cfg=has_coverage_attribute");
    }
    println!("cargo:rustc-check-cfg=cfg(has_coverage_attribute)");
    
    // Detect PGO phase 2 build
    if std::env::var("RUSTFLAGS")
        .unwrap_or_default()
        .contains("-Cprofile-use=")
    {
        println!("cargo:rustc-cfg=specified_profile_use");
    }
    println!("cargo:rustc-check-cfg=cfg(specified_profile_use)");
    
    // Export build profile
    println!("cargo:rustc-env=PROFILE={}", std::env::var("PROFILE").unwrap());
}
```

### Conditional Compilation

The `specified_profile_use` configuration flag is used in the codebase to detect when a PGO build is being performed. This allows code to:
- Skip certain checks that would invalidate the profile data
- Enable PGO-specific optimizations
- Adjust behavior based on whether profiling is active

**Sources:** [build.rs:1-16]()

## Build Variant Selection in CI

The CI system selects build variants based on context:

```mermaid
graph TD
    TRIGGER{CI Trigger Type}
    
    TRIGGER -->|"Pull Request"| PR_JOBS["Standard tests<br/>build-dev only"]
    TRIGGER -->|"PR with 'Full Build' label"| FULL_JOBS["All build variants<br/>including PGO"]
    TRIGGER -->|"Push to main"| MAIN_JOBS["Full test matrix<br/>PGO builds"]
    TRIGGER -->|"Tag push (release)"| RELEASE_JOBS["All platforms<br/>PGO + WASM<br/>Upload to PyPI"]
    
    PR_JOBS --> TEST_ONLY["test-python<br/>test-os<br/>test-debug<br/>lint"]
    
    FULL_JOBS --> TEST_ALL["test-python<br/>test-os<br/>build-pgo<br/>build-wasm"]
    
    MAIN_JOBS --> BUILD_CHECK["build<br/>build-pgo<br/>test-builds-os"]
    
    RELEASE_JOBS --> RELEASE_FLOW["build<br/>build-pgo<br/>build-wasm<br/>build-sdist<br/>test-builds<br/>upload to PyPI"]
```

### Job Conditions

Key conditional expressions in CI:

- **Standard builds**: Run on PR or `"Full Build"` label
  ```yaml
  if: startsWith(github.ref, 'refs/tags/') || 
      github.ref == 'refs/heads/main' || 
      contains(github.event.pull_request.labels.*.name, 'Full Build')
  ```

- **PGO builds**: Run on main push or release tags
  ```yaml
  if: startsWith(github.ref, 'refs/tags/') || 
      github.ref == 'refs/heads/main' || 
      contains(github.event.pull_request.labels.*.name, 'Full Build')
  ```

**Sources:** [.github/workflows/ci.yml:407-408](), [.github/workflows/ci.yml:521-522]()

## Performance Characteristics

Each build variant has different runtime performance characteristics:

| Variant | Typical Overhead | Validation Speed | Use Case |
|---------|------------------|------------------|----------|
| `build-dev` | 2-10x slower | Slow | Development only |
| `build-prod` | ~1.3x slower | Fast | Testing |
| `build-profiling` | ~1.5x slower | Medium-fast | Profiling |
| `build-coverage` | ~1.2x slower | Fast | Coverage analysis |
| `build-pgo` | Baseline | Fastest | Production |
| `build-wasm` | ~2x slower | Medium | Browser environments |

The PGO build provides the best performance for typical validation workloads because:
- Hot paths are optimized based on actual runtime behavior
- Branch prediction is tuned to observed patterns
- Inlining decisions consider real call frequencies
- Code layout minimizes instruction cache misses

**Sources:** [Makefile:35-71](), [.github/workflows/ci.yml:518-567](), [.github/workflows/codspeed.yml:1-67]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)

</details>



This document describes the Continuous Integration/Continuous Deployment (CI/CD) pipeline for pydantic-core. The pipeline automates testing, building, and deploying the library across multiple Python versions, operating systems, and CPU architectures. For information about manual building and testing, see [Building and Testing](#7.1).

## Overview

The pydantic-core CI/CD pipeline is implemented using GitHub Actions and consists of several interdependent workflows that handle testing, building wheels, and publishing releases.

```mermaid
flowchart TD
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to main"]
        Tag["Git Tag"]
    end
    
    subgraph "Testing Phase"
        UnitTests["Python Tests"]
        OSTests["OS Tests"]
        MSRVTest["MSRV Tests"]
        DebugTests["Debug Tests"]
        IntegrationTests["Pydantic Integration"]
        Coverage["Coverage Analysis"]
        LintTests["Linting"]
    end
    
    subgraph "Build Phase"
        Sdist["Source Distribution"]
        WheelBuild["Multi-platform Wheels"]
        PGOBuild["PGO-optimized Wheels"]
        WasmBuild["WebAssembly Wheels"]
    end
    
    subgraph "Verification Phase"
        InspectAssets["Inspect PyPI Assets"]
        TestBuildsArch["Test on Multiple Architectures"]
        TestBuildsOS["Test on Multiple OS"]
    end
    
    subgraph "Release Phase"
        PyPIRelease["PyPI Release"]
        GHRelease["GitHub Release (WASM)"]
    end
    
    PR --> UnitTests & OSTests & MSRVTest & DebugTests & IntegrationTests & Coverage & LintTests
    Push --> UnitTests & OSTests & MSRVTest & DebugTests & IntegrationTests & Coverage & LintTests
    
    UnitTests & OSTests & MSRVTest & DebugTests & IntegrationTests & Coverage & LintTests --> Check["All Tests Passed"]
    
    PR & Push --> WheelBuild & PGOBuild & Sdist & WasmBuild
    Tag --> WheelBuild & PGOBuild & Sdist & WasmBuild
    
    WheelBuild & PGOBuild & Sdist --> InspectAssets
    WheelBuild & PGOBuild --> TestBuildsArch & TestBuildsOS
    
    TestBuildsArch & TestBuildsOS & Check & Sdist --> ReleaseReady["Release Ready"]
    
    Tag & ReleaseReady --> PyPIRelease
    Tag & WasmBuild --> GHRelease
```

Sources: [.github/workflows/ci.yml:3-22]()

## Pipeline Triggers

The CI/CD pipeline is triggered by:

1. **Pull Requests**: All jobs run to verify changes
2. **Pushes to main**: All jobs run to ensure main branch stability
3. **Git Tags**: All jobs run, with successful completion leading to release

Certain build jobs only run on main branch pushes, tags, or when the "Full Build" label is applied to a pull request.

Sources: [.github/workflows/ci.yml:3-9](), [.github/workflows/ci.yml:395-396](), [.github/workflows/ci.yml:503-504]()

## Testing Phase

The testing phase consists of several parallel jobs that verify different aspects of the codebase:

```mermaid
flowchart LR
    subgraph "Test Matrix"
        Python["Python Versions
        3.9, 3.10, 3.11, 3.12, 3.13, 3.13t
        PyPy 3.9, 3.10, 3.11"]
        OS["Operating Systems
        Ubuntu, macOS, Windows"]
        MSRV["Minimum Supported
        Rust Version"]
        Debug["Debug Builds
        Python 3.13, PyPy 3.10"]
    end
    
    subgraph "Additional Tests"
        PydanticIntegration["Pydantic Integration Tests"]
        Coverage["Code Coverage Analysis"]
        Lint["Linting (Rust + Python)"]
        PyRight["Type Checking (PyRight)"]
    end
    
    Test["test-python"] --- Python
    TestOS["test-os"] --- OS
    TestMSRV["test-msrv"] --- MSRV
    TestDebug["test-debug"] --- Debug
    
    TestPydantic["test-pydantic-integration"] --- PydanticIntegration
    CoverageJob["coverage"] --- Coverage
    LintJob["lint"] --- Lint & PyRight
    
    Test & TestOS & TestMSRV & TestDebug & TestPydantic & CoverageJob & LintJob --> Check["check"]
```

### Python Version Testing

Tests run against multiple Python versions:
- CPython: 3.9, 3.10, 3.11, 3.12, 3.13, 3.13t (threaded)
- PyPy: 3.9, 3.10, 3.11

Sources: [.github/workflows/ci.yml:60-105]()

### Operating System Testing

Tests run on multiple operating systems:
- Ubuntu Linux
- macOS
- Windows

Sources: [.github/workflows/ci.yml:111-144]()

### MSRV Testing

Tests run on the Minimum Supported Rust Version (MSRV) as defined in Cargo.toml:

Sources: [.github/workflows/ci.yml:145-178]()

### Debug Build Testing

Tests with debug builds are run on Python 3.13 and PyPy 3.10 to catch issues that might not appear in optimized builds:

Sources: [.github/workflows/ci.yml:180-213]()

### Pydantic Integration Testing

Tests integration with the main pydantic package:

Sources: [.github/workflows/ci.yml:214-256]()

### Code Coverage

Code coverage is collected for both Rust and Python code and reported to Codecov:

Sources: [.github/workflows/ci.yml:16-57]()

### Linting and Type Checking

Linting runs for:
- Rust code with rustfmt and clippy
- Python code with ruff
- JavaScript code with npm
- Type checking with pyright

Sources: [.github/workflows/ci.yml:257-290]()

## Build Phase

The build phase creates distribution packages for different platforms and architectures:

```mermaid
flowchart TD
    subgraph "Build Matrix"
        OS["Operating Systems:
        Linux, macOS, Windows"]
        Target["Target Architectures:
        x86_64, aarch64, i686, 
        armv7, ppc64le, s390x"]
        Variants["Build Variants:
        Standard, Musllinux, 
        PGO-optimized, WASM"]
    end
    
    BuildSDist["build-sdist"] --> SourceDist["Source Distribution (sdist)"]
    
    BuildWheels["build"] --> OS & Target & Standard["Standard Wheels"]
    BuildPGO["build-pgo"] --> OS & Target & PGO["PGO-optimized Wheels"]
    BuildWasm["build-wasm-emscripten"] --> WASM["WebAssembly Wheels"]
    
    SourceDist & Standard & PGO & WASM --> InspectAssets["inspect-pypi-assets"]
```

### Source Distribution

Builds a source distribution using maturin:

Sources: [.github/workflows/ci.yml:374-390]()

### Standard Wheels

Builds wheels for multiple platforms:
- Linux: x86_64, aarch64, i686, armv7, ppc64le, s390x (manylinux and musllinux)
- macOS: x86_64, aarch64
- Windows: x86_64, i686, aarch64

For each Python version:
- CPython: 3.9, 3.10, 3.11, 3.12, 3.13
- PyPy: 3.9, 3.10, 3.11 (where supported)

Sources: [.github/workflows/ci.yml:392-499]()

### PGO-optimized Wheels

Builds Profile-Guided Optimization wheels for better performance:
- Operating systems: Linux, macOS, Windows
- Python versions: 3.9, 3.10, 3.11, 3.12, 3.13, 3.13t (threaded)

Sources: [.github/workflows/ci.yml:500-552]()

### WebAssembly Wheels

Builds WebAssembly wheels for browser/Pyodide compatibility:

Sources: [.github/workflows/ci.yml:312-361]()

## Verification Phase

Built packages are verified before release:

```mermaid
flowchart TD
    subgraph "Verification Jobs"
        InspectAssets["inspect-pypi-assets"]
        TestArch["test-builds-arch"]
        TestOS["test-builds-os"]
    end
    
    BuildAssets["Build Phase Output"] --> InspectAssets
    BuildAssets --> TestArch & TestOS
    
    subgraph "Test Architectures"
        Aarch64["aarch64"]
        Armv7["armv7"]
        S390x["s390x"]
        Ppc64le["ppc64le"]
        AlpineAarch64["Alpine aarch64"]
    end
    
    subgraph "Test Operating Systems"
        Ubuntu["Ubuntu"]
        MacOS["macOS"]
        Windows["Windows"]
    end
    
    TestArch --> Aarch64 & Armv7 & S390x & Ppc64le & AlpineAarch64
    TestOS --> Ubuntu & MacOS & Windows
    
    InspectAssets & TestArch & TestOS --> VerificationComplete["Verification Complete"]
```

### Artifact Inspection

The inspect-pypi-assets job examines built distribution files to ensure completeness and correctness:

Sources: [.github/workflows/ci.yml:553-583]()

### Architecture Testing

The test-builds-arch job tests built wheels on various architectures using QEMU emulation:
- aarch64, armv7, s390x, ppc64le on Ubuntu
- aarch64 on Alpine Linux

Sources: [.github/workflows/ci.yml:584-633]()

### OS Testing

The test-builds-os job tests built wheels on Ubuntu, macOS, and Windows:

Sources: [.github/workflows/ci.yml:634-660]()

## Release Phase

The release phase publishes packages to PyPI and GitHub Releases:

```mermaid
flowchart TD
    subgraph "Release Conditions"
        TaggedCommit["Tagged Git Commit"]
        AllTestsPassed["All Tests Passed"]
        ArchTests["Architecture Tests Passed"]
        OSTests["OS Tests Passed"]
        SdistBuilt["Source Distribution Built"]
    end
    
    TaggedCommit & AllTestsPassed & ArchTests & OSTests & SdistBuilt --> ReleaseJob["release"]
    
    ReleaseJob --> CheckVersion["Check Package Version"]
    CheckVersion --> PublishPyPI["Upload to PyPI"]
    ReleaseJob --> PublishGitHub["Upload WASM to GitHub Release"]
```

The release job:
1. Checks that the package version matches the Git tag
2. Uploads all distribution packages to PyPI
3. Uploads WebAssembly wheels to GitHub Releases

Sources: [.github/workflows/ci.yml:661-706]()

## Performance Benchmarking

In addition to the main CI/CD pipeline, a separate workflow runs performance benchmarks:

```mermaid
flowchart TD
    subgraph "Benchmark Triggers"
        PR["Pull Request"]
        Push["Push to main"]
        Manual["Manual Dispatch"]
    end
    
    PR & Push & Manual --> BenchmarkJob["codspeed:benchmarks"]
    
    BenchmarkJob --> BuildPGO["Build PGO Wheel"]
    BuildPGO --> InstallWheel["Install PGO Wheel"]
    InstallWheel --> RunBenchmarks["Run pytest-codspeed Benchmarks"]
    RunBenchmarks --> SubmitResults["Submit Results to CodSpeed"]
```

This workflow:
1. Builds an optimized PGO wheel
2. Runs benchmarks using pytest-codspeed
3. Submits results to CodSpeed for performance tracking

Sources: [.github/workflows/codspeed.yml:1-66]()

## CI/CD Tools and Technologies

The pydantic-core CI/CD pipeline leverages several key technologies:

| Tool | Purpose |
|------|---------|
| GitHub Actions | CI/CD workflow orchestration |
| Maturin | Building Rust Python extensions |
| uv | Python package management |
| pytest | Python testing |
| ruff | Python linting |
| pyright | Python type checking |
| rustfmt & clippy | Rust linting |
| Codecov | Code coverage reporting |
| PyO3 | Rust Python bindings |
| CodSpeed | Performance benchmarking |
| QEMU (run-on-arch-action) | Cross-architecture testing |

Sources: [.github/workflows/ci.yml:20-21](), [.github/workflows/ci.yml:35-36](), [.github/workflows/ci.yml:97-98](), [.github/workflows/ci.yml:382-386](), [.github/workflows/codspeed.yml:29-32]()

## Conclusion

The pydantic-core CI/CD pipeline provides comprehensive testing, building, and deployment capabilities across a wide range of platforms, Python versions, and optimization levels. It ensures high-quality releases through extensive verification and automated publishing, while also monitoring performance over time.

---

# Page: Performance Testing

# Performance Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [tests/benchmarks/test_micro_benchmarks.py](tests/benchmarks/test_micro_benchmarks.py)
- [tests/test_docstrings.py](tests/test_docstrings.py)
- [tests/test_schema_functions.py](tests/test_schema_functions.py)

</details>



This page documents the performance testing infrastructure used in pydantic-core to ensure high-performance data validation through continuous benchmarking and profiling.

## Benchmarking Infrastructure

Pydantic-core uses three parallel performance measurement systems that run in CI and can be executed locally.

**Performance Testing Infrastructure**
```mermaid
flowchart TB
    subgraph "pytest-benchmark Suite"
        MicroTests["tests/benchmarks/\ntest_micro_benchmarks.py"]
        PytestBench["pytest-benchmark plugin"]
        MicroTests --> PytestBench
    end
    
    subgraph "Rust Benchmarks"
        CargoBench["cargo bench"]
        BenchJob["ci.yml bench job"]
        CargoBench --> BenchJob
    end
    
    subgraph "CodSpeed Integration"
        CodSpeedWF["codspeed.yml workflow"]
        CodSpeedAction["CodSpeedHQ/action@v4"]
        PGOWheel["build-pgo-wheel action"]
        PGOWheel --> CodSpeedAction
        CodSpeedWF --> CodSpeedAction
    end
    
    PytestBench --> Results["Performance Metrics"]
    BenchJob --> Results
    CodSpeedAction --> Results
    
    PGOWheel --> OptimizedBuild["PGO-optimized wheel"]
```

Sources: [.github/workflows/ci.yml:294-313](), [.github/workflows/codspeed.yml:1-67](), [tests/benchmarks/test_micro_benchmarks.py:1-40]()
</thinking>

### Python Microbenchmarks with pytest-benchmark

The primary benchmark suite is located in `tests/benchmarks/test_micro_benchmarks.py`, which uses the `pytest-benchmark` plugin. Benchmarks are organized into test classes and functions, each decorated with `@pytest.mark.benchmark(group='...')` to group related tests.

| Component | Purpose | Location |
|-----------|---------|----------|
| Test suite | Python validation benchmarks | [tests/benchmarks/test_micro_benchmarks.py]() |
| Benchmark groups | Logical organization of tests | Lines 68, 76, 101, etc. with `group=` parameter |
| Fixtures | Reusable validator instances | Classes like `TestBenchmarkSimpleModel` at line 40 |
| Test data | Representative workloads | Variables like `data` at line 66, `bool_cases` at line 121 |

Sources: [tests/benchmarks/test_micro_benchmarks.py:1-1604]()

### Rust Benchmarks

Native Rust benchmarks run via the `bench` job in CI, using cargo's built-in benchmarking with `rust-nightly` toolchain:

```mermaid
flowchart LR
    BenchJob["bench job (ci.yml:294)"]
    RustNightly["rust-nightly toolchain"]
    CargoBench["cargo bench"]
    TypingExt["typing_extensions dep"]
    
    BenchJob --> RustNightly
    BenchJob --> TypingExt
    RustNightly --> CargoBench
    CargoBench --> Results["Rust benchmark results"]
```

Sources: [.github/workflows/ci.yml:294-313]()

### CodSpeed Continuous Performance Monitoring

CodSpeed tracks performance changes across commits and PRs through a dedicated workflow that builds PGO-optimized wheels and runs benchmarks in instrumentation mode:

```mermaid
flowchart TB
    Trigger["Push to main or PR"]
    Setup["setup-uv + rust-toolchain"]
    BuildPGO["build-pgo-wheel action"]
    InstallWheel["uv pip install"]
    RunBench["pytest --codspeed"]
    CodSpeedAction["CodSpeedHQ/action@v4"]
    
    Trigger --> Setup
    Setup --> BuildPGO
    BuildPGO --> InstallWheel
    InstallWheel --> RunBench
    RunBench --> CodSpeedAction
    CodSpeedAction --> Dashboard["CodSpeed Dashboard"]
```

Sources: [.github/workflows/codspeed.yml:1-67]()

### Benchmark Execution Environments

Benchmarks run in three environments with different configurations:

| Environment | Configuration | Trigger | Purpose |
|-------------|--------------|---------|---------|
| `bench` job | rust-nightly, Python 3.13 | Push to main/tags, PR | Rust benchmark suite validation |
| `codspeed.yml` | PGO wheel, instrumentation mode | Push to main, PR, workflow_dispatch | Continuous performance tracking |
| Local | Developer environment | Manual | Development and debugging |

**CodSpeed Workflow Configuration**
```mermaid
flowchart TB
    EnvVars["UV_FROZEN=true\nUV_PYTHON=3.13"]
    Actions["setup-uv + dtolnay/rust-toolchain"]
    SyncDeps["uv sync --group testing"]
    UninstallSpeed["uv pip uninstall pytest-speed"]
    InstallPlugins["pytest-benchmark + pytest-codspeed"]
    
    EnvVars --> Actions
    Actions --> SyncDeps
    SyncDeps --> UninstallSpeed
    UninstallSpeed --> InstallPlugins
    
    BuildConfig["CARGO_PROFILE_RELEASE_DEBUG=line-tables-only\nCARGO_PROFILE_RELEASE_STRIP=false"]
    BuildPGO["build-pgo-wheel action"]
    BuildConfig --> BuildPGO
    InstallPlugins --> BuildPGO
```

Sources: [.github/workflows/codspeed.yml:12-67]()

## Benchmark Test Organization

Benchmarks in `test_micro_benchmarks.py` are organized by validator type and operation, using pytest's `benchmark(group='...')` decorator.

### Test Classes and Fixtures

Major test classes use fixtures to create reusable `SchemaValidator` instances:

**Test Class Structure**
```mermaid
flowchart TB
    subgraph "TestBenchmarkSimpleModel (line 40)"
        FixtureCoreFS["core_validator_fs fixture\n(line 42)"]
        ModelSchema["model_schema with\nmodel_fields_schema"]
        TestPython["test_core_python_fs (line 69)"]
        TestJSON["test_core_json_fs (line 77)"]
        
        FixtureCoreFS --> ModelSchema
        ModelSchema --> TestPython
        ModelSchema --> TestJSON
    end
    
    subgraph "TestModelLarge (line 82)"
        FixtureLarge["core_model_validator fixture\n(line 84)"]
        LargeSchema["100 fields + extra_behavior='allow'"]
        TestLargePy["test_core_python (line 102)"]
        TestLargeJSON["test_core_json_fs (line 111)"]
        
        FixtureLarge --> LargeSchema
        LargeSchema --> TestLargePy
        LargeSchema --> TestLargeJSON
    end
    
    subgraph "TestBenchmarkDateTime (line 568)"
        FixtureDT["core_validator fixture\ndatetime_raw/datetime_str"]
        DTTests["Multiple datetime\nbenchmark tests"]
        FixtureDT --> DTTests
    end
```

Sources: [tests/benchmarks/test_micro_benchmarks.py:40-80](), [tests/benchmarks/test_micro_benchmarks.py:82-118](), [tests/benchmarks/test_micro_benchmarks.py:568-630]()

### Benchmark Groups

Benchmarks use the `@pytest.mark.benchmark(group='...')` decorator for categorization:

| Group Name | Test Functions | Schema Types Tested |
|------------|---------------|---------------------|
| `'simple model - python'` | `test_core_python_fs` | `model_schema` with 4 fields |
| `'simple model - JSON'` | `test_core_json_fs` | JSON validation of models |
| `'large model - python'` | `test_core_python` | 100-field model with `extra_behavior` |
| `'bool'` | `test_bool_core` | `bool_schema` with various inputs |
| `'string'` | 4 test functions | `str_schema` lax/strict, success/error |
| `'isinstance-string'` | 4 test functions | `isinstance_python` method |
| `'list[int]'` | `test_list_of_ints_core_py` | `list_schema` with `int_schema` items |
| `'Set[int]'` | 3 test functions | `set_schema` with duplicates/length |
| `'dict[str, int]'` | `test_dict_of_ints_core` | `dict_schema` with typed keys/values |
| `'smart-union'` | `test_smart_union_core` | `union_schema` disambiguation |
| `'recursive model'` | `test_definition_model_core` | `definitions_schema` with recursion |

Sources: [tests/benchmarks/test_micro_benchmarks.py:68-320](), [tests/benchmarks/test_micro_benchmarks.py:336-453](), [tests/benchmarks/test_micro_benchmarks.py:476-510](), [tests/benchmarks/test_micro_benchmarks.py:667-710]()

### Input Format Comparison

Many test classes include paired tests for Python object vs JSON validation:

**Input Format Test Pattern**
```mermaid
flowchart LR
    TestClass["Test Class with Fixture"]
    
    PythonTest["test_*_python method\nvalidate_python(data)"]
    JSONTest["test_*_json method\njson.dumps + validate_json"]
    
    TestClass --> PythonTest
    TestClass --> JSONTest
    
    PythonTest --> BenchGroup["Same benchmark group"]
    JSONTest --> BenchGroup
```

Examples:
- `TestBenchmarkSimpleModel`: `test_core_python_fs` (line 69) and `test_core_json_fs` (line 77)
- `TestBenchmarkDateTime`: `test_core_python` (line 600) and `test_model_core_json` (line 604)
- `TestBenchmarkUUID`: `test_core_python` (line 799) and `test_model_core_json` (line 803)

Sources: [tests/benchmarks/test_micro_benchmarks.py:40-118](), [tests/benchmarks/test_micro_benchmarks.py:568-630](), [tests/benchmarks/test_micro_benchmarks.py:713-816]()

## Running Benchmarks

### Local Execution

**Running all microbenchmarks:**
```bash
# Build and install development wheel
make build-dev

# Run all benchmarks
pytest tests/benchmarks/test_micro_benchmarks.py -v
```

**Running specific benchmark groups:**
```bash
# String validation benchmarks (group='string')
pytest tests/benchmarks/test_micro_benchmarks.py -v -k "string"

# Model validation benchmarks
pytest tests/benchmarks/test_micro_benchmarks.py::TestBenchmarkSimpleModel -v

# Union type benchmarks (group='smart-union', 'strict-union')
pytest tests/benchmarks/test_micro_benchmarks.py -v -k "union"
```

**Using pytest-benchmark options:**
```bash
# Save baseline for comparison
pytest tests/benchmarks/ --benchmark-save=baseline

# Compare against baseline
pytest tests/benchmarks/ --benchmark-compare=baseline

# Generate histogram
pytest tests/benchmarks/ --benchmark-histogram
```

Sources: [tests/benchmarks/test_micro_benchmarks.py:1-1604]()

### Rust Benchmarks

Rust benchmarks require nightly toolchain and run via cargo:

```bash
# Install nightly toolchain
rustup install nightly

# Run Rust benchmarks
cargo +nightly bench
```

CI configuration installs Python 3.13 and `typing_extensions` before running benchmarks.

Sources: [.github/workflows/ci.yml:294-313]()

### CodSpeed Benchmarks

CodSpeed benchmarks run automatically in CI but can be triggered manually:

```bash
# Trigger via GitHub Actions UI (workflow_dispatch)
# or via gh CLI:
gh workflow run codspeed.yml
```

The workflow:
1. Builds PGO-optimized wheel using `build-pgo-wheel` action (line 48-60)
2. Installs `pytest-codspeed` plugin (line 37)
3. Runs: `uv run --group=codspeed pytest tests/benchmarks/ --codspeed` (line 66)

Sources: [.github/workflows/codspeed.yml:1-67]()

## CodSpeed Integration

CodSpeed provides continuous performance tracking by running benchmarks on every push to `main` and on PRs.

**CodSpeed Workflow Steps**
```mermaid
flowchart TB
    Checkout["actions/checkout@v5"]
    SetupPython["actions/setup-python@v6\n(required for CodSpeed)"]
    SetupUV["astral-sh/setup-uv@v7"]
    SyncDeps["uv sync --group testing"]
    UninstallSpeed["uv pip uninstall pytest-speed"]
    InstallBench["uv pip install\npytest-benchmark==4.0.0\npytest-codspeed"]
    
    Checkout --> SetupPython
    SetupPython --> SetupUV
    SetupUV --> SyncDeps
    SyncDeps --> UninstallSpeed
    UninstallSpeed --> InstallBench
    
    RustSetup["dtolnay/rust-toolchain@stable\nwith llvm-tools"]
    RustCache["Swatinem/rust-cache@v2"]
    
    InstallBench --> RustSetup
    RustSetup --> RustCache
    
    BuildPGO["build-pgo-wheel action\ninterpreter=UV_PYTHON\nrust-toolchain from output"]
    CargoEnv["CARGO_PROFILE_RELEASE_DEBUG=line-tables-only\nCARGO_PROFILE_RELEASE_STRIP=false"]
    
    RustCache --> BuildPGO
    CargoEnv --> BuildPGO
    
    InstallPGO["uv pip install wheel --force-reinstall"]
    RunCodSpeed["CodSpeedHQ/action@v4\nmode=instrumentation\nrun=pytest tests/benchmarks/ --codspeed"]
    
    BuildPGO --> InstallPGO
    InstallPGO --> RunCodSpeed
```

Sources: [.github/workflows/codspeed.yml:19-67]()

### Environment Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `UV_FROZEN` | `true` | Lock dependency versions |
| `UV_PYTHON` | `3.13` | Python version for benchmarks |
| `CARGO_PROFILE_RELEASE_DEBUG` | `line-tables-only` | Include debug info for profiling |
| `CARGO_PROFILE_RELEASE_STRIP` | `false` | Keep symbols for profiling |

Sources: [.github/workflows/codspeed.yml:12-14](), [.github/workflows/codspeed.yml:55-57]()

## Profile-Guided Optimization (PGO)

PGO uses runtime profiling data to optimize frequently-executed code paths. Pydantic-core builds PGO-optimized wheels for releases and performance testing.

### PGO Build Process

The `.github/actions/build-pgo-wheel` action implements the two-phase PGO build:

**PGO Build Phases**
```mermaid
flowchart TB
    subgraph "Phase 1: Profile Generation"
        InstallDeps["uv sync --group testing"]
        EnvSetup["RUSTFLAGS=-Cprofile-generate\nset PGO_PROFILE_DIR"]
        BuildInstr["maturin develop"]
        RunProfiling["pytest tests/benchmarks/\nGenerates .profraw files"]
        
        InstallDeps --> EnvSetup
        EnvSetup --> BuildInstr
        BuildInstr --> RunProfiling
    end
    
    subgraph "Phase 2: Optimized Build"
        MergeProfiles["llvm-profdata merge\nprofile.profdata"]
        OptBuild["RUSTFLAGS=-Cprofile-use\nmaturin build --release"]
        
        RunProfiling --> MergeProfiles
        MergeProfiles --> OptBuild
    end
    
    OptBuild --> Wheel["PGO-optimized wheel"]
```

Sources: [.github/workflows/ci.yml:518-567](), [.github/workflows/codspeed.yml:48-60]()

### PGO in CI Pipeline

PGO wheels are built in three contexts:

| Job | Matrix | Purpose | File Location |
|-----|--------|---------|---------------|
| `build-pgo` | 4 OS × 7 Python versions | Release wheels for PyPI | [.github/workflows/ci.yml:518-567]() |
| `benchmarks` | Ubuntu 22.04, Python 3.13 | CodSpeed performance tracking | [.github/workflows/codspeed.yml:18-67]() |
| Local | Developer environment | Testing PGO optimizations | Via `make build-pgo` |

The `build-pgo` job creates 28 PGO-optimized wheels (excluding Python 3.9 on macOS) using the `build-pgo-wheel` action with `llvm-tools` component installed.

Sources: [.github/workflows/ci.yml:518-567](), [.github/workflows/codspeed.yml:48-60]()

### PGO Configuration

Key environment variables and compiler flags:

```bash
# Phase 1: Instrumentation
RUSTFLAGS="-Cprofile-generate=/path/to/profraw"
maturin develop

# Run profiling workload
pytest tests/benchmarks/

# Merge profiles
llvm-profdata merge -o profile.profdata *.profraw

# Phase 2: Optimization
RUSTFLAGS="-Cprofile-use=/path/to/profile.profdata"
maturin build --release
```

Sources: [.github/workflows/ci.yml:518-567]()

## Benchmark Coverage

The test suite covers all major validator types and operations:

### Core Validator Types

| Benchmark Group | Test Functions | Schema Type | Line References |
|-----------------|----------------|-------------|-----------------|
| `'bool'` | `test_bool_core` | `bool_schema()` | [tests/benchmarks/test_micro_benchmarks.py:124-132]() |
| `'string'` | 4 tests (lax/strict, success/error) | `str_schema()` | [tests/benchmarks/test_micro_benchmarks.py:173-236]() |
| `'isinstance-string'` | 4 tests using `isinstance_python` | `str_schema()` | [tests/benchmarks/test_micro_benchmarks.py:238-273]() |
| `'bytes'` | `test_bytes_core` | `bytes_schema()` | [tests/benchmarks/test_micro_benchmarks.py:561-565]() |
| `'list[int]'` | `test_list_of_ints_core_py/json` | `list_schema(int_schema())` | [tests/benchmarks/test_micro_benchmarks.py:339-358]() |
| `'list[str]'` | 3 tests (cached/uncached) | `list_schema(str_schema())` | [tests/benchmarks/test_micro_benchmarks.py:364-384]() |
| `'Set[int]'` | 3 tests (basic/duplicates/length) | `set_schema(int_schema())` | [tests/benchmarks/test_micro_benchmarks.py:401-441]() |
| `'dict[str, int]'` | `test_dict_of_ints_core` | `dict_schema(str, int)` | [tests/benchmarks/test_micro_benchmarks.py:476-509]() |
| `'tuple'` | 2 tests (positional/variadic) | `tuple_schema()` | [tests/benchmarks/test_micro_benchmarks.py:877-900]() |

Sources: [tests/benchmarks/test_micro_benchmarks.py:124-565](), [tests/benchmarks/test_micro_benchmarks.py:877-917]()

### Complex Schema Types

| Benchmark Group | Test Class/Function | Schema Components | Line References |
|-----------------|---------------------|-------------------|-----------------|
| `'simple model - python/JSON'` | `TestBenchmarkSimpleModel` | `model_schema` + `model_fields_schema` (4 fields) | [tests/benchmarks/test_micro_benchmarks.py:40-80]() |
| `'large model - python/JSON'` | `TestModelLarge` | 100 fields + `extra_behavior='allow'` | [tests/benchmarks/test_micro_benchmarks.py:82-118]() |
| `'recursive model'` | `test_definition_model_core` | `definitions_schema` + `definition_reference_schema` | [tests/benchmarks/test_micro_benchmarks.py:287-319]() |
| `'datetime model - python/JSON'` | `TestBenchmarkDateTime` | `model_schema` with `datetime_schema()` field | [tests/benchmarks/test_micro_benchmarks.py:568-630]() |
| `'uuid model - python/JSON'` | `TestBenchmarkUUID` | `model_schema` with `uuid_schema()` field | [tests/benchmarks/test_micro_benchmarks.py:713-816]() |
| `'smart-union'` | `test_smart_union_core` | `union_schema([bool, int, str])` | [tests/benchmarks/test_micro_benchmarks.py:667-675]() |
| `'strict-union'` | 2 tests (success/error) | `union_schema` + `CoreConfig(strict=True)` | [tests/benchmarks/test_micro_benchmarks.py:685-710]() |
| `'arguments'` | `test_arguments` | `arguments_schema` with 5 parameters | [tests/benchmarks/test_micro_benchmarks.py:919-934]() |

Sources: [tests/benchmarks/test_micro_benchmarks.py:40-319](), [tests/benchmarks/test_micro_benchmarks.py:568-816](), [tests/benchmarks/test_micro_benchmarks.py:667-934]()

### Function Validators

| Benchmark Group | Test Function | Validator Type | Line References |
|-----------------|---------------|----------------|-----------------|
| `'raise-error'` | 4 tests | `plain_validator_function` | [tests/benchmarks/test_micro_benchmarks.py:819-875]() |
| `'chain'` | 2 tests | `chain_schema` vs `function-after` | [tests/benchmarks/test_micro_benchmarks.py:957-980]() |
| `'chain-functions'` | 2 tests | Multiple `plain_validator_function` steps | [tests/benchmarks/test_micro_benchmarks.py:983-1014]() |
| `'generator'` | 2 tests | Python vs Rust generator implementation | [tests/benchmarks/test_micro_benchmarks.py:1030-1057]() |

Sources: [tests/benchmarks/test_micro_benchmarks.py:819-1057]()

## Benchmark Test Patterns

### Test Fixtures

Test classes use class-scoped fixtures to avoid repeatedly building validators:

```python
class TestBenchmarkSimpleModel:
    @pytest.fixture(scope='class')
    def core_validator_fs(self):
        class CoreModel:
            __slots__ = '__dict__', '__pydantic_fields_set__', '__pydantic_extra__', '__pydantic_private__'
        
        return SchemaValidator(
            schema=core_schema.model_schema(
                cls=CoreModel,
                schema=core_schema.model_fields_schema(fields={...})
            )
        )
```

Benefits:
- Single validator instance per test class
- Reduced setup overhead
- Consistent schema across related benchmarks

Sources: [tests/benchmarks/test_micro_benchmarks.py:40-64](), [tests/benchmarks/test_micro_benchmarks.py:82-96]()

### Input/Output Comparison Pattern

Many benchmarks test the same schema with different input formats:

**Python vs JSON Validation Pattern**
```mermaid
flowchart LR
    Fixture["Validator Fixture\n(e.g., core_validator_fs)"]
    
    PythonData["Python dict\nself.data"]
    JSONData["JSON string\njson.dumps(data)"]
    
    Fixture --> ValidatePy["validate_python(data)\ngroup='X - python'"]
    Fixture --> ValidateJSON["validate_json(json_data)\ngroup='X - JSON'"]
    
    PythonData --> ValidatePy
    JSONData --> ValidateJSON
```

Example test pairs:
- `test_core_python_fs` + `test_core_json_fs` in `TestBenchmarkSimpleModel`
- `test_core_python` + `test_model_core_json` in `TestBenchmarkDateTime`
- `test_list_of_ints_core_py` + `test_list_of_ints_core_json`

Sources: [tests/benchmarks/test_micro_benchmarks.py:68-80](), [tests/benchmarks/test_micro_benchmarks.py:349-358](), [tests/benchmarks/test_micro_benchmarks.py:599-605]()

### Success/Error Case Pattern

Some benchmarks test both successful validation and error handling:

```python
@pytest.mark.benchmark(group='string')
def test_core_string_lax(benchmark):
    validator = SchemaValidator(core_schema.str_schema())
    benchmark(validator.validate_python, 'Hello ' * 20)

@pytest.mark.benchmark(group='string')
def test_core_string_lax_wrong(benchmark):
    validator = SchemaValidator(core_schema.str_schema())
    @benchmark
    def t():
        try:
            validator.validate_python(123)
        except ValidationError:
            pass
```

This pattern measures the cost of validation failures and error construction.

Sources: [tests/benchmarks/test_micro_benchmarks.py:173-220]()

## Performance Testing Examples

Here are a few examples of how performance testing is structured in pydantic-core:

### Schema Validation Benchmarks

The `SchemaValidator` class is at the core of pydantic-core's validation system. Testing its performance is critical, with benchmarks for different schema types and input formats.

```python
# Example benchmark for string validation
@pytest.mark.benchmark(group='string')
def test_core_string_lax(benchmark):
    validator = SchemaValidator(core_schema.str_schema())
    input_str = 'Hello ' * 20
    benchmark(validator.validate_python, input_str)
```

Sources: [tests/benchmarks/test_micro_benchmarks.py:173-180]()

### Model Validation Benchmarks

```python
# Example benchmark for model validation
@pytest.mark.benchmark(group='simple model - python')
def test_core_python_fs(self, core_validator_fs, benchmark):
    benchmark(core_validator_fs.validate_python, self.data)
```

Sources: [tests/benchmarks/test_micro_benchmarks.py:68-74]()

## Understanding Performance Results

When analyzing benchmark results, it's important to consider:

1. **Absolute time**: How long an operation takes in absolute terms
2. **Relative comparisons**: How performance compares to previous versions or alternative implementations
3. **Statistical significance**: Whether observed differences are statistically significant

CodSpeed provides visualizations and analyses to help interpret these results.

## Adding New Benchmarks

New benchmarks should:

1. Test a specific, well-defined functionality
2. Be grouped with related benchmarks
3. Include both successful and error cases where applicable
4. Compare different input formats when relevant (Python objects, JSON, etc.)

Example of a well-structured benchmark:

```python
@pytest.mark.benchmark(group='my-feature')
def test_my_feature_python(benchmark):
    validator = SchemaValidator(my_schema)
    benchmark(validator.validate_python, my_data)

@pytest.mark.benchmark(group='my-feature')
def test_my_feature_json(benchmark):
    validator = SchemaValidator(my_schema)
    json_data = json.dumps(my_data)
    benchmark(validator.validate_json, json_data)
```

## Conclusion

Performance testing is a critical aspect of pydantic-core development. By using a combination of microbenchmarks, Rust benchmarks, and continuous performance monitoring, the project ensures that performance characteristics are maintained and improved over time. The Profile-Guided Optimization process further ensures that released builds achieve optimal performance in real-world usage scenarios.