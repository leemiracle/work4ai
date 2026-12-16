<!-- source: DeepWiki mcp.deepwiki.com · repo vega/altair · page 2 Core API and Schema Generation · fetched 2026-11-19 -->

# Core API and Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/__init__.py](altair/__init__.py)
- [altair/utils/__init__.py](altair/utils/__init__.py)
- [altair/utils/core.py](altair/utils/core.py)
- [altair/utils/schemapi.py](altair/utils/schemapi.py)
- [doc/conf.py](doc/conf.py)
- [doc/releases/changes.rst](doc/releases/changes.rst)
- [doc/user_guide/api.rst](doc/user_guide/api.rst)
- [pyproject.toml](pyproject.toml)
- [tests/utils/test_schemapi.py](tests/utils/test_schemapi.py)
- [tools/generate_api_docs.py](tools/generate_api_docs.py)
- [tools/generate_schema_wrapper.py](tools/generate_schema_wrapper.py)
- [tools/schemapi/codegen.py](tools/schemapi/codegen.py)
- [tools/schemapi/schemapi.py](tools/schemapi/schemapi.py)
- [tools/schemapi/utils.py](tools/schemapi/utils.py)
- [tools/update_init_file.py](tools/update_init_file.py)
- [uv.lock](uv.lock)

</details>



This document provides an overview of Altair's core API design and the schema generation system that powers it. The core API is the foundation of Altair, enabling users to create visualizations through a Pythonic interface, while the schema generation system automatically translates the Vega-Lite JSON schema into typed Python classes. Together, these components form the backbone of Altair's programming interface.

For specifics on how to use the API for creating visualizations, see [Chart API](#2.1). For details on the code generation logic, see [Schema Generation System](#2.2).

## Architecture Overview

Altair's Core API and Schema Generation system forms a critical bridge between the Vega-Lite specification (a JSON schema) and Altair's Python interface. This architecture allows Altair to:

1.  Automatically generate Python classes from the Vega-Lite JSON schema using `tools/generate_schema_wrapper.py`.
2.  Provide type-checking and validation for visualization specifications via `jsonschema` [altair/utils/schemapi.py:22-24]().
3.  Convert Python objects to Vega-Lite JSON specifications at runtime using the `SchemaBase.to_dict` method [altair/utils/schemapi.py:571-596]().
4.  Maintain compatibility with the evolving Vega-Lite specification by targeting specific versions [tools/generate_schema_wrapper.py:54-54]().

### Core Architecture
```mermaid
flowchart TB
    VegaLiteSchemaNode["Vega-Lite JSON Schema"] -->|"tools/generate_schema_wrapper.py"| SchemaGeneratorNode["Schema Generator"]
    SchemaGeneratorNode --> CoreClassesNode["Generated Schema Classes (altair.vegalite.v6.schema.core)"]
    SchemaGeneratorNode --> ChannelClassesNode["Generated Channel Classes (altair.vegalite.v6.schema.channels)"]
    CoreClassesNode --> APINode["altair.Chart API"]
    ChannelClassesNode --> APINode
    APINode -->|"Runtime"| ValidationNode["altair.utils.schemapi.validate_jsonschema"]
    ValidationNode --> JSONNode["Final Vega-Lite JSON Spec"]
```

Sources: [tools/generate_schema_wrapper.py:1-48](), [altair/utils/schemapi.py:1-89](), [pyproject.toml:112-117]()

## Schema Generation System

The schema generation system is a build-time process that automatically creates Python classes from the Vega-Lite JSON schema. This enables Altair to provide a type-safe API that closely follows the Vega-Lite specification.

### Schema Generation Process
```mermaid
flowchart TB
    SchemaNode["Vega-Lite JSON Schema"] -->|"load_schema()"| ParseNode["Parse Schema"]
    ParseNode -->|"tools/generate_schema_wrapper.py"| CoreNode["core.py (Schema Wrappers)"]
    ParseNode -->|"tools/generate_schema_wrapper.py"| ChannelsNode["channels.py (Encoding Wrappers)"]
    CoreNode --> TypesNode["_typing.py (TypeAlias Definitions)"]
    ParseNode --> MixinsNode["Mixins (FieldChannelMixin, etc.)"]
```

Sources: [tools/generate_schema_wrapper.py:95-103](), [tools/generate_schema_wrapper.py:107-173](), [tools/schemapi/utils.py:90-113]()

For details, see [Schema Generation System](#2.2).

## Core API Components

The Core API builds on the generated schema classes to provide a user-friendly interface. The primary base class for all generated objects is `SchemaBase` [altair/utils/schemapi.py:31-31]().

### Core API Structure
```mermaid
flowchart TB
    BaseNode["altair.utils.schemapi.SchemaBase"] --> SchemaNode["altair.vegalite.v6.schema.core.VegaLiteSchema"]
    SchemaNode --> ChartNode["altair.Chart"]
    ChartNode --> LayerNode["altair.LayerChart"]
    ChartNode --> FacetNode["altair.FacetChart"]
    
    MixinNode["FieldChannelMixin / ValueChannelMixin"] --> EncodingNode["Encoding Channels (X, Y, Color)"]
    ChartNode -->|"encode()"| EncodingNode
```

Sources: [altair/utils/schemapi.py:31-31](), [altair/__init__.py:51-63](), [tools/generate_schema_wrapper.py:107-195]()

### Chart Class

The `Chart` class is the main entry point for users. It inherits from generated schema classes (typically `TopLevelUnitSpec`) and provides high-level methods like `mark_point()` and `encode()` [altair/__init__.py:51-51](). For details, see [Chart API](#2.1).

### Encoding System

The encoding system maps data fields to visual properties. It uses generated channel classes (e.g., `X`, `Y`, `Color`) that inherit from mixins like `FieldChannelMixin` [tools/generate_schema_wrapper.py:107-173](). These mixins handle the parsing of shorthand strings (e.g., `"x='column_name:Q'"`) into structured schema objects [tools/generate_schema_wrapper.py:137-142]().

## Runtime Behavior

At runtime, Altair objects maintain their state in the `_kwds` dictionary [tools/generate_schema_wrapper.py:126-126](). When a user calls `to_dict()`, the library recursively processes these objects, applying data transformers and validating the result against the original Vega-Lite schema [altair/utils/schemapi.py:124-159]().

### Runtime Flow
```mermaid
flowchart LR
    CodeNode["User Python Code"] --> ChartObj["altair.Chart Instance"]
    ChartObj -->|"to_dict(validate=True)"| ValidationNode["altair.utils.schemapi.validate_jsonschema"]
    ValidationNode -->|"jsonschema.validate"| ResultNode["Vega-Lite JSON Output"]
```

Sources: [altair/utils/schemapi.py:124-159](), [altair/utils/schemapi.py:571-596]()

### Schema Validation

Validation is primarily handled by `validate_jsonschema`, which uses the `jsonschema` library to check the specification against the draft-07 schema [altair/utils/schemapi.py:70-70](). Altair includes a `DEBUG_MODE` which, when enabled, performs validation at object instantiation time to provide more immediate feedback [altair/utils/schemapi.py:78-78]().

Sources: [altair/utils/schemapi.py:70-101](), [altair/utils/schemapi.py:124-159]()

---

