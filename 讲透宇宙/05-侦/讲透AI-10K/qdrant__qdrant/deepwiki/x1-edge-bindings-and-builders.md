<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · extra page Edge Bindings and Builders · fetched 2026-11-19 -->

# Edge Bindings and Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/edge/ffi/src/config.rs](lib/edge/ffi/src/config.rs)
- [lib/edge/ffi/src/payload_index.rs](lib/edge/ffi/src/payload_index.rs)
- [lib/edge/ffi/src/shard.rs](lib/edge/ffi/src/shard.rs)
- [lib/edge/ffi/tests/conversions.rs](lib/edge/ffi/tests/conversions.rs)
- [lib/edge/ffi/tests/integration.rs](lib/edge/ffi/tests/integration.rs)
- [lib/edge/publish/examples/src/bin/nested-index.rs](lib/edge/publish/examples/src/bin/nested-index.rs)
- [lib/edge/python/examples/nested-index.py](lib/edge/python/examples/nested-index.py)
- [lib/edge/python/qdrant_edge.pyi](lib/edge/python/qdrant_edge.pyi)
- [lib/edge/python/src/config/mod.rs](lib/edge/python/src/config/mod.rs)
- [lib/edge/python/src/types/payload_schema/mod.rs](lib/edge/python/src/types/payload_schema/mod.rs)
- [lib/edge/python/src/types/payload_schema/text_index.rs](lib/edge/python/src/types/payload_schema/text_index.rs)
- [lib/edge/src/builders/bool_index_params.rs](lib/edge/src/builders/bool_index_params.rs)
- [lib/edge/src/builders/datetime_index_params.rs](lib/edge/src/builders/datetime_index_params.rs)
- [lib/edge/src/builders/edge_config.rs](lib/edge/src/builders/edge_config.rs)
- [lib/edge/src/builders/float_index_params.rs](lib/edge/src/builders/float_index_params.rs)
- [lib/edge/src/builders/keyword_index_params.rs](lib/edge/src/builders/keyword_index_params.rs)
- [lib/edge/src/builders/mod.rs](lib/edge/src/builders/mod.rs)
- [lib/edge/src/builders/text_index_params.rs](lib/edge/src/builders/text_index_params.rs)
- [lib/edge/src/config/shard.rs](lib/edge/src/config/shard.rs)
- [lib/edge/src/edge_shard/optimize.rs](lib/edge/src/edge_shard/optimize.rs)
- [lib/edge/src/test_helpers.rs](lib/edge/src/test_helpers.rs)

</details>



This page documents the Foreign Function Interface (FFI) layer, Python bindings (`qdrant_edge.pyi`, types, and configuration mappings), the fluent index parameter builders, and the build/amalgamation process for Qdrant Edge (`qdrant-edge`).

---

## 1. Foreign Function Interface (FFI) Layer (`qdrant_edge_ffi`)

The FFI layer bridges the high-performance Rust core (`segment` and `edge` crates) with foreign runtimes, primarily Python via PyO3 and UniFFI. It exposes a robust, panic-free boundary where inputs like `PointId`, `GeoPoint`, and complex `Filter` structures are converted from FFI-safe types to internal engine types [lib/edge/ffi/tests/conversions.rs:1-17]().

### Type Safety and Error Propagation
At the boundary, invalid representations (such as malformed UUID strings or out-of-range geographical coordinates) are converted into `Result::Err` variants rather than triggering runtime panics. For example, invalid point IDs or out-of-bounds coordinates return an `EdgeError` [lib/edge/ffi/tests/conversions.rs:20-26](), [lib/edge/ffi/tests/conversions.rs:46-56]().

Similarly, payload schema configurations and index parameters are parsed and normalized across the boundary [lib/edge/ffi/src/payload_index.rs:1-17](). The deprecated `on_disk` placement flag is cleanly translated into the modern [`Memory`] placement enumeration (`Cold`, `Cached`, `Pinned`), ensuring backward compatibility for older serialized configurations [lib/edge/ffi/src/payload_index.rs:10-14]().

```mermaid
graph TD
  ExternalInput["External FFI Input"] -->|TryInto| ConversionLayer["lib/edge/ffi/tests/conversions.rs"]
  ConversionLayer -->|Valid| EngineSegment["segment::types Engine Types"]
  ConversionLayer -->|Invalid| EdgeErrorReturn["Result::Err EdgeError"]
```
*Diagram 1: Natural Language Space to Code Entity Space — FFI Boundary Validation Flow.*

**Sources:**
- `lib/edge/ffi/tests/conversions.rs` [lib/edge/ffi/tests/conversions.rs:1-207]()
- `lib/edge/ffi/src/payload_index.rs` [lib/edge/ffi/src/payload_index.rs:1-61]()

---

## 2. Python Bindings and PyO3 Integration

Python bindings for Qdrant Edge are defined via type stubs and PyO3 extension modules. The type stub file `qdrant_edge.pyi` provides complete type signatures for autocompletion and static analysis [lib/edge/python/qdrant_edge.pyi:1-12]().

### Core Python Classes and Type Aliases
- **`EdgeShard`**: The principal interface representing an isolated, embeddable vector shard. It supports static factories (`load`, `create`), updates, vector searches, batch queries, and diagnostics via `info()` [lib/edge/python/qdrant_edge.pyi:67-237]().
- **`Memory`**: Enumeration for memory placement (`Cold`, `Cached`, `Pinned`) [lib/edge/python/qdrant_edge.pyi:56-65]().
- **`PayloadSchemaType` & Schema Params**: Maps data types (`Keyword`, `Integer`, `Float`, `Geo`, `Text`, `Bool`, `Datetime`, `Uuid`) to their respective configuration parameters [lib/edge/python/src/types/payload_schema/mod.rs:50-155]().

```mermaid
graph TD
  PythonUser["Python Application"] -->|Imports| StubFile["qdrant_edge.pyi"]
  StubFile --> ClassEdgeShard["EdgeShard lib/edge/python/qdrant_edge.pyi"]
  ClassEdgeShard --> PyPayloadSchema["PyPayloadSchemaParams lib/edge/python/src/types/payload_schema/mod.rs"]
  PyPayloadSchema --> PyTextIndex["PyTextIndexParams lib/edge/python/src/types/payload_schema/text_index.rs"]
```
*Diagram 2: Natural Language Space to Code Entity Space — Python Binding Architecture.*

**Sources:**
- `lib/edge/python/qdrant_edge.pyi` [lib/edge/python/qdrant_edge.pyi:1-237]()
- `lib/edge/python/src/types/payload_schema/mod.rs` [lib/edge/python/src/types/payload_schema/mod.rs:1-182]()
- `lib/edge/python/src/types/payload_schema/text_index.rs` [lib/edge/python/src/types/payload_schema/text_index.rs:1-60]()

---

## 3. Index Parameter Builders

Qdrant Edge provides a family of fluent builders for configuring payload field indexes. These builders (`TextIndexParamsBuilder`, `FloatIndexParamsBuilder`, `BoolIndexParamsBuilder`, `DatetimeIndexParamsBuilder`, etc.) allow incremental construction of index options while enforcing compile-time safety.

### Builder Pattern Implementation
To prevent configuration drift, builders exhaustively destructure their target parameters during the `.build()` phase. Adding a new field to an index parameter struct without updating its corresponding builder causes an immediate compile-time error [lib/edge/src/builders/text_index_params.rs:125-160]().

| Builder Class | Target Struct | Key Configuration Options |
| :--- | :--- | :--- |
| `TextIndexParamsBuilder` | `TextIndexParams` | `tokenizer`, `min_token_len`, `max_token_len`, `lowercase`, `ascii_folding`, `phrase_matching`, `stopwords`, `memory`, `stemmer`, `enable_hnsw`, `scoring`, `nested` [lib/edge/src/builders/text_index_params.rs:17-31]() |
| `FloatIndexParamsBuilder` | `FloatIndexParams` | `is_principal`, `memory`, `enable_hnsw`, `nested` [lib/edge/src/builders/float_index_params.rs:14-20]() |
| `BoolIndexParamsBuilder` | `BoolIndexParams` | `memory`, `enable_hnsw`, `nested` [lib/edge/src/builders/bool_index_params.rs:14-19]() |
| `DatetimeIndexParamsBuilder` | `DatetimeIndexParams` | `is_principal`, `memory`, `enable_hnsw`, `nested` [lib/edge/src/builders/datetime_index_params.rs:14-20]() |

### Backward Compatibility Handling
Builders explicitly retain deprecated methods like `on_disk` to support legacy codebases while mapping them internally to the modern `memory` placement model [lib/edge/src/builders/text_index_params.rs:81-92]().

**Sources:**
- `lib/edge/src/builders/text_index_params.rs` [lib/edge/src/builders/text_index_params.rs:1-160]()
- `lib/edge/src/builders/float_index_params.rs` [lib/edge/src/builders/float_index_params.rs:1-84]()
- `lib/edge/src/builders/bool_index_params.rs` [lib/edge/src/builders/bool_index_params.rs:1-74]()
- `lib/edge/src/builders/datetime_index_params.rs` [lib/edge/src/builders/datetime_index_params.rs:1-84]()

---

## 4. Publish and Build Process

The `qdrant-edge` library and its FFI bindings are structured for standalone packaging and amalgamation. 

- **Examples & Integration**: Usage examples for both Python (`lib/edge/python/examples/nested-index.py`) [lib/edge/python/examples/nested-index.py:1-67]() and Rust (`lib/edge/publish/examples/src/bin/nested-index.rs`) [lib/edge/publish/examples/src/bin/nested-index.rs:1-105]() validate that builder APIs and index configurations remain synchronized across language boundaries.
- **Publishing Pipeline**: The release workflow compiles the core engine, generates FFI bindings via UniFFI and PyO3, bundles type stubs (`qdrant_edge.pyi`), and packages wheel distributions for edge and embedded deployments.

**Sources:**
- `lib/edge/python/examples/nested-index.py` [lib/edge/python/examples/nested-index.py:1-67]()
- `lib/edge/publish/examples/src/bin/nested-index.rs` [lib/edge/publish/examples/src/bin/nested-index.rs:1-105]()

---

