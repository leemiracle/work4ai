<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic · page 6 Advanced Features · fetched 2026-11-25 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_dataclasses.py](pydantic/_internal/_dataclasses.py)
- [pydantic/dataclasses.py](pydantic/dataclasses.py)
- [tests/test_dataclasses.py](tests/test_dataclasses.py)

</details>



This section covers Pydantic's advanced capabilities that extend beyond basic `BaseModel` usage. These features provide alternative validation interfaces, extensibility mechanisms, and specialized functionality for complex use cases.

**Scope**: This page introduces the advanced features available in Pydantic. For core model functionality, see [Core Model System](#2). For basic validation and serialization, see [Validation and Serialization](#4).

The advanced features include:
- **Dataclass Support** ([Dataclass Support](#6.1)): Validating standard and Pydantic dataclasses via `dataclass` [pydantic/dataclasses.py:66-79]().
- **Function Validation** ([Function Validation](#6.2)): The `@validate_call` decorator for function arguments.
- **RootModel and Computed Fields** ([RootModel and Computed Fields](#6.3)): Non-dict root types and computed properties.
- **Plugin System** ([Plugin System](#6.4)): Extensibility through `PydanticPluginProtocol` and `PluggableSchemaValidator` [pydantic/_internal/_dataclasses.py:24]().
- **Mypy Integration** ([Mypy Integration](#6.5)): Static type checking support via `pydantic.mypy`.
- **Experimental Features** ([Experimental Features](#6.6)): Early-access APIs and utilities.

## Overview of Advanced Features

```mermaid
graph TB
    subgraph "Core System"
        BM["BaseModel"]
        GS["GenerateSchema<br/>pydantic._internal._generate_schema"]
        VAL["SchemaValidator<br/>pydantic_core"]
        SER["SchemaSerializer<br/>pydantic_core"]
    end
    
    subgraph "Advanced Interfaces"
        DC["dataclass()<br/>pydantic.dataclasses"]
        TA["TypeAdapter"]
        VC["validate_call"]
        RM["RootModel"]
    end
    
    subgraph "Extensibility"
        PLUGIN["PydanticPluginProtocol"]
        PLUGVAL["PluggableSchemaValidator<br/>pydantic.plugin._schema_validator"]
        MYPY["pydantic.mypy"]
    end
    
    subgraph "Specialized Features"
        CF["computed_field"]
        DC_REBUILD["rebuild_dataclass<br/>pydantic.dataclasses"]
        TA_REBUILD["TypeAdapter.rebuild"]
    end
    
    DC --> GS
    TA --> GS
    VC --> GS
    RM --> BM
    
    GS --> VAL
    VAL --> PLUGVAL
    PLUGIN --> PLUGVAL
    
    CF --> SER
    
    DC_REBUILD --> DC
    TA_REBUILD --> TA
    
    MYPY -.static analysis.-> BM
    MYPY -.static analysis.-> DC
    
    style DC stroke-dasharray: 5 5
    style TA stroke-dasharray: 5 5
    style VC stroke-dasharray: 5 5
```

**Diagram: Advanced Features Architecture**

Sources: [pydantic/dataclasses.py:1-26](), [pydantic/_internal/_dataclasses.py:24-60]()

## Dataclass Support

Pydantic provides comprehensive support for Python dataclasses through the `@dataclass` decorator. This feature enables validation on dataclass instances while maintaining compatibility with the standard library's `dataclasses` module [pydantic/dataclasses.py:83-87](). Internal routines like `complete_dataclass` and `set_dataclass_fields` handle field collection and schema compilation [pydantic/_internal/_dataclasses.py:65-113]().

### Dataclass Creation Flow

```mermaid
graph TB
    USER["User Code:<br/>@pydantic.dataclasses.dataclass"]
    
    DECORATOR["dataclass()<br/>pydantic/dataclasses.py"]
    
    CREATE["create_dataclass()<br/>pydantic/dataclasses.py"]
    
    CHECK["is_model_class()<br/>pydantic/dataclasses.py"]
    
    CONFIG["ConfigWrapper<br/>pydantic/_internal/_config.py"]
    
    COMPLETE["complete_dataclass()<br/>pydantic/_internal/_dataclasses.py"]
    
    FIELDS["set_dataclass_fields()<br/>pydantic/_internal/_dataclasses.py"]
    
    SCHEMA["GenerateSchema.generate_schema()"]
    
    VALIDATOR["create_schema_validator()<br/>pydantic/plugin/_schema_validator.py"]
    
    INIT["Custom __init__<br/>validates with ArgsKwargs"]
    
    USER --> DECORATOR
    DECORATOR --> CREATE
    CREATE --> CHECK
    CHECK --> CONFIG
    CONFIG --> COMPLETE
    COMPLETE --> FIELDS
    COMPLETE --> SCHEMA
    SCHEMA --> VALIDATOR
    CREATE --> INIT
```

**Diagram: Dataclass Decorator Flow**

Sources: [pydantic/dataclasses.py:115-182](), [pydantic/_internal/_dataclasses.py:85-132]()

Pydantic dataclasses support `ConfigDict` options such as `validate_assignment` [tests/test_dataclasses.py:120-129](). For complete details, see [Dataclass Support](#6.1).

## Function Validation

The `@validate_call` decorator allows Pydantic to validate arguments and return values for any Python function, method, or lambda. It wraps functions using `ValidateCallWrapper` to enforce type safety and runtime parsing at call time.

For details, see [Function Validation](#6.2).

Sources: [pydantic/_internal/_dataclasses.py:1-182]()

## RootModel and Computed Fields

`RootModel` is used for models where the root value is not a dictionary (e.g., a list of strings or a single integer). The `@computed_field` decorator allows including properties in the model's serialized output.

- **RootModel**: Useful for defining custom root types that still benefit from Pydantic's validation and JSON schema generation [tests/test_dataclasses.py:37]().
- **Computed Fields**: Enables properties to be treated as fields during serialization, supporting features like `exclude_if` [tests/test_dataclasses.py:192-195]().

For details, see [RootModel and Computed Fields](#6.3).

Sources: [tests/test_dataclasses.py:37-208]()

## Plugin System

Pydantic's plugin system allows third-party libraries to hook into the validation lifecycle.

- **PluggableSchemaValidator**: Wraps the core validator to provide hooks like `on_validate_python` [pydantic/_internal/_dataclasses.py:24]().
- **PydanticPluginProtocol**: The interface that plugins must implement to receive validation events.

For details, see [Plugin System](#6.4).

Sources: [pydantic/_internal/_dataclasses.py:24-60]()

## Mypy Integration

The Pydantic Mypy plugin (`pydantic.mypy`) provides enhanced static type checking for Pydantic models and dataclasses. It handles dynamic behaviors like `create_model` and ensures that field types and configurations are correctly interpreted by Mypy.

For details, see [Mypy Integration](#6.5).

Sources: [pydantic/_internal/_dataclasses.py:1-60]()

## Experimental Features

Pydantic includes experimental APIs that are subject to change but provide early access to new functionality.

- **Pipeline API**: Advanced validation chaining using `validate_as`, `transform`, and constraints.
- **Arguments Schema**: The `generate_arguments_schema` utility for generating schemas directly from function signatures.

For details, see [Experimental Features](#6.6).

Sources: [pydantic/dataclasses.py:1-182](), [pydantic/_internal/_dataclasses.py:1-182](), [tests/test_dataclasses.py:1-211]()

---

