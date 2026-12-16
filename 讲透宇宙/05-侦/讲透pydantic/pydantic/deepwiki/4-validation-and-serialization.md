<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic · page 4 Validation and Serialization · fetched 2026-11-25 -->

# Validation and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_decorators.py](pydantic/_internal/_decorators.py)
- [pydantic/functional_serializers.py](pydantic/functional_serializers.py)
- [tests/test_computed_fields.py](tests/test_computed_fields.py)
- [tests/test_serialize.py](tests/test_serialize.py)
- [tests/test_validators.py](tests/test_validators.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Pydantic's validation and serialization pipelines—the core mechanisms that transform raw input data into validated model instances and convert those instances back into output formats. The actual execution is handled by Rust-based components in `pydantic-core`, while Python decorators (`@field_validator`, `@model_validator`, `@field_serializer`, `@model_serializer`) and functional validators/serializers provide customization hooks.

As a parent page, this overview covers the architectural flow and links to detailed child pages:
- For field and model validators, validation modes (`before`/`after`/`wrap`/`plain`), and functional validators (`BeforeValidator`, `AfterValidator`, etc.), see [Validators](#4.1) [pydantic/_internal/_decorators.py:31-76](), [pydantic/functional_serializers.py]().
- For field and model serializers, computed fields (`@computed_field`), and conditional serialization (`exclude_if`), see [Serializers](#4.2) [pydantic/_internal/_decorators.py:92-132](), [tests/test_computed_fields.py:28-68]().
- For JSON dumping (`model_dump_json`), custom encoders, and `pydantic-core` JSON integration, see [JSON Conversion](#4.3).
- For `ValidationError` structures, error types (`PydanticCustomError`), and usage errors (`PydanticUserError`), see [Error Handling](#4.4) [tests/test_errors.py]().

Sources: [pydantic/_internal/_decorators.py:30-148](), [pydantic/functional_serializers.py:21-87]()

## System Architecture

Validation and serialization operate as a multi-stage pipeline. The system bridges Python-facing classes (`BaseModel`, `TypeAdapter`) with Rust execution engines (`SchemaValidator`, `SchemaSerializer`) via internal decorator metadata containers.

### Pipeline and Code Entity Mapping

The diagram below maps the architectural flow from Python entry points to core Rust execution engines and internal metadata classes defined in `pydantic/_internal/_decorators.py`.

```mermaid
graph TB
    subgraph "PythonEntryPoints"
        BM["BaseModel.__init__"]
        MV["BaseModel.model_validate"]
        TA["TypeAdapter.validate_python"]
    end
    
    subgraph "MetadataContainers"
        FVDI["FieldValidatorDecoratorInfo"]
        MVDI["ModelValidatorDecoratorInfo"]
        FSDI["FieldSerializerDecoratorInfo"]
        MSDI["ModelSerializerDecoratorInfo"]
    end
    
    subgraph "RustEngine"
        SV["SchemaValidator"]
        SS["SchemaSerializer"]
    end
    
    subgraph "OutputMethods"
        MD["BaseModel.model_dump"]
        MDJ["BaseModel.model_dump_json"]
    end
    
    BM --> FVDI
    MV --> FVDI
    TA --> FVDI
    FVDI --> SV
    SV --> MVDI
    
    MVDI --> SS
    SS --> FSDI
    FSDI --> MSDI
    MSDI --> MD
    MSDI --> MDJ
```

Sources: [pydantic/_internal/_decorators.py:31-147](), [tests/test_validators.py:50-130]()

## Validation Pipeline Overview

The validation pipeline processes incoming payloads through pre-validation, core parsing, post-validation, and model-level validation stages. 

- **Pre-validation**: Intercepts raw input before core parsing using `FieldValidatorDecoratorInfo(mode='before')` [pydantic/_internal/_decorators.py:55-76]().
- **Core Validation**: Executes type-checking, coercions, and constraints inside `SchemaValidator` (Rust engine).
- **Post-validation**: Refines parsed values via `FieldValidatorDecoratorInfo(mode='after')` or `mode='wrap'` [pydantic/_internal/_decorators.py:55-76](), [tests/test_validators.py:98-107]().
- **Model Validation**: Validates the assembled model state using `@model_validator` handlers [pydantic/_internal/_decorators.py:134-145]().

For deep dives into writing custom validation logic, see [Validators](#4.1).

Sources: [pydantic/_internal/_decorators.py:55-145](), [tests/test_validators.py:98-128]()

## Serialization Pipeline Overview

Serialization converts validated model instances into dictionaries, primitives, or JSON strings.

- **Field Serialization**: Customizes individual field outputs via `@field_serializer` or `PlainSerializer` / `WrapSerializer` [pydantic/_internal/_decorators.py:92-112](), [pydantic/functional_serializers.py:21-147]().
- **Core Serialization**: Traverses model attributes using `SchemaSerializer` to convert types into JSON-serializable structures.
- **Model Serialization**: Applies model-level overrides via `@model_serializer` [pydantic/_internal/_decorators.py:115-132]().
- **Computed Fields**: Evaluates properties decorated with `@computed_field` and injects them into the serialization dictionary [tests/test_computed_fields.py:28-68]().

For detailed configuration options, conditional serialization (`exclude_if`), and polymorphic serializers, see [Serializers](#4.2).

Sources: [pydantic/_internal/_decorators.py:92-132](), [pydantic/functional_serializers.py:21-147](), [tests/test_computed_fields.py:28-68]()

## JSON Conversion

Pydantic supports high-performance JSON parsing and generation via `pydantic-core`. Models can be serialized directly to JSON strings using `model_dump_json()` or validated from JSON via `model_validate_json()`.

For details on custom encoders, the `Json` type wrapper, and serialization options, see [JSON Conversion](#4.3).

Sources: [tests/test_serialize.py:35-44]()

## Error Handling

When validation fails, `pydantic-core` raises a `ValidationError` containing structured error details. Pydantic also defines custom errors like `PydanticCustomError` for use within validators and `PydanticUserError` for configuration issues.

For a complete reference on error structures, exception handling patterns, and custom error messages, see [Error Handling](#4.4).

Sources: [tests/test_validators.py:116-126](), [tests/test_errors.py:11-45]()

---

