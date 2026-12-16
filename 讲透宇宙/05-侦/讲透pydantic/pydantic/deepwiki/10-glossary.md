<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic · page 10 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errors/usage_errors.md](docs/errors/usage_errors.md)
- [pydantic/_internal/_core_metadata.py](pydantic/_internal/_core_metadata.py)
- [pydantic/_internal/_generate_schema.py](pydantic/_internal/_generate_schema.py)
- [pydantic/_internal/_model_construction.py](pydantic/_internal/_model_construction.py)
- [pydantic/errors.py](pydantic/errors.py)
- [pydantic/fields.py](pydantic/fields.py)
- [pydantic/json_schema.py](pydantic/json_schema.py)
- [pydantic/main.py](pydantic/main.py)
- [pydantic/types.py](pydantic/types.py)
- [pydantic/validators.py](pydantic/validators.py)
- [tests/test_construction.py](tests/test_construction.py)
- [tests/test_create_model.py](tests/test_create_model.py)
- [tests/test_edge_cases.py](tests/test_edge_cases.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_private_attributes.py](tests/test_private_attributes.py)
- [tests/test_types.py](tests/test_types.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the Pydantic repository. It is intended to help onboarding engineers navigate the intersection of Python type hints, Pydantic's internal logic, and the Rust-based `pydantic-core` engine.

## Core Concepts

### CoreSchema
The fundamental data structure that defines how a type should be validated and serialized. It is a dictionary-like structure that is passed from the Python layer to `pydantic-core`.
*   **Implementation**: Defined as a type alias in `pydantic_core`.
*   **Generation**: The `GenerateSchema` class in `pydantic/_internal/_generate_schema.py` is responsible for traversing Python types and producing these dictionaries. [pydantic/_internal/_generate_schema.py:1-50]()
*   **Sources**: [pydantic/_internal/_generate_schema.py:1-50](), [pydantic/main.py:63]()

### FieldInfo
A container for metadata about a specific field on a `BaseModel` or Pydantic dataclass. It stores information such as default values, aliases, and validation constraints (e.g., `gt`, `max_length`).
*   **Implementation**: `pydantic.fields.FieldInfo` [pydantic/fields.py:99-142]().
*   **Usage**: Accessed via `BaseModel.model_fields` [pydantic/main.py:145-145]().
*   **Sources**: [pydantic/fields.py:107-150](), [pydantic/main.py:145-145]()

### ConfigDict
A TypedDict used to configure model-level behavior, such as whether to allow extra fields, if the model is frozen, or the naming strategy for aliases.
*   **Implementation**: `pydantic.config.ConfigDict` [pydantic/config.py:1-50]().
*   **Internal Wrapper**: The `ConfigWrapper` class is used internally to resolve configuration with inheritance [pydantic/_internal/_config.py:82-82]().
*   **Sources**: [pydantic/config.py:1-50](), [pydantic/_internal/_config.py:82-82]()

---

## System Architecture Diagrams

### From Python Type to Core Schema
The following diagram illustrates how Pydantic bridges the "Natural Language Space" (Python Type Hints) to the "Code Entity Space" (CoreSchema).

```mermaid
graph TD
    subgraph "Natural Language Space (Python Definitions)"
        UserType["User Defined Type (e.g. str, int, BaseModel)"]
    end

    subgraph "Code Entity Space (Pydantic Internals)"
        GS["GenerateSchema (pydantic/_internal/_generate_schema.py)"]
        FI["FieldInfo (pydantic/fields.py)"]
        CS["CoreSchema (pydantic_core.CoreSchema)"]
    end

    UserType -->|Inspected by| GS
    FI -->|Metadata provided to| GS
    GS -->|Produces| CS
    CS -->|Consumed by| SV["SchemaValidator (pydantic_core.SchemaValidator)"]
```
**Sources**: [pydantic/_internal/_generate_schema.py:1-100](), [pydantic/fields.py:107-120]()

### Validation Execution Flow
This diagram shows the relationship between the Python `BaseModel` and the Rust `pydantic-core` engine during validation.

```mermaid
graph LR
    subgraph "Python Space"
        BM["BaseModel (pydantic/main.py)"]
        VAL["model_validate() (pydantic/main.py)"]
    end

    subgraph "Rust Space (pydantic-core)"
        SV["SchemaValidator (pydantic_core.SchemaValidator)"]
        Input["Input Data (Dict/JSON)"]
    end

    BM -->|Holds reference to| SV
    VAL -->|Calls| SV
    Input --> SV
    SV -->|Returns validated data or| VE["ValidationError (pydantic_core.ValidationError)"]
```
**Sources**: [pydantic/main.py:143-144](), [pydantic/main.py:530-550]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Alias** | An alternative name for a field, used during validation or serialization. | [pydantic/fields.py:125-128]() |
| **Computed Field** | A property decorated with `@computed_field` that is included in the model's serialized output. | [pydantic/fields.py:38-38](), [pydantic/main.py:69]() |
| **Discriminated Union** | A union type where a specific field (the "discriminator") is used to determine which variant to validate against. | [pydantic/_internal/_discriminated_union.py:1-20]() |
| **ForwardRef** | A reference to a type that has not yet been defined, usually resolved using `NsResolver`. | [pydantic/_internal/_forward_ref.py:1-23]() |
| **IncEx** | Internal type alias for "Include/Exclude" sets or mappings used in `model_dump`. | [pydantic/main.py:77-79]() |
| **Mock Validator** | A placeholder validator used when a model is not yet fully built (e.g., due to circular references). | [pydantic/_internal/_mock_val_ser.py:114-114]() |
| **NsResolver** | Namespace Resolver; a utility to handle scope and resolve type names in different modules. | [pydantic/_internal/_namespace_utils.py:115-115]() |
| **Strict Mode** | A validation mode where Pydantic does not attempt to coerce types (e.g., "123" will not be converted to `int`). | [pydantic/types.py:121-141]() |
| **TypeAdapter** | A tool to validate and serialize types that are not `BaseModel` subclasses. | [pydantic/type_adapter.py:1-50]() |

---

## Internal Attributes
Pydantic uses several "dunder-like" attributes prefixed with `__pydantic_` to store internal state on classes and instances.

*   `__pydantic_complete__`: Whether model building is completed, or if there are still undefined fields. [pydantic/main.py:147]()
*   `__pydantic_core_schema__`: The core schema of the model. [pydantic/main.py:148]()
*   `__pydantic_custom_init__`: Whether the model has a custom `__init__` function. [pydantic/main.py:149]()
*   `__pydantic_decorators__`: Metadata containing the decorators defined on the model. [pydantic/main.py:150-152]()
*   `__pydantic_extra__`: A dictionary holding extra fields if `model_config['extra'] == 'allow'`. [pydantic/main.py:148-149]()
*   `__pydantic_fields__`: A mapping of field names to `FieldInfo` objects. [pydantic/main.py:145]()
*   `__pydantic_fields_set__`: A set containing the names of fields that were explicitly set during initialization. [pydantic/main.py:111]()
*   `__pydantic_generic_metadata__`: A dictionary containing metadata about generic Pydantic models. [pydantic/main.py:153-156]()
*   `__pydantic_parent_namespace__`: Parent namespace of the model, used for automatic rebuilding of models. [pydantic/main.py:157]()
*   `__pydantic_post_init__`: The name of the post-init method for the model, if defined. [pydantic/main.py:158]()
*   `__pydantic_private__`: A dictionary holding values for `PrivateAttr` fields. [pydantic/main.py:121]()
*   `__pydantic_serializer__`: The `SchemaSerializer` instance from `pydantic-core`. [pydantic/main.py:142-142]()
*   `__pydantic_validator__`: The `SchemaValidator` instance from `pydantic-core`. [pydantic/main.py:143-143]()

**Sources**: [pydantic/main.py:119-158]()

## Abbreviations

*   **AD**: Annotated Dataclass (internal reference to Pydantic-enhanced dataclasses).
*   **JSON Schema**: The standard schema format generated via `GenerateJsonSchema`. [pydantic/json_schema.py:64-64]()
*   **PEP 440**: The Python versioning specification Pydantic follows. [pydantic/version.py:11-19]()
*   **V1 Namespace**: Refers to the legacy Pydantic V1 code maintained under `pydantic.v1`. [pydantic/main.py:53-53]()

**Sources**: [pydantic/version.py:1-20](), [pydantic/json_schema.py:1-10]()