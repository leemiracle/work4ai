<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-core · page 3 Schema System · fetched 2026-11-25 -->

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

