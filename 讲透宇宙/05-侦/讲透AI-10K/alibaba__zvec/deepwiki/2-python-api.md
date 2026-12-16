<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/zvec · page 2 Python API · fetched 2026-11-19 -->

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/09-musllinux-build.yml](.github/workflows/09-musllinux-build.yml)
- [python/zvec/__init__.py](python/zvec/__init__.py)
- [python/zvec/__init__.pyi](python/zvec/__init__.pyi)
- [python/zvec/model/collection.py](python/zvec/model/collection.py)
- [python/zvec/model/param/__init__.py](python/zvec/model/param/__init__.py)
- [python/zvec/model/schema/field_schema.py](python/zvec/model/schema/field_schema.py)
- [src/ailego/logger/logger.cc](src/ailego/logger/logger.cc)
- [src/binding/python/CMakeLists.txt](src/binding/python/CMakeLists.txt)
- [src/binding/python/model/python_collection.cc](src/binding/python/model/python_collection.cc)
- [src/core/algorithm/diskann/diskann_builder_entity.cc](src/core/algorithm/diskann/diskann_builder_entity.cc)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_entity.h](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_entity.h)
- [src/include/zvec/db/collection.h](src/include/zvec/db/collection.h)

</details>



The `zvec` Python API provides a high-level, idiomatic interface to the underlying C++ vector database engine [src/binding/python/CMakeLists.txt:1-135](). It balances high-performance native code with Python usability by leveraging `pybind11` [python/zvec/model/collection.py:21](). This layer manages the public API surface of zvec, exposing domain concepts like collections, documents, queries, schemas, and extensions, while encapsulating the underlying core implementation details.

This page offers a high-level overview of the Python interface layer architecture, including the module structure, binding strategy, and how Python objects map onto C++ internals. For deep dives into specific API areas, see the linked child pages.

## Module Structure

The Python API is organized as a flat top-level `zvec` package that exports core types and methods to users, backed by submodules that implement domain abstractions:

| Module | Purpose |
|---|---|
| `zvec` | Root entry point, exposing global functions (`init`, `open`, `create_and_open`), configuration, and I/O backend utilities [python/zvec/__init__.py:131-133](). |
| `zvec.model` | Primary domain model, including `Collection`, `Doc` and related base classes [python/zvec/__init__.py:57](). |
| `zvec.model.schema` | Types describing structure: `CollectionSchema`, `FieldSchema`, `VectorSchema` [python/zvec/__init__.py:116](). |
| `zvec.model.param` | Index and query parameter classes like `HnswIndexParam`, `IVFIndexParam`, `FtsIndexParam` [python/zvec/__init__.py:89-112](). |
| `zvec.executor` | Query planning and execution abstractions, including `QueryContext` and `QueryExecutor` [python/zvec/model/collection.py:24](). |
| `zvec.extension` | Extension interfaces and implementations for embedding functions (`DenseEmbeddingFunction`) and re-rankers [python/zvec/__init__.py:60-77](). |
| `zvec.typing` | Typed enums for `DataType`, `MetricType`, `QuantizeType`, etc [python/zvec/__init__.py:120-128](). |
| `zvec.tool` | Utility helpers such as lazy module imports (`require_module`) [python/zvec/__init__.py:119](). |

This modular design keeps the main `zvec` namespace clean and focused, while providing extensibility and clear separation of concerns.

Sources: [python/zvec/__init__.pyi:1-131](), [python/zvec/model/collection.py:1-201](), [python/zvec/__init__.py:57-133]()

## Binding Strategy

`zvec` exposes core C++ engine capabilities via a `pybind11`-based extension module named `_zvec` [src/binding/python/CMakeLists.txt:32](). This low-level binding layer is not part of the user-facing API directly but is wrapped by user-friendly Python classes [python/zvec/model/collection.py:110-117]().

- **Raw bindings in `_zvec`**: Core classes such as `_Collection`, `_Doc`, and schema types are bound as opaque pybind11 classes exposing native methods [python/zvec/__init__.pyi:133-203](). They handle resource management, error signaling, and data manipulation in C++.
- **Python wrappers**: High-level Python classes (e.g., `Collection` from `python/zvec/model/collection.py`) hold references to these `_zvec` objects, adding Pythonic APIs with type validation, docstrings, and idiomatic error handling [python/zvec/model/collection.py:119-123](). These wrappers manage conversions between Python native types and C++ structures [python/zvec/model/collection.py:27]().
- **GIL management**: Binding code (`src/binding/python/model/python_collection.cc`) carefully releases the Python GIL (Global Interpreter Lock) during long-running native calls such as queries and writes to enable concurrency and reduce Python overhead [src/binding/python/model/python_collection.cc:89-99]().
- **Error handling**: Native status codes are mapped onto Python exceptions such as `KeyError`, `ValueError`, or generic `RuntimeError` in binding code [src/binding/python/model/python_collection.cc:48-65]().

### Object Mapping

The core pattern is a one-to-one wrapping of internal C++ core objects by Python classes [python/zvec/model/collection.py:119-147]():

| Python Class | Internal "_Class" Binding | Description |
|---|---|---|
| `Collection` | `_Collection` (pybind11) [python/zvec/__init__.pyi:133]() | Top-level collection handle |
| `Doc` | `_Doc` (pybind11) [python/zvec/__init__.pyi:191]() | Document with fields and vectors |
| `CollectionSchema` | `_CollectionSchema` [python/zvec/__init__.pyi:136]() | Collection schema model |
| `IndexParam` types | `IndexParam` [python/zvec/__init__.pyi:155]() and subclasses | Index configuration details |

Python classes expose factory methods to create instances from these core objects and provide idiomatic Python APIs that translate calls to the binding layer [python/zvec/model/collection.py:138-147]().

Sources: [python/zvec/model/collection.py:119-147](), [src/binding/python/model/python_collection.cc:15-99](), [python/zvec/__init__.pyi:132-190]()

### Python - C++ Entity Mapping Diagram

Diagram: PythonToCppEntityMapping
```mermaid
graph TD
    PY_Collection["Collection (python/zvec/model/collection.py)"] -->|holds| B_Collection["_Collection (python/zvec/_zvec)"]
    B_Collection -->|calls| CPP_Collection["zvec::Collection (src/include/zvec/db/collection.h)"]

    PY_Doc["Doc (python/zvec/model/doc.py)"] -->|wraps| B_Doc["_Doc (python/zvec/_zvec)"]
    B_Doc -->|maps| CPP_Doc["zvec::Doc (src/include/zvec/db/doc.h)"]

    PY_Schema["CollectionSchema (python/zvec/model/schema/collection_schema.py)"] -->|wrapper| B_Schema["_CollectionSchema"]
    B_Schema -->|represents| CPP_Schema["zvec::CollectionSchema"]
```

Sources: [python/zvec/model/collection.py:119-147](), [src/binding/python/model/python_collection.cc:15-99](), [src/include/zvec/db/collection.h:29-135]()

## Core Components Overview

### Collection and Document Model

The `Collection` class is the primary entity representing an open vector database collection [python/zvec/model/collection.py:110-117](). It provides:

- **Lifecycle management**: Methods to `create_and_open()`, `open()`, `close()`, `destroy()`, and `flush()` collections gracefully [python/zvec/__init__.pyi:52](), [python/zvec/model/collection.py:124-184]().
- **DDL operations**: Create/drop indexes (`create_index()`, `drop_index()`), add/alter/drop columns with relevant options for schema evolution [python/zvec/model/collection.py:186-210]().
- **DML operations**: Insert, update, upsert, delete, delete by filter, and fetch documents by primary key(s) [python/zvec/__init__.pyi:157-181]().
- **Snapshot iteration**: `iter_docs()` produces a snapshot iterator with context management support for safe iteration over immutable data [python/zvec/model/collection.py:54-108]().
- **Type safety**: Python `Doc` objects map to the C++ backend and provide methods to access typed fields and vectors [python/zvec/model/collection.py:27]().

For full API details, lifecycle management, DDL, DML, and iterator semantics, see the dedicated child page: [Collection and Document Model](#2.1).

Sources: [python/zvec/model/collection.py:54-201](), [python/zvec/__init__.pyi:133-181](), [src/include/zvec/db/collection.h:29-135]()

### Schema and Index Parameters

Schema defines the structure and capabilities of a collection:

- **`CollectionSchema`** encapsulates the entire schema including scalar fields and vector fields [python/zvec/__init__.pyi:40]().
- **`FieldSchema`** defines individual fields' types and indexing, including scalars, arrays, or strings with indexing options like inverted index or FTS [python/zvec/model/schema/field_schema.py:65-104]().
- **`VectorSchema`** describes dense or sparse vector fields with dimensionality and index parameter metadata [python/zvec/model/schema/field_schema.py:189-210]().
- **Index parameter classes** specify index algorithms, layout, and tuning: `HnswIndexParam`, `IVFIndexParam`, `FlatIndexParam`, `InvertIndexParam`, `FtsIndexParam`, and several hybrid or quantized variants [python/zvec/__init__.pyi:21-38]().
- Data types and metrics are strongly typed and validated for correctness, ensuring queries conform to expected formats [python/zvec/__init__.pyi:43-47]().

For exhaustive details of schema construction, index parameter tuning, enums like `DataType` and `MetricType`, and validation, see the child page: [Schema and Index Parameters](#2.2).

Sources: [python/zvec/__init__.pyi:15-40](), [python/zvec/model/schema/field_schema.py:65-124]()

### Query Interface and Execution

Querying is done via rich, parameterized query objects that support various retrieval modes:

- **Vector Queries**: Query by similarity using different index types with algorithm-specific parameters (e.g., HNSW, IVF, Vamana) [python/zvec/__init__.pyi:19-38]().
- **Filtering**: SQL-like filter expressions can be specified to prune results by scalar field constraints [python/zvec/__init__.pyi:158]().
- **Full-Text Search (FTS)**: Native FTS queries support advanced matching expressions, tokenization, and hybrid vector+FTS queries through the `Fts` dataclass within a `Query` object [python/zvec/__init__.pyi:39]().
- **Multi-query and re-ranking**: Supports single or multiple queries composed together, with rerankers (`RrfReRanker`, `WeightedReRanker`) for query result fusion [python/zvec/__init__.pyi:10]().
- **Execution**: `QueryExecutor` class implements dispatch logic; single queries go through search paths, multi-queries via batch execution with reranking support [python/zvec/model/collection.py:24]().

For method-level details and execution flow, see the child page: [Query Interface and Execution](#2.3).

Sources: [python/zvec/__init__.pyi:10-40](), [python/zvec/model/collection.py:21-25]()

### Embedding Functions and Re-rankers

Extending zvec’s search capabilities, the Python API supports:

- **Embedding Functions**: Protocols for dense/sparse embedding functions that integrate external models or services such as local transformers, OpenAI, Qwen, or BM25 [python/zvec/__init__.py:61-75]().
- **Re-rankers**: Multi-stage reranking mechanisms (`RrfReRanker`, `WeightedReRanker`) allow refined selection and scoring of candidates using diverse metric combinations or ML models [python/zvec/__init__.py:73-76]().
- These extensions are plug-in style, supporting lazy module imports and concurrency safe executions for retrieval-augmented generation (RAG) scenarios [python/zvec/__init__.pyi:41]().

Details about embedding interfaces, built-in implementations, and re-ranker mechanics can be found on the child page: [Embedding Functions and Re-rankers](#2.4).

Sources: [python/zvec/__init__.py:60-77](), [python/zvec/__init__.pyi:10-11]()

### Runtime Configuration and Typing

The Python API also includes:

- Global initialization and shutdown controls (`init()`), logging setup, and memory/thread limit configuration [python/zvec/__init__.pyi:52]().
- Accessors to set and get default Jieba dictionary directories (used in FTS tokenization) [python/zvec/__init__.pyi:70-74]().
- Runtime introspection of the I/O backend used in disk-based indexes like DiskANN to choose from io_uring, libaio, or synchronous read implementations [python/zvec/__init__.pyi:54-68]().
- The `zvec.typing` module exposes strict enums and typing constructs to maintain strong typing discipline throughout the API [python/zvec/__init__.pyi:9-49]().

For full configuration semantics and typed API contracts, refer to the child page: [Runtime Configuration and Typing](#2.5).

Sources: [python/zvec/__init__.pyi:9-52](), [python/zvec/__init__.py:37-50]()

## Python-C++ Integration Summary

The Python layer’s key responsibilities are:

- *Validation*: Ensure Python calls conform to expected parameter types and schema rules [python/zvec/model/schema/field_schema.py:105-115]().
- *Conversion*: Map Python-native types (lists, dicts, numpy arrays) to C++ vectors, maps, and scalar fields [python/zvec/model/collection.py:27]().
- *Concurrency*: Minimize GIL hold time by releasing the GIL on long-running native calls such as queries, insertions, and index building [src/binding/python/model/python_collection.cc:89-99]().
- *Batching*: Batch materialization of results into native Python tuples to reduce overhead on hot paths [src/binding/python/model/python_collection.cc:30-44]().
- *Error translation*: Convert C++ status codes to Python exceptions for idiomatic failure modes [src/binding/python/model/python_collection.cc:48-65]().

---

### Python API Execution Flow Diagram

Diagram: PythonApiExecutionFlow
```mermaid
graph TD
    UserOp["User Python Call (Collection.Query)"] --> PyExec["QueryExecutor (python/zvec/executor)"]
    PyExec --> BindMod["pybind11 Module (_zvec)"]
    BindMod --> GilRelease["Release GIL (src/binding/python/model/python_collection.cc)"]
    GilRelease --> CppCore["C++ Collection::query (src/include/zvec/db/collection.h)"]
    CppCore --> BatchMat["Batch Result Materialization (docs_to_tuples)"]
    BatchMat --> PyReturn["Return Python Native Tuples/Objects"]
```

Sources: [src/binding/python/model/python_collection.cc:30-99](), [src/include/zvec/db/collection.h:104-106]()

---

## Child Pages

For detailed explanations, usage examples, and API references, consult the following child pages under the Python API section:

- [Collection and Document Model](#2.1) — Covers collection lifecycle, DML/DDL, document structure, and snapshot iterators.
- [Schema and Index Parameters](#2.2) — Details schemas, field/vector specification, index param classes, enums and validation.
- [Query Interface and Execution](#2.3) — Explains query construction, execution flows, filtering, FTS and re-ranking.
- [Embedding Functions and Re-rankers](#2.4) — Describes embedding extensions and reranking protocols and implementations.
- [Runtime Configuration and Typing](#2.5) — Runtime initialization, logging, memory limits, and typing ecosystem.

---

