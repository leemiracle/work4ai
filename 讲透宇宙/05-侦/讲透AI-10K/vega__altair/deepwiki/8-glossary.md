<!-- source: DeepWiki mcp.deepwiki.com · repo vega/altair · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTES_FOR_MAINTAINERS.md](NOTES_FOR_MAINTAINERS.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [altair/__init__.py](altair/__init__.py)
- [altair/_magics.py](altair/_magics.py)
- [altair/expr/consts.py](altair/expr/consts.py)
- [altair/expr/core.py](altair/expr/core.py)
- [altair/expr/funcs.py](altair/expr/funcs.py)
- [altair/utils/__init__.py](altair/utils/__init__.py)
- [altair/utils/_transformed_data.py](altair/utils/_transformed_data.py)
- [altair/utils/_vegafusion_data.py](altair/utils/_vegafusion_data.py)
- [altair/utils/core.py](altair/utils/core.py)
- [altair/utils/data.py](altair/utils/data.py)
- [altair/utils/schemapi.py](altair/utils/schemapi.py)
- [altair/vegalite/data.py](altair/vegalite/data.py)
- [doc/conf.py](doc/conf.py)
- [doc/getting_started/installation.rst](doc/getting_started/installation.rst)
- [doc/releases/changes.rst](doc/releases/changes.rst)
- [doc/user_guide/api.rst](doc/user_guide/api.rst)
- [images/cars.png](images/cars.png)
- [images/cars_scatter_bar.gif](images/cars_scatter_bar.gif)
- [pyproject.toml](pyproject.toml)
- [tests/expr/test_expr.py](tests/expr/test_expr.py)
- [tests/test_toplevel.py](tests/test_toplevel.py)
- [tests/utils/test_data.py](tests/utils/test_data.py)
- [tests/utils/test_schemapi.py](tests/utils/test_schemapi.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/generate_api_docs.py](tools/generate_api_docs.py)
- [tools/generate_schema_wrapper.py](tools/generate_schema_wrapper.py)
- [tools/schemapi/codegen.py](tools/schemapi/codegen.py)
- [tools/schemapi/schemapi.py](tools/schemapi/schemapi.py)
- [tools/schemapi/utils.py](tools/schemapi/utils.py)
- [tools/update_init_file.py](tools/update_init_file.py)
- [uv.lock](uv.lock)

</details>



This glossary defines codebase-specific terms, jargon, and architectural concepts used within the Vega-Altair repository. It is intended to help onboarding engineers navigate the relationship between Python-side abstractions and the underlying Vega-Lite specification.

## Core Concepts

### Vega-Lite
The underlying JSON specification that Altair targets. Altair acts as a Python "wrapper" or "compiler" that produces Vega-Lite JSON [pyproject.toml:34-35]().

### SchemaBase
The fundamental base class for almost every object in Altair. It provides the logic for converting Python objects into JSON dictionaries and validating them against the Vega-Lite schema [altair/utils/schemapi.py:31-31]().

### Shorthand
A string-based syntax used in Altair to quickly define a field, its data type, and an aggregate. For example, `count(Horsepower):Q`.
*   **Implementation**: Parsed by `parse_shorthand` within `FieldChannelMixin` [tools/generate_schema_wrapper.py:137-142]().
*   **Keys**: Supports `field`, `aggregate`, `type`, and `timeUnit` [altair/utils/core.py:223-225]().

### Undefined
A unique sentinel object used to distinguish between a parameter being explicitly set to `None` versus not being provided at all. This is crucial for maintaining a clean JSON output where only specified keys are present [altair/utils/core.py:31-31]().

---

## Vega Ecosystem Terminology

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Mark** | The visual primitive used to represent data (e.g., bar, line, point, area). | `AnyMark` [altair/__init__.py:17-17]() |
| **Encoding** | Mapping between data fields and visual properties of marks (e.g., x-position, color). | `Encoding` [altair/__init__.py:144-144]() |
| **Channel** | A specific visual property that can be encoded (e.g., `X`, `Y`, `Color`, `Size`). | `FieldChannelMixin` [tools/generate_schema_wrapper.py:107-107]() |
| **Transform** | Data manipulations performed within the visualization engine (e.g., `filter`, `calculate`, `aggregate`). | `FilterTransform` [altair/__init__.py:199-199]() |
| **Parameter** | Variables that can drive interactive behaviors or dynamic values. | `add_params` [README.md:61-63]() |

---

## Internal Architecture

### Schema API System
The logic located in `altair/utils/schemapi.py` handles the heavy lifting of mapping Python class attributes to JSON schema properties.

**Data Flow: From Python Class to JSON**
The following diagram illustrates how a `Chart` object is serialized into the final Vega-Lite specification.

Title: Serialization Flow
```mermaid
graph TD
    User["User Code"] -- "alt.Chart(data).mark_point()" --> ChartObj["Chart Instance"]
    ChartObj -- "calls .to_dict()" --> SchemaBase["SchemaBase.to_dict"]
    SchemaBase -- "validates if DEBUG_MODE" --> Validator["validate_jsonschema"]
    Validator -- "uses" --> Registry["referencing.Registry"]
    SchemaBase -- "recursively processes" --> AttributeMap["_kwds dictionary"]
    AttributeMap -- "final output" --> JSON["Vega-Lite JSON Spec"]

    subgraph "Code Entities"
        SchemaBase["altair.utils.schemapi.SchemaBase"]
        Validator["altair.utils.schemapi.validate_jsonschema"]
        Registry["referencing.Registry"]
    end
```
Sources: [altair/utils/schemapi.py:124-160](), [altair/utils/schemapi.py:190-195](), [tools/generate_schema_wrapper.py:109-114]()

### Data Transformer Registry
A plugin system that determines how Python data structures (Pandas, Polars, etc.) are converted into a format Vega-Lite understands.

*   **Registry**: `DataTransformerRegistry` [altair/utils/data.py:94-94]().
*   **Default Behavior**: Often converts DataFrames to inline JSON values or links to a URL.
*   **Large Datasets**: If data exceeds `max_rows` (default 5000), a `MaxRowsError` is raised to prevent browser performance issues [altair/utils/data.py:107-112]().

Title: Data Transformation Mapping
```mermaid
graph LR
    Input["Python Data (Pandas/Polars)"] --> DT["DataTransformerRegistry"]
    DT --> Consolidate["consolidate_datasets"]
    Consolidate --> Output["VegaLiteDataDict"]

    subgraph "Code Implementation"
        DT["altair.utils.data.DataTransformerRegistry"]
        Output["altair.utils.data.VegaLiteDataDict"]
    end
```
Sources: [altair/utils/data.py:57-64](), [altair/utils/data.py:94-103]()

---

## Technical Jargon & Abbreviations

*   **VL**: Abbreviation for **Vega-Lite**.
*   **VLC**: Refers to `vl-convert`, a tool used for converting Vega-Lite specs to SVG/PNG or older Vega versions [tools/generate_schema_wrapper.py:23-23]().
*   **Narwhals**: A lightweight compatibility layer used by Altair to support multiple DataFrame libraries (Pandas, Polars, PyArrow) without direct dependencies [pyproject.toml:24-24](), [altair/utils/core.py:27-27]().
*   **Mixin**: Classes like `FieldChannelMixin` or `ValueChannelMixin` that provide shared functionality to generated schema classes [tools/generate_schema_wrapper.py:107-174]().
*   **Typecode**: One-letter abbreviations for data types used in shorthands: `Q` (quantitative), `N` (nominal), `O` (ordinal), `T` (temporal), `G` (geojson) [altair/utils/core.py:71-77]().

---

## Build and Generation Terms

### Wrapper Generation
The process of reading the `vega-lite-schema.json` and programmatically creating the Python classes found in `altair/vegalite/v6/schema/`.
*   **Tool**: `tools/generate_schema_wrapper.py` [tools/generate_schema_wrapper.py:1-1]().
*   **Template**: Uses `HEADER_COMMENT` to mark files that should not be edited manually [tools/generate_schema_wrapper.py:57-60]().

### Debug Mode
A global setting in `schemapi.py`. When `DEBUG_MODE` is `True`, Altair validates every object against the JSON schema at instantiation time, providing immediate feedback but slower performance [altair/utils/schemapi.py:78-78]().

Sources: [altair/utils/schemapi.py:73-85](), [tools/generate_schema_wrapper.py:1-20](), [altair/utils/core.py:71-80]()