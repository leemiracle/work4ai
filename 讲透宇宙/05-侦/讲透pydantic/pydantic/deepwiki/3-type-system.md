<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic · page 3 Type System · fetched 2026-11-25 -->

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errors/usage_errors.md](docs/errors/usage_errors.md)
- [pydantic/errors.py](pydantic/errors.py)
- [pydantic/fields.py](pydantic/fields.py)
- [pydantic/types.py](pydantic/types.py)
- [pydantic/validators.py](pydantic/validators.py)
- [tests/test_types.py](tests/test_types.py)

</details>



Pydantic's type system provides specialized types for data validation, offers constrainable versions of standard Python types, and implements network-related and other utility types. This document explains the architecture and components of Pydantic's type system, how to use built-in types, and how to extend the system with custom types.

For information about validation and serialization using these types, see [Validation and Serialization](#4). For details about the schema generation process, see [Schema Generation](#5).

## Type System Architecture

Pydantic's type system extends Python's built-in type system to provide additional validation capabilities. It consists of several key components:

### Type Hierarchy and Categorization
The following diagram maps high-level type categories to their primary implementation files and classes within the codebase.

```mermaid
graph TD
    subgraph "Pydantic Type System"
        CTypes["Constrained Types"] --> |extends| BaseTypes["Python Base Types"]
        NTypes["Network Types"] --> |extends| BaseTypes
        STypes["Special Types"] --> |extends| BaseTypes
        
        CTypes --> NumericTypes["Numeric Types\n(int, float, Decimal)"]
        CTypes --> StringTypes["String Types\n(str, bytes)"]
        CTypes --> CollectionTypes["Collection Types\n(list, set, frozenset)"]
        
        NTypes --> UrlTypes["URL Types\n(AnyUrl, HttpUrl, etc.)"]
        NTypes --> EmailTypes["Email Types\n(EmailStr, NameEmail)"]
        NTypes --> IpTypes["IP Types\n(IPvAnyAddress, etc.)"]
        NTypes --> DSNTypes["DSN Types\n(PostgresDsn, RedisDsn, etc.)"]
        
        STypes --> PathTypes["Path Types\n(FilePath, DirectoryPath)"]
        STypes --> SecretTypes["Secret Types\n(SecretStr, SecretBytes)"]
        STypes --> ImportStringType["ImportString Type"]
        STypes --> JsonType["Json Type"]
        
        TypeAdapter["TypeAdapter"] --> |uses| AllTypes["All Types"]
    end

    style CTypes stroke-dasharray: 5 5
    style NTypes stroke-dasharray: 5 5
    style STypes stroke-dasharray: 5 5

    %% Code Entity Mapping
    NumericTypes -.-> [pydantic/types.py:155-748]()
    StringTypes -.-> [pydantic/types.py:749-835]()
    UrlTypes -.-> [pydantic/networks.py:42-495]()
    EmailTypes -.-> [pydantic/networks.py:534-669]()
    TypeAdapter -.-> [pydantic/type_adapter.py:89-410]()
```

Sources: [pydantic/types.py:49-114](), [pydantic/networks.py:41-67](), [pydantic/type_adapter.py:89-110]()

## Core Type Concepts

### Constrained Types and Annotations

Pydantic supports two approaches for adding constraints to types:

1.  **Constrained Type Functions**: Legacy-style functions like `conint()`, `constr()`, and `conlist()` that return a type with metadata attached.
2.  **Annotated with Field Constraints**: The modern, recommended approach using Python's `Annotated` with `Field` or `annotated_types` metadata.

The transition from legacy functions to `Annotated` is handled internally by wrapping standard types with `Strict` or `annotated_types` metadata [pydantic/types.py:236-241]().

```mermaid
graph LR
    subgraph "Constraint Methods"
        ConstrainedFunctions["Constrained Type Functions\n(conint, constr, etc.)"]
        AnnotatedField["Annotated with Field Constraints"]
    end
    
    subgraph "Validation Flow"
        Input["Input Data"] --> TypeValidation["Type Validation"] --> ConstraintValidation["Constraint Validation"] --> ValidData["Valid Data"]
    end
    
    ConstrainedFunctions --> ConstraintValidation
    AnnotatedField --> ConstraintValidation
```

Sources: [pydantic/types.py:157-241](), [pydantic/types.py:690-748](), [pydantic/fields.py:99-142]()

### Strict Mode

Pydantic allows enforcing strict type checking using the `Strict` metadata class [pydantic/types.py:122-147](). When `strict=True`, Pydantic avoids type coercion (e.g., it won't convert a string "123" to an integer 123).

| Approach | Implementation |
| :--- | :--- |
| **Strict Metadata** | `Annotated[int, Strict()]` [pydantic/types.py:123-144]() |
| **Strict Aliases** | `StrictInt`, `StrictStr`, `StrictBool` [pydantic/types.py:51-88]() |
| **Field Level** | `Field(strict=True)` [pydantic/fields.py:71]() |

Sources: [pydantic/types.py:120-150](), [pydantic/fields.py:71]()

## Sub-Topic Overviews

### Built-in and Constrained Types
Covers standard Python types and their Pydantic counterparts. This includes numeric constraints (`gt`, `lt`, `multiple_of`), string constraints (`pattern`, `max_length`), and specialized types like `SecretStr` for sensitive data [pydantic/types.py:84-86]() and `ByteSize` for human-readable data sizes [pydantic/types.py:92]().
For details, see [Built-in and Constrained Types](#3.1).

### Network Types
Provides robust validation for internet-related data. This includes URL types and specialized variants like `PostgresDsn`, `RedisDsn`, as well as email validation via `EmailStr`, `NameEmail` [pydantic/types.py:63-63](), and IP address types.
For details, see [Network Types](#3.2).

### TypeAdapter
The `TypeAdapter` class [tests/test_types.py:90-90]() allows using Pydantic's validation and serialization logic on arbitrary types (like `list[int]` or `dict[str, Any]`) without requiring a `BaseModel` subclass.
For details, see [TypeAdapter](#3.3).

### Generics and Forward References
Explains how Pydantic handles generic models, `TypeVar` usage, forward reference resolution via `NsResolver`, `model_rebuild()`, and `PydanticUndefinedAnnotation` handling [pydantic/errors.py:104-126]().
For details, see [Generics and Forward References](#3.4).

### Annotated Metadata and Custom Types
Documents the extension points for the type system, including the `Annotated` pattern, custom type creation via `__get_pydantic_core_schema__`, the `PydanticMetadata` base class, and integration with `pydantic-core` schemas [pydantic/types.py:123-123]().
For details, see [Annotated Metadata and Custom Types](#3.5).

## System Integration Diagram

The following diagram illustrates how the type system interacts with the schema generation and validation engines.

```mermaid
graph TD
    subgraph "Input Space"
        UserAnnotation["Type Annotation\n(Annotated[int, Field(gt=0)])"]
    end

    subgraph "Pydantic Logic"
        GenerateSchema["GenerateSchema\n(pydantic/_internal/_generate_schema.py)"]
        TypeAdapter["TypeAdapter\n(pydantic/type_adapter.py)"]
    end

    subgraph "Core Engine (Rust/Python)"
        CoreSchema["CoreSchema Dict\n(pydantic_core.core_schema)"]
        Validator["SchemaValidator\n(pydantic_core)"]
    end

    UserAnnotation --> GenerateSchema
    UserAnnotation --> TypeAdapter
    GenerateSchema --> CoreSchema
    TypeAdapter --> CoreSchema
    CoreSchema --> Validator
```

Sources: [tests/test_types.py:90-90](), [pydantic/types.py:109-109]()

---

