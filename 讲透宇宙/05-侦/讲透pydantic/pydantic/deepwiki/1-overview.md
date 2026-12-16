<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/extra/tweaks.css](docs/extra/tweaks.css)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/theme/main.html](docs/theme/main.html)
- [mkdocs.yml](mkdocs.yml)
- [pydantic-core/Cargo.lock](pydantic-core/Cargo.lock)
- [pydantic-core/Cargo.toml](pydantic-core/Cargo.toml)
- [pydantic-core/src/validators/uuid.rs](pydantic-core/src/validators/uuid.rs)
- [pydantic-core/tests/validators/test_uuid.py](pydantic-core/tests/validators/test_uuid.py)
- [pydantic/_internal/_model_construction.py](pydantic/_internal/_model_construction.py)
- [pydantic/main.py](pydantic/main.py)
- [pydantic/version.py](pydantic/version.py)
- [tests/test_construction.py](tests/test_construction.py)
- [tests/test_create_model.py](tests/test_create_model.py)
- [tests/test_edge_cases.py](tests/test_edge_cases.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_private_attributes.py](tests/test_private_attributes.py)

</details>



## Purpose and Scope

This page provides a high-level introduction to Pydantic, its architecture, and its core systems. It explains what Pydantic is, how it is structured internally, and how the major components interact to provide data validation and serialization capabilities.

For detailed information about specific subsystems and onboarding workflows:
- For installation, optional extras, contributing workflow, Makefile tasks, and repository layout, see [Getting Started](#1.1).
- For motivation, performance claims, ecosystem integrations, and documentation site plugins, see [Why Pydantic](#1.2).
- For detailed core model systems, see [Core Model System](#2).
- For type system details, see [Type System](#3).
- For validation and serialization mechanisms, see [Validation and Serialization](#4).
- For schema generation internals, see [Schema Generation](#5).

Sources: [README.md:1-16](), [docs/index.md:13-91]()

## What is Pydantic?

Pydantic is the most widely used data validation library for Python [docs/index.md:13-13](). According to [README.md:13-16](), it is described as "Data validation using Python type hints."

**Core Purpose**: Transform unvalidated input data into validated Python objects using type annotations, while providing serialization capabilities and JSON Schema generation [docs/index.md:81-86]().

**Key Characteristics**:
- **Type-hint driven**: Validation rules are expressed through Python type annotations [docs/why.md:7-14]().
- **High performance**: Core validation logic is implemented in Rust via `pydantic-core` [docs/why.md:54-58]().
- **Python 3.10+ support**: As specified in `pyproject.toml`.
- **Two validation modes**: Strict mode (no coercion) and lax mode (with type coercion) [docs/index.md:84-84]().
- **Monorepo Structure**: The `pydantic-core` codebase is integrated directly within the main `pydantic` repository structure [HISTORY.md:117-118]().

Sources: [README.md:1-16](), [docs/index.md:13-91](), [docs/why.md:7-58](), [HISTORY.md:117-118]()

## System Architecture

Pydantic consists of several layered components. The high-level architecture separates the Python-based schema definition and generation from the Rust-based validation engine.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "User Code"
        UserModels["BaseModel subclasses"]
        TypeAnnotations["int, str, List, etc."]
    end
    
    subgraph "API Layer - pydantic/"
        BaseModelCls["BaseModel (pydantic/main.py)"]
        TypeAdapterCls["TypeAdapter (pydantic/type_adapter.py)"]
        DataclassesCls["Dataclasses (@dataclass) (pydantic/dataclasses.py)"]
        ValidateCallCls["ValidateCall (@validate_call) (pydantic/validate_call_decorator.py)"]
        RootModelCls["RootModel (pydantic/root_model.py)"]
        FieldFunc["Field() (pydantic/fields.py)"]
    end
    
    subgraph "Schema Generation - pydantic/_internal/"
        GenerateSchemaCls["GenerateSchema (_generate_schema.py)"]
        FieldCollector["FieldCollector (_model_construction.py)"]
        TypeResolver["TypeResolver (_forward_ref.py)"]
        GenerateJsonSchemaCls["GenerateJsonSchema (json_schema.py)"]
    end
    
    subgraph "Validation Engine - pydantic-core (Rust/Python)"
        CoreSchemaDict["CoreSchema (dict representation)"]
        SchemaValidatorCls["SchemaValidator (pydantic-core)"]
        SchemaSerializerCls["SchemaSerializer (pydantic-core)"]
    end
    
    subgraph "Configuration"
        ConfigDictCls["ConfigDict (pydantic/config.py)"]
        FieldInfoCls["FieldInfo (pydantic/fields.py)"]
    end
    
    UserModels --> BaseModelCls
    UserModels --> TypeAdapterCls
    UserModels --> DataclassesCls
    UserModels --> ValidateCallCls
    TypeAnnotations --> FieldFunc
    
    BaseModelCls --> FieldCollector
    TypeAdapterCls --> GenerateSchemaCls
    DataclassesCls --> FieldCollector
    ValidateCallCls --> GenerateSchemaCls
    RootModelCls --> BaseModelCls
    
    FieldCollector --> TypeResolver
    TypeResolver --> GenerateSchemaCls
    FieldFunc --> FieldInfoCls
    FieldInfoCls --> GenerateSchemaCls
    ConfigDictCls --> GenerateSchemaCls
    
    GenerateSchemaCls --> CoreSchemaDict
    CoreSchemaDict --> SchemaValidatorCls
    CoreSchemaDict --> SchemaSerializerCls
    GenerateSchemaCls --> GenerateJsonSchemaCls
```

Sources: [pydantic/main.py:1-136](), [pydantic/_internal/_model_construction.py:87-135](), [pydantic/version.py:39-39]()

## Main Entry Points

Pydantic provides several primary entry points for data validation:

| Entry Point | File Location | Primary Use Case |
|-------------|---------------|------------------|
| `BaseModel` | [pydantic/main.py:136-157]() | Defining structured data models as classes |
| `TypeAdapter` | `pydantic/type_adapter.py` | Validating arbitrary types without defining a model |
| `@dataclass` | `pydantic/dataclasses.py` | Enhancing standard dataclasses with validation |
| `@validate_call` | `pydantic/validate_call_decorator.py` | Adding validation to function arguments |
| `RootModel` | `pydantic/root_model.py` | Wrapping a single value with validation |

### Data Flow: BaseModel Initialization

When a user initializes a `BaseModel`, the data is passed to the `SchemaValidator` generated during class construction.

```mermaid
graph LR
    UserCall["User calls User(**data)"]
    InitMethod["BaseModel.__init__ (pydantic/main.py)"]
    Validator["__pydantic_validator__ (SchemaValidator)"]
    Instance["Validated Instance (with __dict__)"]
    
    UserCall --> InitMethod
    InitMethod --> Validator
    Validator --> Instance
```

Sources: [pydantic/main.py:136-157](), [docs/index.md:97-133]()

## The Python-Rust Split (`pydantic-core`)

Pydantic V2 is split into two major parts: the Python frontend (`pydantic`) and the Rust backend (`pydantic-core`).

1. **`pydantic` (Python)**: Handles high-level logic, schema generation (translating Python types to a format Rust understands), configuration, and public APIs.
2. **`pydantic-core` (Rust)**: Contains the high-performance validation and serialization engine. It consumes a `CoreSchema` (a Python dictionary) to build a `SchemaValidator` [pydantic/version.py:7-7]().

### Monorepo Integration
The `pydantic-core` package is developed within the monorepo structure, ensuring tight synchronization between Python frontend releases and Rust core engine updates [HISTORY.md:117-118]().

Sources: [pydantic/version.py:7-22](), [HISTORY.md:117-118]()

## Core Dependencies

Pydantic relies on several core dependencies:
- **`pydantic-core`**: The underlying high-performance validation engine [pydantic/version.py:7-7]().
- **`typing-extensions`**: Backports and extensions of typing primitives.
- **`annotated-types`**: Reusable constraint types for `Annotated` annotations.

Sources: [pydantic/version.py:22-79]()

## Schema Generation and Validation Pipeline

The pipeline transforms Python annotations into a `CoreSchema`, which is then compiled by the Rust engine.

```mermaid
graph TB
    subgraph "Phase 1: Schema Generation (Python)"
        Annotations["Annotations (__annotations__)"] --> GenerateSchema["GenerateSchema (_internal/_generate_schema.py)"]
        FieldDefs["Field Definitions (FieldInfo)"] --> GenerateSchema
        GenerateSchema --> CoreSchema["CoreSchema (Dictionary)"]
    end
    
    subgraph "Phase 2: Compilation (Rust)"
        CoreSchema --> SchemaValidator["SchemaValidator (pydantic-core)"]
        CoreSchema --> SchemaSerializer["SchemaSerializer (pydantic-core)"]
    end
    
    subgraph "Phase 3: Execution"
        InputData["Input Data"] --> ValidatePython["SchemaValidator.validate_python()"]
        ValidatePython --> ValidatedObj["Validated Object"]
        ValidatedObj --> Serialize["SchemaSerializer.to_python() / to_json()"]
    end
```

Sources: [pydantic/_internal/_model_construction.py:87-135](), [pydantic/version.py:39-39]()

## Configuration and Versioning

### Configuration
Models are configured via `ConfigDict`, which controls behaviors such as `strict` mode, extra field handling (`extra`), and immutability (`frozen`) [docs/index.md:84-85]().

### Versioning
Pydantic checks the `pydantic-core` version at runtime to ensure compatibility between the Python package and the compiled Rust extension [pydantic/version.py:77-83]().
- **Current Pydantic Version**: `2.14.0b2` [pydantic/version.py:11-11]()
- **Required Core Version**: `2.49.0` [pydantic/version.py:22-22]()

Sources: [pydantic/version.py:11-83]()

## Development Infrastructure

The codebase uses modern Python packaging and tooling:
- **Build System**: `hatchling`
- **Dependency Management**: `uv` workspace integration
- **Linting & Formatting**: `ruff`
- **Testing**: `pytest`
- **Documentation**: `mkdocs` with the `material` theme and `mkdocstrings` [mkdocs.yml:6-10]()

Sources: [mkdocs.yml:6-10]()

---

