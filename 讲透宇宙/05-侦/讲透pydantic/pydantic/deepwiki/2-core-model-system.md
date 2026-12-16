<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic · page 2 Core Model System · fetched 2026-11-25 -->

# Core Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_model_construction.py](pydantic/_internal/_model_construction.py)
- [pydantic/main.py](pydantic/main.py)
- [tests/test_construction.py](tests/test_construction.py)
- [tests/test_create_model.py](tests/test_create_model.py)
- [tests/test_edge_cases.py](tests/test_edge_cases.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_private_attributes.py](tests/test_private_attributes.py)

</details>



The Core Model System is the foundation of Pydantic, providing the `BaseModel` class [pydantic/main.py:136-136]() and its associated infrastructure for defining data models with validation and serialization capabilities. This system encompasses the model metaclass, field system, configuration mechanism, and the lifecycle from model definition to instantiation.

**Scope**: This document covers the fundamental model system components. For details on specific sub-topics, see the following child pages:
- [BaseModel](#2.1) — Methods, initialization, and construction patterns.
- [Field System](#2.2) — `Field` function, `FieldInfo`, and metadata.
- [Model Configuration](#2.3) — `ConfigDict` and `model_config` behavior.
- [Internal Architecture](#2.4) — `ModelMetaclass`, schema compilation, and lifecycle.

## System Overview

The Core Model System consists of four primary layers working together to transform Python class definitions into high-performance validation engines powered by `pydantic-core`.

### Model Entity Mapping
The following diagram bridges the natural language concepts of the model system to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Def["Model Definition"]
        Proc["Metaclass Processing"]
        Runtime["Runtime Validation"]
        Output["Data Output"]
    end

    subgraph "Code Entity Space"
        BM["BaseModel<br/>pydantic/main.py"]
        MMC["ModelMetaclass<br/>pydantic/_internal/_model_construction.py"]
        SV["SchemaValidator<br/>pydantic_core"]
        SS["SchemaSerializer<br/>pydantic_core"]
    end

    Def --- BM
    Proc --- MMC
    Runtime --- SV
    Output --- SS
```

**Key Components**:
- **`BaseModel`**: The primary user-facing base class for all Pydantic models [pydantic/main.py:136-136]().
- **`ModelMetaclass`**: Orchestrates field collection, decorators, and schema compilation [pydantic/_internal/_model_construction.py:87-88]().
- **`ConfigDict`**: Defines model-wide configuration and behavior options [pydantic/main.py:53-53]().

Sources: [pydantic/main.py:53-136](), [pydantic/_internal/_model_construction.py:87-88]()

## BaseModel Class Structure

`BaseModel` provides the interface for validation, serialization, copying, and programmatic construction. It maintains several internal attributes (prefixed with `__pydantic_`) that store compiled validation logic and metadata.

### Core Model Attributes
| Attribute | Type | Description |
|-----------|------|-------------|
| `model_config` | `ConfigDict` | Model-wide configuration dictionary. |
| `__pydantic_fields__` | `dict[str, FieldInfo]` | Metadata for all defined model fields. |
| `__pydantic_validator__` | `SchemaValidator` | The compiled Rust-based validation engine. |
| `__pydantic_serializer__` | `SchemaSerializer` | The compiled Rust-based serialization engine. |
| `__pydantic_core_schema__` | `CoreSchema` | The intermediate core schema representation. |

### Model Lifecycle
The lifecycle of a model spans from class definition time via metaclass processing to runtime instantiation and validation.

```mermaid
sequenceDiagram
    participant MMC as ModelMetaclass
    participant CF as collect_model_fields
    participant GS as GenerateSchema
    participant SV as SchemaValidator
    participant BM as BaseModel Instance

    Note over MMC, CF: Class Definition Time
    MMC->>CF: "Extract annotations and Field()"
    CF-->>MMC: "dict[str, FieldInfo]"
    MMC->>GS: "generate_schema(cls)"
    GS-->>MMC: "CoreSchema dict"
    MMC->>SV: "init(CoreSchema)"
    
    Note over BM, SV: Runtime
    BM->>SV: "validate_python(data)"
    SV-->>BM: "Validated __dict__"
```

For details on initialization and methods like `model_validate`, `model_dump`, and `create_model`, see [BaseModel](#2.1).

Sources: [pydantic/main.py:136-157](), [pydantic/_internal/_model_construction.py:87-162]()

## Field System

Fields are the individual attributes of Pydantic models, defined using standard type annotations optionally wrapped with the `Field()` function or `Annotated` metadata.

- **`FieldInfo`**: The internal container holding field metadata, default values, constraints, and alias definitions.
- **`Field()`**: The primary user-facing function used to configure `FieldInfo` instances.
- **Private Attributes**: Defined using `PrivateAttr` [tests/test_private_attributes.py:16-16]() or leading underscores, these are excluded from standard model fields and validation payloads.

For details on aliases (`AliasPath`, `AliasChoices`), constraints, metadata, and `PrivateAttr`, see [Field System](#2.2).

Sources: [tests/test_private_attributes.py:16-16](), [tests/test_construction.py:7-7]()

## Model Configuration

Configuration allows fine-grained control over model behavior, such as handling extra fields, enforcing immutability (`frozen`), or configuring alias generators.

- **`ConfigDict`**: A TypedDict defining all available configuration keys and their expected types.
- **`ConfigWrapper`**: An internal utility used by `ModelMetaclass` to merge and normalize configuration across inheritance hierarchies [pydantic/_internal/_model_construction.py:119-119]().

For a complete breakdown of configuration options and inheritance rules, see [Model Configuration](#2.3).

Sources: [pydantic/_internal/_model_construction.py:119-119]()

## Internal Architecture

The internal machinery of Pydantic bridges Python class definitions and the high-performance `pydantic-core` Rust engine.

1. **Metaclass Orchestration**: `ModelMetaclass` intercepts class creation to inspect namespaces and trigger schema building [pydantic/_internal/_model_construction.py:87-133]().
2. **Field Collection**: Parses type annotations and resolves `FieldInfo` objects [pydantic/_internal/_model_construction.py:117-125]().
3. **Namespace Resolution**: Managed via `NsResolver` to handle forward references and deferred evaluation [pydantic/_internal/_model_construction.py:39-39]().
4. **Mock Validation/Serialization**: Temporary mock validators are assigned during circular or deferred model builds until `model_rebuild()` is invoked [pydantic/_internal/_model_construction.py:38-38]().

For a deep dive into the internal compilation architecture and metaclass execution flow, see [Internal Architecture](#2.4).

Sources: [pydantic/_internal/_model_construction.py:38-133]()

---

