<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · extra page JSON Schema Utilities · fetched 2026-11-13 -->

# JSON Schema Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastmcp_slim/fastmcp/client/mixins/tools.py](fastmcp_slim/fastmcp/client/mixins/tools.py)
- [fastmcp_slim/fastmcp/utilities/json_schema.py](fastmcp_slim/fastmcp/utilities/json_schema.py)
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py](fastmcp_slim/fastmcp/utilities/json_schema_type.py)
- [fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py](fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py)
- [fastmcp_slim/fastmcp/utilities/openapi/parser.py](fastmcp_slim/fastmcp/utilities/openapi/parser.py)
- [fastmcp_slim/fastmcp/utilities/openapi/schemas.py](fastmcp_slim/fastmcp/utilities/openapi/schemas.py)
- [tests/client/test_result_hydration.py](tests/client/test_result_hydration.py)
- [tests/server/providers/openapi/test_component_property_refs.py](tests/server/providers/openapi/test_component_property_refs.py)
- [tests/server/providers/openapi/test_read_only_requests.py](tests/server/providers/openapi/test_read_only_requests.py)
- [tests/utilities/json_schema_type/test_advanced.py](tests/utilities/json_schema_type/test_advanced.py)
- [tests/utilities/json_schema_type/test_json_schema_type.py](tests/utilities/json_schema_type/test_json_schema_type.py)
- [tests/utilities/openapi/test_exclusive_bounds.py](tests/utilities/openapi/test_exclusive_bounds.py)
- [tests/utilities/openapi/test_inline_defs.py](tests/utilities/openapi/test_inline_defs.py)
- [tests/utilities/openapi/test_schemas.py](tests/utilities/openapi/test_schemas.py)
- [tests/utilities/openapi/test_subschema_keyword_refs.py](tests/utilities/openapi/test_subschema_keyword_refs.py)
- [tests/utilities/test_json_schema_expansion.py](tests/utilities/test_json_schema_expansion.py)

</details>



This page details the JSON Schema utility functions within FastMCP, focusing on schema manipulation (`fastmcp_slim/fastmcp/utilities/json_schema.py` [fastmcp_slim/fastmcp/utilities/json_schema.py]()), OpenAPI schema conversion and `$defs` rewriting (`fastmcp_slim/fastmcp/utilities/openapi/schemas.py` [fastmcp_slim/fastmcp/utilities/openapi/schemas.py]() and `fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py` [fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py]()), and converting JSON Schemas into Pydantic-compatible Python types (`fastmcp_slim/fastmcp/utilities/json_schema_type.py` [fastmcp_slim/fastmcp/utilities/json_schema_type.py]()). These utilities provide robust support for schema compression, reference dereferencing, OpenAPI-to-JSON-Schema mapping, readOnly property filtering, and reliable runtime validation.

Sources:
- [fastmcp_slim/fastmcp/utilities/json_schema.py]()
- [fastmcp_slim/fastmcp/utilities/openapi/schemas.py]()
- [fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py]()
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py]()

## JSON Schema Manipulation (`json_schema.py`)

The `json_schema.py` module [fastmcp_slim/fastmcp/utilities/json_schema.py]() provides core utilities for manipulating JSON Schemas, focusing on reference resolution, schema compression, and parameter pruning.

### `_copy_schema`

The `_copy_schema` function [fastmcp_slim/fastmcp/utilities/json_schema.py:17-48]() provides a deep copy mechanism for JSON schemas that avoids Python's default `copy.deepcopy` recursion limits. It iteratively copies dictionaries and lists while sharing immutable scalar values.

### Reference Resolution

JSON Schema uses `$ref` pointers to reference other parts of the schema or external definitions.

* **`_resolve_local_ref`**: Resolves local `$ref` pointers starting with `#` using JSON Pointer syntax, protected by `_MAX_ROOT_REF_HOPS` [fastmcp_slim/fastmcp/utilities/json_schema.py:58-102]() to prevent circular reference loops.
* **`dereference_refs`**: Attempts to inline all local `$ref` pointers within a schema using size and depth limits (`_MAX_INLINED_NODES`, `_MAX_INLINED_DEPTH`, `_MAX_INLINED_TEXT` [fastmcp_slim/fastmcp/utilities/json_schema.py:54-56]()). If limits are exceeded or circular references occur, it falls back to partial dereferencing while preserving `$defs` [fastmcp_slim/fastmcp/utilities/json_schema.py:200-260]().
* **`resolve_root_ref`**: Resolves root-level `$ref` pointers by merging referenced definitions with root properties [fastmcp_slim/fastmcp/utilities/json_schema.py:263-280]().

### Schema Compression and Pruning

* **`compress_schema`**: Reduces schema size by extracting common sub-schemas into `$defs` and replacing occurrences with `$ref` pointers [fastmcp_slim/fastmcp/utilities/json_schema.py:283-320]().
* **`_prune_param`**: Removes specified parameters from a schema's `properties` and `required` lists [fastmcp_slim/fastmcp/utilities/json_schema.py:323-349]().

### Diagram: JSON Schema Processing Flow

```mermaid
graph TD
    InputSchema["InputSchemaDict"] --> CopySchema["_copy_schema()"];
    CopySchema --> DerefSchema["dereference_refs()"];
    DerefSchema -- "Simple/Nested" --> Inlined["FullyInlinedSchema"];
    DerefSchema -- "Circular/Large" --> Partial["PartiallyInlinedWithDefs"];
    Inlined --> CompressSchema["compress_schema()"];
    Partial --> CompressSchema;
    CompressSchema --> Compressed["CompressedSchema"];
    Compressed --> PruneParam["_prune_param()"];
    PruneParam --> FinalSchema["ModifiedSchema"];

    style InputSchema fill:none,stroke:#333,stroke-width:2px;
    style FinalSchema fill:none,stroke:#333,stroke-width:2px;
```
**Diagram 1: Schema Processing Flow mapped to code utilities**

Sources:
- [fastmcp_slim/fastmcp/utilities/json_schema.py:17-48]()
- [fastmcp_slim/fastmcp/utilities/json_schema.py:54-102]()
- [fastmcp_slim/fastmcp/utilities/json_schema.py:200-280]()
- [fastmcp_slim/fastmcp/utilities/json_schema.py:283-349]()

## OpenAPI Schema Combination and `$defs` Rewriting

When bridging OpenAPI specs to FastMCP tools, schemas must be converted from OpenAPI 3.0/3.1 formats into valid JSON Schema objects. The module `fastmcp_slim/fastmcp/utilities/openapi/schemas.py` [fastmcp_slim/fastmcp/utilities/openapi/schemas.py]() handles OpenAPI schema combination, parameter mapping, and `$defs` rewriting.

### `$ref` to `$defs` Rewriting

OpenAPI schemas store shared definitions under `components/schemas/`. FastMCP rewrites these references to use JSON Schema 2020-12 `$defs` pointers using `_replace_ref_with_defs` [fastmcp_slim/fastmcp/utilities/openapi/schemas.py:106-181](). 

Key handling behaviors include:
- Transforming `#/components/schemas/Foo` into `#/$defs/Foo`.
- Preserving deep pointers into components (e.g., `#/components/schemas/Pet/properties/status` becomes `#/$defs/Pet/properties/status`) [fastmcp_slim/fastmcp/utilities/openapi/schemas.py:129-136]().
- Recursively rewriting references inside single-schema keywords (such as `not`, `if`, `then`, `else`, `contains`, `unevaluatedItems`, `unevaluatedProperties`, `propertyNames`, `contentSchema`) and `dependentSchemas` [fastmcp_slim/fastmcp/utilities/openapi/schemas.py:167-178]().
- Preserving inline `$defs` declared inside media-type schemas alongside component-derived definitions [tests/utilities/openapi/test_inline_defs.py:29-64]().

Sources:
- [fastmcp_slim/fastmcp/utilities/openapi/schemas.py:106-181]()
- [tests/utilities/openapi/test_inline_defs.py:29-64]()
- [tests/server/providers/openapi/test_component_property_refs.py:11-56]()

## ReadOnly Stripping and Access Filtering

OpenAPI schemas frequently define properties tagged as `readOnly: true` (response-only) or `writeOnly: true` (request-only). FastMCP filters these fields during schema conversion via `convert_openapi_schema_to_json_schema` in `fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py` [fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py:48-176]().

* **Input Schemas (Tools)**: `readOnly` properties are stripped from request bodies and query parameters so LLMs and clients do not supply server-generated IDs or timestamps when invoking tools [tests/server/providers/openapi/test_read_only_requests.py:69-90]().
* **Output Schemas**: Responses retain `readOnly` properties so clients can inspect full resource representations [tests/server/providers/openapi/test_read_only_requests.py:84-90]().

Sources:
- [fastmcp_slim/fastmcp/utilities/openapi/json_schema_converter.py:48-176]()
- [tests/server/providers/openapi/test_read_only_requests.py:69-90]()

## Output Schema Extraction

FastMCP extracts tool output schemas from OpenAPI operation responses using `extract_output_schema_from_responses` [fastmcp_slim/fastmcp/utilities/openapi/schemas.py](). 

* It inspects successful response codes (e.g., `200`, `201`), extracts media type content schemas, merges component schemas into `$defs`, and wraps non-object return types under `{"result": ...}` with `x-fastmcp-wrap-result: true` when necessary [tests/client/test_result_hydration.py:126-194]().
* Client result hydration (`Client.call_tool().data`) rebuilds complex Python types (such as `datetime`, `date`, `time`, `timedelta`, `UUID`, and nested Pydantic models) directly from the output schema [tests/client/test_result_hydration.py:1-125]().

Sources:
- [fastmcp_slim/fastmcp/utilities/openapi/schemas.py]()
- [tests/client/test_result_hydration.py:1-194]()

## JSON Schema to Python Type Conversion (`json_schema_type.py`)

The `json_schema_type.py` module [fastmcp_slim/fastmcp/utilities/json_schema_type.py]() converts JSON Schemas into Pydantic-compatible Python types to validate tool arguments, return values, and structured payloads.

### Key Capabilities

* **Basic & Complex Types**: Maps primitive types (`string`, `number`, `integer`, `boolean`, `null`) and complex structures (`array`, `object`) [fastmcp_slim/fastmcp/utilities/json_schema_type.py:6-7]().
* **Format Constraints**: Converts formats (`date-time`, `date`, `time`, `duration`, `uuid`, `email`, `uri`, `json`) to appropriate Python types (`datetime`, `date`, `time`, `timedelta`, `UUID`, `EmailStr`, `AnyUrl`, `Json`) [fastmcp_slim/fastmcp/utilities/json_schema_type.py:8-9, 151-160]().
* **Validation & Constraints**: Enforces numeric (`minimum`, `maximum`, `multipleOf`), string (`minLength`, `maxLength`, `pattern`), and array (`minItems`, `maxItems`, `uniqueItems`) constraints [fastmcp_slim/fastmcp/utilities/json_schema_type.py:9-11]().
* **Recursive & Union Types**: Resolves circular references and recursive models, alongside `anyOf` / `oneOf` unions [fastmcp_slim/fastmcp/utilities/json_schema_type.py:13, 15]() and JSON Schema `false` (`_UnsatisfiableType`) [fastmcp_slim/fastmcp/utilities/json_schema_type.py:143-149]().

### Graceful Regex Degradation

Pydantic's Rust-based regex engine does not support advanced regex assertions (such as lookaheads or Unicode property escapes). When encountering unsupported patterns, `json_schema_to_type` degrades gracefully:
1. Drops the pattern from `StringConstraints`.
2. Emits a `UserWarning`.
3. Preserves the pattern in metadata as `x-unsupported-pattern`.
4. Enforces remaining constraints like `minLength` and `maxLength` [fastmcp_slim/fastmcp/utilities/json_schema_type.py:18-34]().

### Internal Optimizations and Safeguards

* **`_check_nesting`**: Iteratively verifies schema nesting depth to prevent `RecursionError` [fastmcp_slim/fastmcp/utilities/json_schema_type.py:103-119]().
* **`_normalize_yaml_types`**: Converts YAML-parsed datetimes back to strings for valid JSON serialization [fastmcp_slim/fastmcp/utilities/json_schema_type.py:121-139]().
* **`_LRUCache`**: Bounded LRU cache charging weight by serialized schema size to manage memory for generated types [fastmcp_slim/fastmcp/utilities/json_schema_type.py:165-199]().

### Diagram: JSON Schema to Python Type Conversion Pipeline

```mermaid
graph TD
    JsonSchemaDict["JsonSchemaDict"] --> CheckNesting["_check_nesting()"];
    CheckNesting --> NormalizeYaml["_normalize_yaml_types()"];
    NormalizeYaml --> CacheLookup["_LRUCache.get()"];
    CacheLookup -- "Miss" --> SafeModel["safe_create_model()"];
    SafeModel --> FieldConstraints["Pydantic.Field & StringConstraints"];
    FieldConstraints --> FormatMapping["FORMAT_TYPES (datetime, UUID, EmailStr)"];
    FormatMapping --> Recursion["ForwardRef / Recursive Models"];
    Recursion --> TypeAdapterGen["TypeAdapter(GeneratedType)"];
    TypeAdapterGen --> RuntimeValidation["Runtime Data Validation"];

    style JsonSchemaDict fill:none,stroke:#333,stroke-width:2px;
    style RuntimeValidation fill:none,stroke:#333,stroke-width:2px;
```
**Diagram 2: Conversion pipeline from JSON Schema dictionary to Pydantic validation types**

Sources:
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py:1-51]()
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py:103-139]()
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py:165-199]()
- [fastmcp_slim/fastmcp/utilities/json_schema_type.py:800-820]()

---

