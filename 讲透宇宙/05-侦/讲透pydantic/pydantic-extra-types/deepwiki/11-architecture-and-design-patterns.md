<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-extra-types · page 11 Architecture and Design Patterns · fetched 2026-11-25 -->

# Architecture and Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [pydantic_extra_types/__init__.py](pydantic_extra_types/__init__.py)
- [pydantic_extra_types/color.py](pydantic_extra_types/color.py)
- [pydantic_extra_types/phone_numbers.py](pydantic_extra_types/phone_numbers.py)
- [tests/test_types_color.py](tests/test_types_color.py)

</details>



## Purpose and Scope

This document describes the high-level architectural principles and design patterns used throughout the `pydantic-extra-types` package. It covers the overall system structure, separation of concerns, common patterns for type validation, and how custom types integrate with Pydantic's validation framework.

For specific implementation details of Pydantic integration hooks, see [Pydantic Integration Patterns](#11.1). For information about the modular dependency system, see [Dependency Management Strategy](#11.2).

## Architectural Overview

The `pydantic-extra-types` package follows a **modular, plugin-based architecture** where each type is self-contained and depends only on Pydantic core plus its specific external library. The architecture emphasizes:

- **Separation of concerns**: Domain validation logic is separated from Pydantic integration
- **Optional dependencies**: Types requiring external libraries are isolated with clear import boundaries
- **Flat module structure**: Each type category lives in its own module file
- **Zero central registry**: Types are exposed directly through package imports without a central registration system

### High-Level Structure

```mermaid
graph TB
    subgraph "Package Root"
        Init["__init__.py<br/>Version Only"]
    end
    
    subgraph "Type Modules (Self-Contained)"
        PhoneModule["phone_numbers.py<br/>PhoneNumber<br/>PhoneNumberValidator"]
        ColorModule["color.py<br/>Color<br/>RGBA"]
        CoordinateModule["coordinate.py<br/>Latitude, Longitude<br/>Coordinate"]
        PaymentModule["payment_card_number.py<br/>PaymentCardNumber"]
        PendulumModule["pendulum_dt.py<br/>DateTime, Date<br/>Duration"]
        CountryModule["country.py<br/>CountryAlpha2<br/>CountryAlpha3"]
        OtherModules["isbn.py, ulid.py<br/>mac_address.py, etc."]
    end
    
    subgraph "External Dependencies"
        Pydantic["pydantic<br/>Core Framework"]
        PydanticCore["pydantic_core<br/>core_schema<br/>PydanticCustomError"]
        DomainLibs["phonenumbers<br/>pendulum<br/>pycountry<br/>etc."]
    end
    
    Init -.->|"No imports"| PhoneModule
    Init -.->|"No imports"| ColorModule
    
    PhoneModule --> Pydantic
    PhoneModule --> PydanticCore
    PhoneModule --> DomainLibs
    
    ColorModule --> Pydantic
    ColorModule --> PydanticCore
    
    CoordinateModule --> Pydantic
    CoordinateModule --> PydanticCore
    
    PaymentModule --> Pydantic
    PaymentModule --> PydanticCore
    
    PendulumModule --> Pydantic
    PendulumModule --> PydanticCore
    PendulumModule --> DomainLibs
    
    CountryModule --> Pydantic
    CountryModule --> PydanticCore
    CountryModule --> DomainLibs
```

**Sources**: [pydantic_extra_types/__init__.py:1-2](), [pydantic_extra_types/phone_numbers.py:1-26](), [pydantic_extra_types/color.py:1-21]()

## Core Design Patterns

### 1. Type Wrapper Pattern

Each custom type acts as a **wrapper** around either a primitive type (typically `str`) or a domain-specific object. The wrapper provides Pydantic integration while delegating validation to specialized logic.

**Pattern Structure:**
- Inherit from base type (`str`, `int`, or custom class)
- Implement `__get_pydantic_core_schema__` for validation
- Implement `__get_pydantic_json_schema__` for schema generation
- Provide class-level configuration through class variables or dataclass fields

```mermaid
graph LR
    subgraph "Type Wrapper Pattern"
        UserInput["User Input<br/>str, int, tuple, etc."]
        Wrapper["Type Wrapper<br/>e.g., PhoneNumber(str)"]
        Validator["_validate()<br/>Domain Logic"]
        ExternalLib["External Library<br/>phonenumbers.parse()"]
        Output["Validated Value<br/>Formatted String"]
    end
    
    UserInput -->|"During model validation"| Wrapper
    Wrapper -->|"Calls"| Validator
    Validator -->|"Delegates to"| ExternalLib
    ExternalLib -->|"Returns validated"| Validator
    Validator -->|"Formats and returns"| Output
```

**Example Implementation:**

[pydantic_extra_types/phone_numbers.py:28-114]() demonstrates this pattern:
- `PhoneNumber` inherits from `str`
- `default_region_code`, `supported_regions`, `phone_format` provide configuration
- `__get_pydantic_core_schema__` returns validation schema
- `_validate` method delegates to `phonenumbers` library

**Sources**: [pydantic_extra_types/phone_numbers.py:28-138](), [pydantic_extra_types/color.py:66-236]()

### 2. Dual-Interface Pattern

Many types provide **two interfaces** for different use cases:
1. **Class-based interface**: Subclass the type to configure defaults
2. **Annotation-based interface**: Use `Annotated` with a validator dataclass

```mermaid
graph TB
    subgraph "Class-Based Interface"
        BaseType["PhoneNumber"]
        Subclass["class USPhone(PhoneNumber):<br/>default_region_code = 'US'<br/>supported_regions = ['US']"]
        Usage1["phone: USPhone"]
    end
    
    subgraph "Annotation-Based Interface"
        Validator["@dataclass<br/>PhoneNumberValidator<br/>default_region: str<br/>supported_regions: list"]
        Annotated["Annotated[str,<br/>PhoneNumberValidator(default_region='US')]"]
        Usage2["phone: MyNumberType"]
    end
    
    BaseType -->|"Subclass"| Subclass
    Subclass -->|"Used in"| Usage1
    
    Validator -->|"Applied via"| Annotated
    Annotated -->|"Type alias"| Usage2
    
    style BaseType fill:#f9f9f9
    style Validator fill:#f9f9f9
```

**Example:**

[pydantic_extra_types/phone_numbers.py:54-68]() shows class-based configuration:
```python
class USPhone(PhoneNumber):
    default_region_code = 'US'
    supported_regions = ['US']
    phone_format = 'NATIONAL'
```

[pydantic_extra_types/phone_numbers.py:140-243]() shows annotation-based with `PhoneNumberValidator`:
```python
USNumberType = Annotated[
    Union[str, phonenumbers.PhoneNumber], 
    PhoneNumberValidator(supported_regions=['US'], default_region='US')
]
```

**Sources**: [pydantic_extra_types/phone_numbers.py:28-243]()

### 3. Internal Representation Pattern

Complex types use an **internal representation class** to separate parsing logic from the public API. This follows the **Bridge pattern** to decouple abstraction from implementation.

```mermaid
graph TB
    subgraph "Public API Layer"
        Color["Color<br/>Public API<br/>as_hex(), as_rgb()<br/>as_named()"]
    end
    
    subgraph "Internal Representation Layer"
        RGBA["RGBA<br/>Internal Representation<br/>r, g, b, alpha<br/>_tuple"]
    end
    
    subgraph "Parsing Layer"
        ParseStr["parse_str()<br/>Handles strings"]
        ParseTuple["parse_tuple()<br/>Handles tuples"]
        ParseHex["Regex patterns<br/>r_hex_short<br/>r_hex_long"]
        ParseRGB["Regex patterns<br/>r_rgb<br/>r_rgb_v4_style"]
        ParseHSL["parse_hsl()<br/>HSL conversion"]
    end
    
    Color -->|"Contains"| RGBA
    
    ParseStr --> RGBA
    ParseTuple --> RGBA
    
    ParseStr --> ParseHex
    ParseStr --> ParseRGB
    ParseStr --> ParseHSL
```

**Example:**

[pydantic_extra_types/color.py:27-42]() defines the `RGBA` internal representation:
```python
class RGBA:
    __slots__ = 'r', 'g', 'b', 'alpha', '_tuple'
```

[pydantic_extra_types/color.py:66-89]() shows how `Color` uses `RGBA`:
- Constructor dispatches to `parse_tuple` or `parse_str`
- Results stored in `_rgba` field
- Public methods (`as_hex`, `as_rgb`, etc.) read from `_rgba`

**Sources**: [pydantic_extra_types/color.py:27-315]()

### 4. Validation Schema Builder Pattern

Types construct their validation schemas using **pydantic_core.core_schema** builder functions. This follows the **Builder pattern** to create complex schema configurations.

| Schema Type | Use Case | Example |
|-------------|----------|---------|
| `str_schema()` | Base string validation | Most string-based types |
| `with_info_after_validator_function` | Validator needs ValidationInfo | PhoneNumber |
| `no_info_before_validator_function` | Validator doesn't need info | PhoneNumberValidator |
| `with_info_plain_validator_function` | Custom validation and serialization | Color |
| `union_schema()` | Multiple input formats | Types accepting multiple formats |

```mermaid
graph LR
    subgraph "Schema Construction"
        GetSchema["__get_pydantic_core_schema__<br/>(source, handler)"]
        BaseSchema["core_schema.str_schema()"]
        Wrapper["core_schema.<br/>with_info_after_validator_function"]
        Validator["cls._validate"]
        FinalSchema["CoreSchema<br/>Object"]
    end
    
    GetSchema -->|"1. Create base"| BaseSchema
    GetSchema -->|"2. Wrap with validator"| Wrapper
    Wrapper -->|"3. Reference"| Validator
    Wrapper -->|"Returns"| FinalSchema
```

**Example:**

[pydantic_extra_types/phone_numbers.py:109-114]() shows schema construction:
```python
@classmethod
def __get_pydantic_core_schema__(cls, source, handler):
    return core_schema.with_info_after_validator_function(
        cls._validate,
        core_schema.str_schema(),
    )
```

**Sources**: [pydantic_extra_types/phone_numbers.py:109-234](), [pydantic_extra_types/color.py:214-219]()

### 5. Error Generation Pattern

All validation errors use `PydanticCustomError` with consistent error types and contextual information. This ensures errors integrate properly with Pydantic's error handling system.

**Error Pattern:**
```python
raise PydanticCustomError(
    'error_type',  # Consistent error type string
    'error message with {context}',  # Message template
    {'context': value}  # Context dictionary (optional)
)
```

**Common Error Types:**

| Error Type | Domain | Example Usage |
|------------|--------|---------------|
| `value_error` | Generic validation | Phone number parsing failures |
| `color_error` | Color validation | Invalid color format |
| `coordinate_error` | Geographic | Latitude/longitude bounds |
| `payment_card_error` | Financial | Invalid card number |

```mermaid
graph TB
    Validator["Validation Function<br/>_validate()"]
    ExternalLib["External Library<br/>phonenumbers.parse()"]
    LibException["Library Exception<br/>NumberParseException"]
    CustomError["PydanticCustomError<br/>type='value_error'<br/>msg='...'"]
    PydanticEngine["Pydantic<br/>Validation Engine"]
    ValidationError["ValidationError<br/>with location context"]
    
    Validator -->|"Calls"| ExternalLib
    ExternalLib -.->|"Raises"| LibException
    Validator -->|"Catches and converts"| CustomError
    CustomError -->|"Propagates to"| PydanticEngine
    PydanticEngine -->|"Wraps in"| ValidationError
```

**Example:**

[pydantic_extra_types/phone_numbers.py:117-130]() demonstrates error handling:
```python
try:
    parsed_number = phonenumbers.parse(phone_number, cls.default_region_code)
except phonenumbers.phonenumberutil.NumberParseException as exc:
    raise PydanticCustomError('value_error', 'value is not a valid phone number') from exc

if not phonenumbers.is_valid_number(parsed_number):
    raise PydanticCustomError('value_error', 'value is not a valid phone number')
```

**Sources**: [pydantic_extra_types/phone_numbers.py:117-130](), [pydantic_extra_types/color.py:82-85](), [pydantic_extra_types/color.py:311-314]()

## Integration Architecture

### Validation Flow

The validation flow follows a consistent pattern across all types:

```mermaid
sequenceDiagram
    participant User
    participant Model as "BaseModel"
    participant PydanticCore as "Pydantic Core<br/>Validation Engine"
    participant Schema as "CoreSchema"
    participant CustomType as "Custom Type<br/>e.g., PhoneNumber"
    participant Validator as "_validate()<br/>method"
    participant ExternalLib as "External Library<br/>e.g., phonenumbers"
    
    User->>Model: Create instance with data
    Model->>PydanticCore: Validate fields
    PydanticCore->>Schema: Get validation schema
    Schema->>CustomType: __get_pydantic_core_schema__()
    CustomType-->>Schema: Return CoreSchema with validator
    Schema-->>PydanticCore: CoreSchema object
    PydanticCore->>Validator: Call validation function
    Validator->>ExternalLib: Parse/validate using domain logic
    ExternalLib-->>Validator: Return validated value
    Validator->>Validator: Format output
    Validator-->>PydanticCore: Return formatted string
    PydanticCore-->>Model: Validated field value
    Model-->>User: Model instance
```

**Sources**: [pydantic_extra_types/phone_numbers.py:109-131]()

### JSON Schema Generation Flow

Schema generation is decoupled from validation, allowing types to provide rich OpenAPI/JSON Schema metadata:

```mermaid
graph LR
    subgraph "Schema Generation"
        Request["model_json_schema()<br/>Request"]
        SchemaGen["Pydantic<br/>Schema Generator"]
        CustomHook["__get_pydantic_json_schema__<br/>Hook"]
        BaseSchema["handler(schema)<br/>Base JSON Schema"]
        Enhance["Update with<br/>format, pattern, etc."]
        FinalSchema["JSON Schema<br/>with metadata"]
    end
    
    Request --> SchemaGen
    SchemaGen --> CustomHook
    CustomHook --> BaseSchema
    BaseSchema --> Enhance
    Enhance --> FinalSchema
```

**Example:**

[pydantic_extra_types/phone_numbers.py:102-107]() adds format metadata:
```python
@classmethod
def __get_pydantic_json_schema__(cls, schema, handler):
    json_schema = handler(schema)
    json_schema.update({'format': 'phone'})
    return json_schema
```

[pydantic_extra_types/color.py:91-96]() adds color format:
```python
@classmethod
def __get_pydantic_json_schema__(cls, core_schema, handler):
    field_schema = {}
    field_schema.update(type='string', format='color')
    return field_schema
```

**Sources**: [pydantic_extra_types/phone_numbers.py:102-107](), [pydantic_extra_types/color.py:91-96]()

## Extension and Customization Patterns

### Configuration Through Inheritance

Types can be customized by subclassing and overriding class variables:

| Configuration Point | Type | Purpose |
|--------------------|------|---------|
| `default_region_code` | `ClassVar[str \| None]` | Default region for phone parsing |
| `supported_regions` | `list[str]` | Restrict to specific regions |
| `phone_format` | `str` | Output format (RFC3966, E164, etc.) |

**Example from tests:**

[pydantic_extra_types/phone_numbers.py:58-67]() demonstrates:
```python
class USPhone(PhoneNumber):
    default_region_code = 'US'
    supported_regions = ['US']
    phone_format = 'NATIONAL'
```

### Configuration Through Validators

Dataclass validators provide fine-grained configuration without subclassing:

```mermaid
graph TB
    subgraph "Validator Configuration"
        Dataclass["@dataclass(frozen=True)<br/>PhoneNumberValidator"]
        Fields["default_region: str<br/>number_format: str<br/>supported_regions: list"]
        PostInit["__post_init__()<br/>Validate configuration"]
        Schema["__get_pydantic_core_schema__()<br/>Build with partial()"]
    end
    
    subgraph "Usage"
        TypeAlias["USNumberType = Annotated[<br/>str, PhoneNumberValidator(...)]"]
        Model["class Model(BaseModel):<br/>phone: USNumberType"]
    end
    
    Dataclass --> Fields
    Fields --> PostInit
    PostInit --> Schema
    Schema -.->|"Used by"| TypeAlias
    TypeAlias --> Model
```

[pydantic_extra_types/phone_numbers.py:140-192]() shows validator configuration:
- Frozen dataclass ensures immutability
- `__post_init__` validates configuration at creation time
- `__get_pydantic_core_schema__` uses `functools.partial` to bind configuration

**Sources**: [pydantic_extra_types/phone_numbers.py:140-243]()

## Serialization Architecture

### Serialization Strategy Pattern

Types control their serialization through the `serialization` parameter in core schemas:

```mermaid
graph LR
    subgraph "Serialization Strategies"
        Default["Default<br/>Use validated value as-is"]
        ToString["to_string_ser_schema()<br/>Convert to string"]
        ToJSON["to_jsonable_python_ser_schema()<br/>Convert to JSON-safe type"]
        Custom["plain_serializer_function_ser_schema()<br/>Custom serialization"]
    end
    
    subgraph "Examples"
        Phone["PhoneNumber<br/>Uses default (str)"]
        Color["Color<br/>Uses to_string_ser_schema()"]
        ULID["ULID<br/>Uses custom serializer"]
    end
    
    Default -.->|"No conversion"| Phone
    ToString -.->|"Always serialize as str"| Color
    Custom -.->|"Custom logic"| ULID
```

[pydantic_extra_types/color.py:217-219]() shows string serialization:
```python
return core_schema.with_info_plain_validator_function(
    cls._validate, 
    serialization=core_schema.to_string_ser_schema()
)
```

**Sources**: [pydantic_extra_types/color.py:214-223]()

### Multiple Representation Support

Types like `Color` provide multiple output formats through public methods:

| Method | Output Format | Use Case |
|--------|--------------|----------|
| `as_hex()` | `#RGB` or `#RRGGBB` | Web/CSS |
| `as_rgb()` | `rgb(r, g, b)` | CSS |
| `as_hsl()` | `hsl(h, s%, l%)` | CSS color space |
| `as_named()` | Color name | Human-readable |
| `as_rgb_tuple()` | `(r, g, b)` or `(r, g, b, a)` | Programmatic |
| `as_hsl_tuple()` | `(h, s, l)` or `(h, s, l, a)` | Color calculations |

[pydantic_extra_types/color.py:128-236]() implements these conversion methods.

**Sources**: [pydantic_extra_types/color.py:98-236]()

## Dependency Isolation Pattern

### Lazy Import with Clear Error Messages

Types requiring optional dependencies use a **try-import pattern** with helpful error messages:

```mermaid
graph TB
    Import["try:<br/>import phonenumbers"]
    Success["phonenumbers available<br/>Define PhoneNumber class"]
    Error["ModuleNotFoundError"]
    RuntimeError["raise RuntimeError(<br/>'PhoneNumber requires phonenumbers...'<br/>'pip install phonenumbers')"]
    
    Import -->|"Success"| Success
    Import -.->|"Failure"| Error
    Error --> RuntimeError
```

[pydantic_extra_types/phone_numbers.py:18-25]() demonstrates:
```python
try:
    import phonenumbers
    from phonenumbers import PhoneNumber as BasePhoneNumber
    from phonenumbers.phonenumberutil import NumberParseException
except ModuleNotFoundError as e:
    raise RuntimeError(
        '`PhoneNumber` requires "phonenumbers" to be installed. '
        'You can install it with "pip install phonenumbers"'
    ) from e
```

This pattern:
- Fails fast with clear instructions
- Provides exact installation command
- Chains exceptions for debugging (`from e`)
- Uses `# pragma: no cover` to exclude from coverage

**Sources**: [pydantic_extra_types/phone_numbers.py:18-25]()

## Testing Architecture Patterns

### Type-Specific Test Organization

Tests are organized by type with consistent structure:

```mermaid
graph TB
    subgraph "Test Structure"
        TestFile["test_phone_numbers.py"]
        
        subgraph "Test Categories"
            ValidInput["test_phone_number_success<br/>Parametrized valid inputs"]
            InvalidInput["test_phone_number_failure<br/>Parametrized invalid inputs"]
            Configuration["test_phone_number_subclass<br/>Configuration testing"]
            Integration["test_phone_number_model<br/>BaseModel integration"]
            Serialization["test_phone_number_serialization<br/>Dump/load testing"]
        end
        
        Schema["test_json_schema.py<br/>Centralized schema tests"]
    end
    
    TestFile --> ValidInput
    TestFile --> InvalidInput
    TestFile --> Configuration
    TestFile --> Integration
    TestFile --> Serialization
    
    Integration -.->|"Also covered by"| Schema
```

[tests/test_types_color.py:10-232]() shows the pattern:
- Lines 10-72: Parametrized success cases
- Lines 74-119: Parametrized failure cases
- Lines 121-138: Model integration tests
- Lines 140-232: Specific method tests

**Sources**: [tests/test_types_color.py:1-232](), [HISTORY.md:1-193]()

## Summary: Key Architectural Principles

The `pydantic-extra-types` architecture follows these core principles:

1. **Single Responsibility**: Each type handles one validation domain
2. **Open/Closed**: Types are open for extension (subclassing) but closed for modification
3. **Dependency Inversion**: Depend on Pydantic abstractions, not concrete implementations
4. **Interface Segregation**: Provide both class-based and annotation-based interfaces
5. **Separation of Concerns**: Validation logic is separate from Pydantic integration
6. **Fail-Fast**: Invalid configurations are caught at import or initialization time
7. **Clear Error Messages**: All errors provide actionable guidance

These patterns enable the package to be:
- **Extensible**: Easy to add new types
- **Maintainable**: Each type is self-contained
- **Testable**: Clear boundaries for unit testing
- **User-Friendly**: Multiple configuration options for different use cases

**Sources**: [pydantic_extra_types/phone_numbers.py:1-246](), [pydantic_extra_types/color.py:1-599](), [pydantic_extra_types/__init__.py:1-2]()

---

