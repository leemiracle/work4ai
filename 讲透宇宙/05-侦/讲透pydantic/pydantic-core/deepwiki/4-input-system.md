<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-core · page 4 Input System · fetched 2026-11-25 -->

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

