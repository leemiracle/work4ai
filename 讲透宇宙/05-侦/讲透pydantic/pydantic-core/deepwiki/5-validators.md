<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-core · page 5 Validators · fetched 2026-11-25 -->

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

