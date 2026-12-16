<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic · page 5 Schema Generation · fetched 2026-11-25 -->

# Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_core_metadata.py](pydantic/_internal/_core_metadata.py)
- [pydantic/_internal/_generate_schema.py](pydantic/_internal/_generate_schema.py)
- [pydantic/json_schema.py](pydantic/json_schema.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)

</details>



## Purpose and Scope

This page documents Pydantic's schema generation system, which converts Python type annotations into executable validation schemas. The system transforms type hints, field definitions, and constraints into `pydantic-core` `CoreSchema` objects that drive validation and serialization, as well as generating JSON Schemas for documentation and client generation.

As a parent page, this overview outlines the high-level architecture. For detailed technical information, refer to the child pages:
- **Core Schema Generation**: Detailed look at the `GenerateSchema` class [pydantic/_internal/_generate_schema.py:335-368](), schema types, field processing, and the `clean_schema` finalization step. See [Core Schema Generation](#5.1).
- **JSON Schema Generation**: Documenting `GenerateJsonSchema` [pydantic/json_schema.py:137-160](), schema modes (`validation` vs `serialization`), customization via `__get_pydantic_json_schema__`, and ref configuration. See [JSON Schema Generation](#5.2).
- **Discriminated Unions**: Optimized union handling, the `Discriminator` class, `apply_discriminator`, and internal implementation in `_discriminated_union.py`. See [Discriminated Unions](#5.3).

Sources: [pydantic/_internal/_generate_schema.py:1-50](), [pydantic/json_schema.py:1-10]()

---

## Schema Generation Pipeline Architecture

The following diagram bridges the "Natural Language Space" of user-defined types to the "Code Entity Space" of internal Pydantic classes and modules.

**Schema Generation Pipeline Architecture**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TA["TypeAnnotations<br/>int, str, List, BaseModel"]
        FD["FieldDefinitions<br/>pydantic.fields.FieldInfo"]
        CT["CustomTypes<br/>__get_pydantic_core_schema__"]
    end
    
    subgraph "CodeEntitySpace"
        GS["GenerateSchema<br/>pydantic._internal._generate_schema"]
        NS["NsResolver<br/>pydantic._internal._namespace_utils"]
        TR["TypeResolution<br/>_typing_extra.eval_type_backport"]
        MD["MetadataProcessing<br/>pydantic._internal._known_annotated_metadata"]
        CS["CoreSchema<br/>pydantic_core.core_schema"]
    end
    
    TA --> GS
    FD --> GS
    CT --> GS
    
    GS --> NS
    GS --> TR
    TR --> MD
    MD --> CS
```

The transformation pipeline resolves type hints, evaluates forward references via `NsResolver`, and extracts metadata to build the underlying `CoreSchema` dictionaries.

Sources: [pydantic/_internal/_generate_schema.py:702-739](), [pydantic/_internal/_namespace_utils.py:1-20]()

---

## Core Schema Generation

The `GenerateSchema` class [pydantic/_internal/_generate_schema.py:335-368]() orchestrates the creation of `CoreSchema` dictionaries. It traverses type annotations, processes container types (`list`, `dict`, `set`), handles `BaseModel` structures, and coordinates with `_schema_gather.py` for recursive reference collection and cleanup.

For detailed information on schema types, field processing, definition gathering, and the `clean_schema` finalization step, see [Core Schema Generation](#5.1).

Sources: [pydantic/_internal/_generate_schema.py:335-368](), [pydantic/_internal/_schema_gather.py:1-30]()

---

## JSON Schema Generation and Consumption Architecture

The following diagram bridges user-facing schema consumption options to the underlying code entities responsible for JSON Schema and Rust engine bindings.

**Schema Consumption and Output Architecture**
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        CS["CoreSchema<br/>pydantic_core.core_schema"]
        GJS["GenerateJsonSchema<br/>pydantic.json_schema.GenerateJsonSchema"]
        SV["SchemaValidator<br/>pydantic_core.SchemaValidator"]
        SS["SchemaSerializer<br/>pydantic_core.SchemaSerializer"]
    end
    
    subgraph "ConsumerSpace"
        JS["model_json_schema()<br/>BaseModel.model_json_schema"]
        TAJS["TypeAdapter.json_schema()<br/>pydantic.type_adapter.TypeAdapter"]
        VAL["model_validate()<br/>Validation Execution"]
    end
    
    CS --> GJS
    CS --> SV
    CS --> SS
    
    GJS --> JS
    GJS --> TAJS
    SV --> VAL
```

Sources: [pydantic/json_schema.py:137-160](), [pydantic/_internal/_generate_schema.py:42-52]()

---

## JSON Schema Generation

Pydantic generates JSON Schemas directly from compiled `CoreSchema` objects using `GenerateJsonSchema` [pydantic/json_schema.py:137-160](). It supports customization via `__get_pydantic_json_schema__`, distinct validation and serialization modes (`JsonSchemaMode`), helper utilities like `models_json_schema` [pydantic/json_schema.py:74](), and customizable reference templates (`DEFAULT_REF_TEMPLATE`) [pydantic/json_schema.py:116]().

For detailed documentation, customization hooks, and configuration, see [JSON Schema Generation](#5.2).

Sources: [pydantic/json_schema.py:38-120]()

---

## Discriminated Unions

Discriminated (or tagged) unions allow Pydantic to efficiently validate union types by inspecting a specific discriminator field rather than attempting validation against every candidate schema sequentially. The logic is managed through the `Discriminator` class and implemented internally in `_discriminated_union.py`.

For details on union optimization, smart union behavior, and tag application, see [Discriminated Unions](#5.3).

Sources: [pydantic/_internal/_discriminated_union.py:1-50]()

---

## Child Pages

- [Core Schema Generation](#5.1)
- [JSON Schema Generation](#5.2)
- [Discriminated Unions](#5.3)

---

