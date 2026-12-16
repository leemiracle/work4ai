<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-core · page 6 Error Handling · fetched 2026-11-25 -->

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

