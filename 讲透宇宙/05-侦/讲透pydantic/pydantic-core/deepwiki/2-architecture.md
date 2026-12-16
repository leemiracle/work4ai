<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-core · page 2 Architecture · fetched 2026-11-25 -->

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

