# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/_build_wheel_job.yml](.github/workflows/_build_wheel_job.yml)
- [.github/workflows/build_test_wheel.yml](.github/workflows/build_test_wheel.yml)
- [.github/workflows/build_wheel.yml](.github/workflows/build_wheel.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cmake/bazel.cmake](cmake/bazel.cmake)
- [cmake/version.cmake](cmake/version.cmake)
- [examples/c++/CMakeLists.txt](examples/c++/CMakeLists.txt)
- [pyproject.toml](pyproject.toml)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ailego/CMakeLists.txt](src/ailego/CMakeLists.txt)
- [src/binding/CMakeLists.txt](src/binding/CMakeLists.txt)
- [src/binding/c/CMakeLists.txt](src/binding/c/CMakeLists.txt)
- [src/db/collection.cc](src/db/collection.cc)
- [src/db/index/common/delete_store.h](src/db/index/common/delete_store.h)
- [src/db/index/segment/segment.cc](src/db/index/segment/segment.cc)
- [src/db/index/segment/segment.h](src/db/index/segment/segment.h)
- [src/db/index/storage/memory_forward_store.cc](src/db/index/storage/memory_forward_store.cc)
- [src/db/index/storage/memory_forward_store.h](src/db/index/storage/memory_forward_store.h)
- [src/db/sqlengine/planner/doc_filter.cc](src/db/sqlengine/planner/doc_filter.cc)
- [tests/db/collection_test.cc](tests/db/collection_test.cc)
- [tests/db/concurrent_read_test.cc](tests/db/concurrent_read_test.cc)
- [tests/db/index/storage/mem_store_test.cc](tests/db/index/storage/mem_store_test.cc)
- [tests/db/sqlengine/mock_segment.h](tests/db/sqlengine/mock_segment.h)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/core/README.md](tools/core/README.md)

</details>



**zvec** is an open-source, in-process vector database designed to be lightweight, lightning-fast, and directly embeddable into applications [README.md:35-35](). It has been battle-tested within Alibaba Group to deliver production-grade, low-latency, and scalable similarity search with minimal setup [README.md:35-35]().

As an in-process library, zvec removes the complexity of external server management, running directly wherever your application code executes—from local notebooks and CLI tools to high-performance servers and edge devices [README.md:55-58]().

## Key Capabilities

- **Blazing Fast**: Achieves millisecond-level search latency for billions of vectors with hardware acceleration and optimized algorithms [README.md:52-52]().
- **Full-Text Search (FTS)**: Provides native keyword-based search to query string fields using natural language or structured expressions [README.md:55-56](). Its tokenizer conforms to Unicode UAX #29 standard, performs UTF-8/ASCII folding, and supports Snowball stemming in 34+ languages.
- **Hybrid Search**: Fuses vector similarity, full-text search, and structured scalar filtering into a single query for precise and flexible retrieval [README.md:55-56]().
- **Dense and Sparse Vector Support**: Handles dense and sparse embeddings, including multi-vector queries, with a rich variety of scalable index types accommodating both memory and disk [README.md:51-55]().
- **Durable Storage**: Implements Write-Ahead Logging (WAL) to ensure persistence and data safety even in cases of process crashes or power failures [README.md:57-57]().
- **Concurrent Access**: Supports multiple concurrent readers of the same collection, with exclusive single-process write access for consistency [README.md:58-58]().
- **Cross-Platform and Multi-Language SDKs**: Official SDKs support Python, Node.js, Go, Rust, and Dart/Flutter for diverse use cases [README.md:63-69]().

For a step-by-step user journey including installation and first queries, see [Getting Started](#1.1). For detailed terminology and domain concepts, see [Key Concepts and Terminology](#1.2).

Sources: [README.md:35-69]()

## System Architecture

Zvec's architecture is modular, organized in several layers bridging the user-facing APIs down to performant search and storage engines.

### Layered Architecture

The architecture has five principal layers:

1.  **Language Bindings:**
    Multi-language APIs exposing zvec functionality to Python, Node.js, Go, Rust, Dart/Flutter, and C via a C API binding layer. The Python layer employs pybind11 bindings for idiomatic integration.

2.  **Database Layer (`zvec_db`):**
    Core C++ database engine managing persistent collections, segments, columns, write-ahead logging (WAL), query parsing, planning, and execution via a built-in SQL engine.

3.  **Core Search Engine (`zvec_core`):**
    Implements ANN indexes (e.g., HNSW, IVF, Vamana, DiskANN), distance metrics, quantization (RaBitQ, PQ-INT8), and index factory plugins for optimized vector retrieval algorithms.

4.  **Utility and Acceleration Layer (`ailego` and `turbo`):**
    Provides internal utility libraries, SIMD math kernels, concurrency, buffer pools, I/O abstractions, and turbo-accelerated distance/quantizer kernels optimized for various ISAs.

5.  **CLI Tools and Benchmarking:**
    Offline tools for building indexes, running recall and benchmarking workloads ensure correctness and measure performance.

### System Component Diagram

This diagram maps the main subsystems reflecting their actual code entities and modules, serving as a bridge between conceptual components and their implementation in the codebase:

```mermaid
%% Title: "System Component Map"
graph TD
    subgraph "Language_Bindings"
        PythonAPI["Python_API_(zvec_module)"]
        NodeJSAPI["Node.js_API_(@zvec/zvec)"]
        GoBindings["Go_Bindings_(zvec-go)"]
        RustBindings["Rust_Bindings_(zvec-rust)"]
        DartFlutter["Dart/Flutter_Bindings_(zvec)"]
        CAPI["C_API_(zvec_c_api)"]
    end

    subgraph "Database_Layer (zvec_db)"
        CollectionImpl["CollectionImpl (src/db/collection.cc)"]
        SQLEngine["SQLEngine (src/db/sqlengine/sqlengine.h)"]
        SegmentImpl["SegmentImpl (src/db/index/segment/segment.cc)"]
        WAL["WAL Logging (src/db/index/storage/wal/wal_file.h)"]
    end

    subgraph "Core_Search_Engine (zvec_core)"
        IndexFactory["IndexFactory (src/core/framework/index_factory.h)"]
        ANNIndexes["ANN_Indexes (HNSW, IVF, Vamana, Flat)"]
        Quantizers["Quantizers (RaBitQ, PQ-INT8)"]
    end

    subgraph "Utility_&_Acceleration (ailego and turbo)"
        SIMDMath["SIMD_Math_Kernels (src/ailego/turbo)"]
        BufferMgmt["Memory_&_BufferPool (src/ailego/memory/memory_limit_pool.h)"]
        IOUtils["I/O_Abstractions_&_Async_I/O (src/ailego/io/file.h)"]
    end

    PythonAPI --> CollectionImpl
    NodeJSAPI --> CollectionImpl
    GoBindings --> CollectionImpl
    RustBindings --> CollectionImpl
    DartFlutter --> CollectionImpl
    CAPI --> CollectionImpl

    CollectionImpl --> SQLEngine
    SQLEngine --> SegmentImpl
    SegmentImpl --> WAL
    SegmentImpl --> IndexFactory

    IndexFactory --> ANNIndexes
    ANNIndexes --> Quantizers
    Quantizers --> SIMDMath

    SegmentImpl --> BufferMgmt
    BufferMgmt --> IOUtils
```
Sources: [README.md:59-71](), [src/db/collection.cc:70-100](), [src/db/index/segment/segment.cc:80-109](), [src/binding/c/c_api.cc:16-42](), [CONTRIBUTING.md:77-77](), [src/db/sqlengine/sqlengine.h](), [src/db/index/storage/wal/wal_file.h](), [src/core/framework/index_factory.h](), [src/ailego/memory/memory_limit_pool.h](), [src/ailego/io/file.h]()

## Major Subsystems Overview

### 1. Python API & Extensions

The Python API is the primary user interaction layer. It provides classes such as `Collection`, `CollectionSchema`, `Doc`, and `Query` that enable creating collections, inserting documents, creating indexes, and running search queries [README.md:91-94](). The API also supports extension points for embedding functions and re-rankers, including built-in implementations for OpenAI, BM25, Qwen, and more. The Python layer wraps C++ internals through pybind11 for a natural Python interface.

See the [Python API](#2) page for detailed usage and internals.

Sources: [README.md:91-94]()

### 2. Database Layer (`zvec_db`)

The C++ database layer manages collections and segments, providing the foundation for durable and queryable vector data storage [src/db/collection.cc:70-100](). It uses Write-Ahead Logging (WAL) for crash recovery and atomic persistence [src/db/index/storage/wal/wal_file.h](). The `SQLEngine` parses and plans queries using a pipeline involving `QueryInfo` and AST nodes, producing an Arrow Acero execution graph to perform optimized scans and aggregations [src/db/sqlengine/planner/doc_filter.cc:37-42]().

Segments maintain in-memory and persistent data structures, including an IDMap for dense data and DeleteStore for deletions, and support flushing to storage formats backed by RocksDB and Apache Arrow [src/db/index/segment/segment.cc:98-107]().

Check [Database Layer (zvec_db)](#3) for comprehensive details.

Sources: [src/db/collection.cc:70-100](), [src/db/index/storage/wal/wal_file.h](), [src/db/sqlengine/planner/doc_filter.cc:37-42](), [src/db/index/segment/segment.cc:98-107]()

### 3. Core Search Engine (`zvec_core`)

This layer implements state-of-the-art approximate nearest neighbor (ANN) search algorithms such as HNSW, IVF, Vamana (DiskANN), Flat brute-force, and hybrid HNSW-RaBitQ vectors [src/db/index/segment/segment.cc:40-70](). The `IndexFactory` interface supports plugin-style dynamic dispatch to various index implementations based on index parameters [src/core/framework/index_factory.h]().

Also included are metric calculations (Euclidean, InnerProduct, Cosine, MIPS) and quantization techniques like RaBitQ and PQ-INT8 for efficient compressed search [src/db/index/segment/segment_helper.cc:46-48]().

Refer to the [Core Search Engine (zvec_core)](#4) page for comprehensive coverage.

Sources: [src/db/index/segment/segment.cc:40-70](), [src/core/framework/index_factory.h](), [src/db/index/segment/segment_helper.cc:46-48]()

### 4. Utility & Acceleration Layers (`ailego` and `turbo`)

The internal utility library, `ailego`, provides fundamental components such as concurrency primitives (thread pools, queues), buffer pools with eviction strategies, and cross-platform I/O abstractions including support for Linux io_uring [CONTRIBUTING.md:77-77](), [src/ailego/io/file.h]().

The `turbo` layer accelerates distance computations and quantization algorithms via SIMD-accelerated kernels optimized for SSE2, AVX2, AVX512, Neon, and others. It supports multiple data types such as FP32, FP16, INT8, and INT4, enabling high-throughput ANN computations [README.md:43-44]().

For more info, see [ailego Utility Library and Turbo Kernels](#5).

Sources: [CONTRIBUTING.md:77-77](), [src/ailego/io/file.h](), [README.md:43-44]()

### 5. C API & Multilanguage FFI

Besides Python, zvec exposes a stable C API layer which wraps the underlying C++ collection and document abstractions using the opaque pointer pattern and provides memory management, error handling, and lifecycle APIs. This makes zvec embeddable in other language runtimes, supporting official bindings for Node.js, Go, Rust, and Dart/Flutter [README.md:65-69]().

See [C API](#9) for details and examples.

Sources: [README.md:65-69]()

---

## Mapping Natural Language Concepts to Code Entities

This diagram visually maps natural language domain concepts to their corresponding code entities across C++ and Python layers, bridging understanding between application-level ideas and precise code locations:

```mermaid
%% Title: "Code Entity Space Bridge"
graph LR
    subgraph "Application_Concepts"
        CONCEPT_Collection["Collection"]
        CONCEPT_Doc["Document"]
        CONCEPT_Schema["Schema"]
        CONCEPT_Segment["Segment"]
    end

    subgraph "C++_Core_Entities"
        Cpp_Collection["CollectionImpl (src/db/collection.cc)"]
        Cpp_Segment["SegmentImpl (src/db/index/segment/segment.cc)"]
        Cpp_WAL["WalFile (src/db/index/storage/wal/wal_file.h)"]
        Cpp_SQL["SQLEngine (src/db/sqlengine/sqlengine.h)"]
        Cpp_MemForwardStore["MemForwardStore (src/db/index/storage/memory_forward_store.cc)"]
    end

    subgraph "Python_Binding_Entities"
        Py_Collection["Collection (python/zvec/model/collection.py)"]
        Py_Doc["Doc (python/zvec/model/doc.py)"]
        Py_Schema["CollectionSchema (python/zvec/model/schema.py)"]
        Py_Core_Collection["_Collection (zvec._zvec._Collection)"]
    end

    subgraph "Typing_And_Enums"
        Typing_DataType["DataType (python/zvec/typing/__init__.pyi)"]
        Typing_MetricType["MetricType (python/zvec/typing/__init__.pyi)"]
        Typing_IndexType["IndexType (python/zvec/typing/__init__.pyi)"]
    end

    CONCEPT_Collection --> Py_Collection
    CONCEPT_Doc --> Py_Doc
    CONCEPT_Schema --> Py_Schema

    Py_Collection --> Py_Core_Collection
    Py_Core_Collection --> Cpp_Collection
    Cpp_Collection --> Cpp_Segment
    Cpp_Segment --> Cpp_WAL
    Cpp_Collection --> Cpp_SQL
    Cpp_Segment --> Cpp_MemForwardStore

    Typing_DataType --> CONCEPT_Schema
    Typing_MetricType --> CONCEPT_Schema
    Typing_IndexType --> CONCEPT_Schema
```
Sources: [README.md:91-94](), [src/db/collection.cc:70-85](), [src/db/index/segment/segment.cc:80-109](), [src/db/index/storage/wal/wal_file.h](), [src/db/sqlengine/sqlengine.h](), [src/db/index/storage/memory_forward_store.cc:35-43]()

---

This overview provides a high-level introduction to zvec: its purpose as an in-process vector database, its multi-layered architecture, and its key capabilities such as dense and sparse ANN, full-text and hybrid search, durable WAL storage, and cross-language SDKs.

To proceed to practical usage and internal details, please explore these linked child pages:

-   [Getting Started](#1.1) — Installation, initialization, data ingestion, and first queries in Python and C++.
-   [Key Concepts and Terminology](#1.2) — Deep dive into domain vocabulary and architecture models.
-   [Examples and Language SDKs](#1.3) — Hands-on examples and language bindings overview.

Sources:
[README.md:1-135](), [src/db/collection.cc:70-85](), [src/db/index/segment/segment.cc:40-109](), [src/db/index/storage/wal/wal_file.h](), [src/db/sqlengine/sqlengine.h](), [src/db/sqlengine/planner/doc_filter.cc:37-42](), [src/db/index/storage/memory_forward_store.cc:35-43](), [src/core/framework/index_factory.h](), [src/ailego/memory/memory_limit_pool.h](), [src/ailego/io/file.h](), [src/db/index/segment/segment_helper.cc:46-48](), [CONTRIBUTING.md:1-116]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/_build_wheel_job.yml](.github/workflows/_build_wheel_job.yml)
- [.github/workflows/build_test_wheel.yml](.github/workflows/build_test_wheel.yml)
- [.github/workflows/build_wheel.yml](.github/workflows/build_wheel.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pyproject.toml](pyproject.toml)
- [python/zvec/__init__.py](python/zvec/__init__.py)
- [python/zvec/__init__.pyi](python/zvec/__init__.pyi)
- [python/zvec/model/collection.py](python/zvec/model/collection.py)
- [python/zvec/model/param/__init__.py](python/zvec/model/param/__init__.py)
- [python/zvec/model/schema/field_schema.py](python/zvec/model/schema/field_schema.py)
- [src/binding/python/model/python_collection.cc](src/binding/python/model/python_collection.cc)
- [src/include/zvec/db/collection.h](src/include/zvec/db/collection.h)
- [tools/core/README.md](tools/core/README.md)

</details>



This page provides a step-by-step guide for new users to set up and begin using **zvec**, an open-source, in-process vector database designed for high-performance similarity search [README.md:35-35](). It covers installation methods, library initialization, basic data lifecycle operations, and running an initial vector and full-text search query using both Python and C++ entry points.

Sources:
[README.md:35-35]()

---

## Installation

zvec supports Linux (x86_64, ARM64; glibc & musl), macOS (ARM64 and x86_64), and Windows (x86_64) platforms, supporting 64-bit Python versions 3.10 through 3.14 [README.md:76-79](), [pyproject.toml:16-16]().

### 1. Python Wheel (Recommended)

The simplest and fastest installation method is via PyPI using `pip`:

```bash
pip install zvec
```

This installs prebuilt wheels containing the native C++ extension and Python bindings for your platform, enabling quick start without building from source [README.md:65-65]().

### 2. Build from Source

For users who want to customize or optimize builds, zvec can be built from source.

**Prerequisites:**
- Python 3.10 - 3.14 (64-bit only) [CONTRIBUTING.md:19-19]()
- CMake ≥ 3.26, < 4.0 (`cmake --version`) [CONTRIBUTING.md:20-20]()
- A C++17-compatible compiler (e.g., `g++-11+`, `clang++`, Apple Clang on macOS) [CONTRIBUTING.md:21-21]()

**Build steps:**
```bash
git clone --recursive https://github.com/alibaba/zvec.git
cd zvec
pip install -e ".[dev]"
```

This clones the entire repo including submodules and builds the native C++ extension in-place with Python bindings [CONTRIBUTING.md:25-44]().

Sources:
[README.md:65-79](),
[pyproject.toml:16-16](),
[CONTRIBUTING.md:19-78]()

---

## Library Initialization & Architecture Layers

zvec is designed as a fully in-process library without server dependencies. It exposes Python bindings via pybind11 and a C API over native C++ classes [README.md:35-60]().

### Python Initialization

Import and initialize the library:

```python
import zvec
zvec.init()
```

The `init()` function sets up internal logging and the default jieba dictionary path for Chinese full-text tokenization. The bundled jieba dictionary activates FTS tokenization without manual config [python/zvec/__init__.py:33-47](). Override dictionary path with:

```python
zvec.set_default_jieba_dict_dir("/custom/jieba_dict")
```

The underlying native library architecture spans several layers:
- `zvec_ailego`: Utilities and concurrency primitives
- `zvec_turbo`: SIMD accelerated distance and quantization kernels
- `zvec_core`: ANN algorithms (HNSW, IVF, Flat, Vamana, DiskANN)
- `zvec_db`: Persistent vector database with storage, WAL, indexing, query engine
- `ZVecPyCollection`: Pybind11 wrapper linking Python objects to `zvec::db::Collection` [src/binding/python/model/python_collection.cc:101-128]()

### Initialization & Binding Data Flow

Diagram bridging Natural Language Space to Code Entity Space for initialization and binding setup:

```mermaid
graph TD
    subgraph Natural Language Space
        NLS1["Python Module Import"]
        NLS2["Collection Creation"]
        NLS3["C++ Native Engine"]
    end
    subgraph Code Entity Space
        CES1["python/zvec/__init__.py:33-47"] --> CES2["python/zvec/_zvec.py (init)"]
        CES2 --> CES3["src/binding/python/model/python_collection.cc:101-128"]
        CES3 --> CES4["zvec::db::Collection [src/include/zvec/db/collection.h:29-55]"]
    end
    NLS1 -.-> CES1
    NLS2 -.-> CES3
    NLS3 -.-> CES4
```

Sources:
[README.md:35-60](),
[python/zvec/__init__.py:33-47](),
[src/binding/python/model/python_collection.cc:101-128](),
[src/include/zvec/db/collection.h:29-55]()

---

## Core Workflow & Queries in Python

Using zvec involves defining collection schemas, creating collections, inserting documents, and querying by vector similarity or full-text.

### 1. Define Collection Schema and Create Collection

```python
import zvec

# Define collection schema with a dense vector `embedding` and a text field for FTS
schema = zvec.CollectionSchema(
    name="example",
    vectors=zvec.VectorSchema("embedding", zvec.DataType.VECTOR_FP32, 4),
    fields=[zvec.FieldSchema("content", zvec.DataType.STRING, index=zvec.FtsIndexParam())]
)

# Create and open collection at "./zvec_example"
collection = zvec.create_and_open(path="./zvec_example", schema=schema)
```

The `CollectionSchema`, `VectorSchema`, and `FieldSchema` describe the collection structure [README.md:91-98](), [python/zvec/model/collection.py:110-148]().

### 2. Insert Documents with Vector and Text Data

```python
collection.insert([
    zvec.Doc(id="doc_1", vectors={"embedding": [0.1, 0.2, 0.3, 0.4]}, fields={"content": "hello zvec database"}),
    zvec.Doc(id="doc_2", vectors={"embedding": [0.2, 0.3, 0.4, 0.1]}, fields={"content": "vector similarity search"}),
])
```

Documents (`Doc` objects) contain unique `id`, vector fields, and scalar/text fields [README.md:99-103]().

### 3. Query by Vector Similarity and Full-Text Search (FTS)

```python
# Vector Similarity Query
results = collection.query(
    zvec.Query(field_name="embedding", vector=[0.4, 0.3, 0.3, 0.1]),
    topk=10
)

# Full-Text Search Query
fts_results = collection.query(
    zvec.Fts(field_name="content", query="vector search"),
    topk=10
)
print(results, fts_results)
```

The `Query` and `Fts` objects define target fields and query parameters evaluated by the C++ engine [README.md:106-110](), [python/zvec/__init__.py:89-112]().

Sources:
[README.md:91-110](),
[python/zvec/__init__.py:89-112](),
[python/zvec/model/collection.py:110-148]()

---

## Data Flow: Query Execution

Diagram bridging Natural Language Space to Code Entity Space during query execution:

```mermaid
graph LR
    subgraph Natural Language Space
        N1["Python Query Call"]
        N2["Binding Marshalling"]
        N3["C++ SQL Planning"]
        N4["ANN Index Search"]
    end
    subgraph Code Entity Space
        C1["python/zvec/executor/query_executor.py:104-189"] --> C2["src/binding/python/model/python_collection.cc:89-99"]
        C2 --> C3["zvec::db::Collection::query [src/include/zvec/db/collection.h:104-106]"]
        C3 --> C4["zvec::core::IndexFactory & Searchers"]
    end
    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3
    N4 -.-> C4
```

- Python `QueryExecutor` prepares native query representations [python/zvec/executor/query_executor.py:104-189]().
- The binding layer calls native `Collection::Query`, releasing the GIL during execution [src/binding/python/model/python_collection.cc:89-99]().
- `SQLEngine` and `QueryPlanner` coordinate columnar execution plans [src/include/zvec/db/query.h:22-24]().

Sources:
[python/zvec/executor/query_executor.py:104-189](),
[src/binding/python/model/python_collection.cc:89-99](),
[src/include/zvec/db/collection.h:104-106](),
[src/include/zvec/db/query.h:22-24]()

---

## Basic Usage in C++

zvec is primarily designed with C++ at its core. The usage protocol mirrors Python:
- Define a `zvec::db::CollectionSchema`
- Create/open a collection via `zvec::db::Collection::CreateAndOpen(...)`
- Insert documents via `Collection::insert(...)`
- Query using `Collection::query(...)` and process native results

### C++ Example: Collection Creation, Insertion, and Query

```cpp
#include <filesystem>
#include <iostream>
#include <memory>
#include <string>
#include <utility>
#include <vector>
#include <zvec/db/collection.h>
#include <zvec/db/doc.h>
#include <zvec/db/query.h>
#include <zvec/db/schema.h>
#include <zvec/db/status.h>

int main() {
  using namespace zvec;

  const std::filesystem::path path =
      std::filesystem::temp_directory_path() / "zvec-sdk-smoke-db";
  std::filesystem::remove_all(path);

  // 1. Define Collection Schema
  CollectionSchema schema("sdk_smoke");
  schema.add_field(std::make_shared<FieldSchema>(
      "embedding", DataType::VECTOR_FP32, 4, false,
      std::make_shared<HnswIndexParams>(MetricType::IP)));

  // 2. Create and Open Collection
  CollectionOptions options{false, true};
  auto create_result = Collection::CreateAndOpen(path.string(), schema, options);
  if (!create_result.has_value()) {
    return 1;
  }
  auto collection = std::move(create_result).value();

  // 3. Insert Documents
  std::vector<Doc> docs;
  Doc doc;
  doc.set_pk("doc_1");
  doc.set<std::vector<float>>("embedding", {0.1F, 0.2F, 0.3F, 0.4F});
  docs.emplace_back(std::move(doc));
  collection->insert(docs);
  collection->flush();

  // 4. Query by Vector Similarity
  SearchQuery query;
  query.topk_ = 1;
  query.target_.field_name_ = "embedding";
  const std::vector<float> query_vector{0.1F, 0.2F, 0.3F, 0.4F};
  query.target_.set_vector(
      std::string(reinterpret_cast<const char *>(query_vector.data()),
                  query_vector.size() * sizeof(float)));
  auto query_result = collection->query(query);

  collection->close();
  std::filesystem::remove_all(path);
  return 0;
}
```
This example, derived from the SDK smoke test, demonstrates creating a collection with dense vector fields, inserting documents, and performing queries [.github/cmake/sdk-smoke/smoke.cc:22-132](), [src/include/zvec/db/collection.h:29-115]().

Sources:
[.github/cmake/sdk-smoke/smoke.cc:22-132](),
[src/include/zvec/db/collection.h:29-115]()

---

## Appendix: Key Classes and Functions

| Concept | Code Entity | File Reference |
|---|---|---|
| Create/Open Collection | `zvec.create_and_open(path, schema, option)` | [python/zvec/__init__.py:123-132]() |
| Collection Class & Methods | `Collection` (insert, query, flush, destroy) | [python/zvec/model/collection.py:110-315]() |
| Document Representation | `Doc` | [python/zvec/model/doc.py:10-90]() |
| Query Object | `Query` / `Fts` | [python/zvec/__init__.py:89-112]() |
| Query Execution | `QueryExecutor` | [python/zvec/executor/query_executor.py:104-189]() |
| Python-C++ Collection Binding | `ZVecPyCollection` | [src/binding/python/model/python_collection.cc:101-128]() |
| C++ Collection Creation | `zvec::db::Collection::CreateAndOpen` | [src/include/zvec/db/collection.h:41-43]() |
| C++ Document Insertion | `zvec::db::Collection::insert` | [src/include/zvec/db/collection.h:94-94]() |
| C++ Query Execution | `zvec::db::Collection::query` | [src/include/zvec/db/collection.h:104-106]() |

Sources:
[README.md:35-120](),
[python/zvec/__init__.py:89-132](),
[python/zvec/model/collection.py:110-315](),
[python/zvec/executor/query_executor.py:104-189](),
[src/binding/python/model/python_collection.cc:101-128](),
[src/include/zvec/db/collection.h:29-135]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/detail/test_collection_dql.py](python/tests/detail/test_collection_dql.py)
- [src/db/collection.cc](src/db/collection.cc)
- [src/db/index/common/delete_store.h](src/db/index/common/delete_store.h)
- [src/db/index/common/doc.cc](src/db/index/common/doc.cc)
- [src/db/index/common/query.cc](src/db/index/common/query.cc)
- [src/db/index/common/type_helper.cc](src/db/index/common/type_helper.cc)
- [src/db/index/segment/segment.cc](src/db/index/segment/segment.cc)
- [src/db/index/segment/segment.h](src/db/index/segment/segment.h)
- [src/db/index/storage/memory_forward_store.cc](src/db/index/storage/memory_forward_store.cc)
- [src/db/index/storage/memory_forward_store.h](src/db/index/storage/memory_forward_store.h)
- [src/db/index/storage/wal/wal_file.h](src/db/index/storage/wal/wal_file.h)
- [src/db/sqlengine/planner/doc_filter.cc](src/db/sqlengine/planner/doc_filter.cc)
- [src/include/zvec/db/doc.h](src/include/zvec/db/doc.h)
- [src/include/zvec/db/query.h](src/include/zvec/db/query.h)
- [tests/db/collection_test.cc](tests/db/collection_test.cc)
- [tests/db/concurrent_read_test.cc](tests/db/concurrent_read_test.cc)
- [tests/db/index/common/doc_test.cc](tests/db/index/common/doc_test.cc)
- [tests/db/index/storage/mem_store_test.cc](tests/db/index/storage/mem_store_test.cc)
- [tests/db/sqlengine/mock_segment.h](tests/db/sqlengine/mock_segment.h)
- [tests/db/sqlengine/sqlengine_test.cc](tests/db/sqlengine/sqlengine_test.cc)

</details>



This page defines the core domain vocabulary and technical concepts used throughout the **zvec** codebase. Understanding these terms is essential for navigating the interaction between the Python API, the C++ database engine (`zvec_db`), and the core search engine algorithms (`zvec_core`). It covers key data abstractions like Collection, Segment, Doc, Schema, and IndexMeta, clarifies vector representations (dense vs. sparse), explains metric types and quantization, and discusses the in-process architecture model.

---

## Architecture Model

Zvec is an **in-process** vector database designed to run within the same memory space as the host application. This design eliminates the overhead of client-server communication and enables low-latency, production-grade similarity search with minimal setup.

- **Concurrency Model**: Supports multiple processes reading the same collection simultaneously, while writes are single-process exclusive to ensure data consistency.
- **Durability**: Uses Write-Ahead Logging (WAL) for persistence, protecting against data loss caused by crashes or power failures.

---

### Data Flow and Entity Mapping

User-facing Python abstractions map to C++ implementations in layered modules:

```mermaid
graph TD
    subgraph User_Python_Space
        UserDoc["zvec.Doc"]
        UserColl["zvec.create_and_open()"]
        UserSchema["zvec.CollectionSchema"]
    end

    subgraph Database_Layer_[zvec_db]
        DocImpl["zvec::Doc"]
        CollImpl["zvec::CollectionImpl"]
        Segment["zvec::SegmentImpl"]
        SchemaImpl["zvec::CollectionSchema"]
        RocksDB["RocksDB (Metadata Store)"]
    end

    subgraph Core_Search_Engine_[zvec_core]
        HNSW["HnswStreamer/Builder/Searcher"]
        IVF["IvfStreamer/Builder/Searcher"]
        Flat["FlatStreamer/Builder/Searcher"]
        Vamana["VamanaStreamer"]
        DiskANN["DiskAnnIndex"]
    end

    UserDoc --> DocImpl
    UserColl --> CollImpl
    UserSchema --> SchemaImpl
    CollImpl -- "manages" --> Segment
    CollImpl -- "stores metadata" --> RocksDB
    Segment -- "builds" --> HNSW
    Segment -- "builds" --> IVF
    Segment -- "builds" --> Flat
    Segment -- "builds" --> Vamana
    Segment -- "builds" --> DiskANN
```

- **User Space**: The Python API exposes `Doc`, `Collection`, and `CollectionSchema` as the primary interfaces.
- **Database Layer (`zvec_db`)**: Implements core document and collection management, segment storage with WAL protection, metadata stored in RocksDB, schema enforcement, and coordinates indexers.
- **Core Search Engine (`zvec_core`)**: Provides the ANN indexing algorithms and query execution engines for dense and sparse vectors.

Sources: [src/db/collection.cc:70-198](), [src/db/index/segment/segment.cc:80-190](), [src/include/zvec/db/doc.h:32-230](), [tests/db/collection_test.cc:149-180]()

---

## Core Domain Vocabulary

### 1. Collection and Segment

- **Collection**  
  The primary logical container for storing documents and indexes. It exposes lifecycle methods like `create_and_open`, `open`, `insert`, `query`, `flush`, and `destroy` to the user.  
  Internally, the `CollectionImpl` class manages multiple segments, handles schema updates, and orchestrates indexing and querying [src/db/collection.cc:70-198]().

- **Segment**  
  A physical partition of a collection's data; segments support concurrent reads and isolate writes. Each segment maintains an `IDMap` (efficient mapping from user documents to internal IDs), a `DeleteStore` (mapping of deleted document IDs), and vector indexes [src/db/index/segment/segment.cc:80-190]().

  Segments are responsible for:
  - Ingesting documents with `Insert`/`Update`/`Upsert` semantics [src/db/index/segment/segment.cc:141-146]().
  - Managing a Write-Ahead Log (WAL) for durability [src/db/index/storage/wal/wal_file.h]().
  - Maintaining indexes for vector and scalar fields [src/db/index/segment/segment.cc:156-178]().
  - Supporting flushing to persist data and index structures on disk.
  - Managing segment lifecycle (`open`, `close`, `destroy`).

- **Write-Ahead Log (WAL)**  
  Applies durable log-writing to guard against data loss on crashes or power failures. WAL is managed per-segment to achieve synchronous durability with minimal impact on read latency.

- **Flush**  
  Operation that persists in-memory data and indexes to durable storage, consolidating WAL logs and segment state for stable recovery [src/db/collection.cc:89-94]().

Sources: [src/db/collection.cc:70-198](), [src/db/index/segment/segment.cc:80-190]()

---

### 2. Doc (Document)

- A **Doc** represents one record or entry in a collection.
- **Composition**: A unique primary key (string), zero or more scalar fields (integers, floats, strings, etc.), and any number of vector fields (dense or sparse), identified by their field names.  
  Supported field value types include:
  - Scalars: `bool`, `int32_t`, `uint32_t`, `int64_t`, `uint64_t`, `float`, `double`, `std::string`.
  - Arrays and vectors: `std::vector<bool>`, `std::vector<int8_t>`, `std::vector<int16_t>`, `std::vector<float16_t>`, `std::vector<float>` (FP32), `std::vector<double>`, sparse vectors represented as `std::pair` of index and value vectors [src/include/zvec/db/doc.h:32-50](), [src/db/index/common/doc.cc:38-61]().  
  This multi-type union is implemented using a `std::variant` in the `Doc` class [src/include/zvec/db/doc.h:32-230](), [src/db/index/common/doc.cc:35-120]().
- The `Doc` class implements serialization and deserialization to efficiently store documents on disk or transmit across APIs [tests/db/index/common/doc_test.cc:41-100]().
- The `score` field in `Doc` stores similarity or ranking scores resulting from queries [python/tests/detail/test_collection_dql.py:76-79]().

Sources: [src/include/zvec/db/doc.h:32-230](), [src/db/index/common/doc.cc:35-120](), [tests/db/index/common/doc_test.cc:41-100]()

---

### 3. Schema and Metadata

- **CollectionSchema** defines the data model of a collection, including field definitions, field names, data types, index parameters, and vector field dimensions.
- **FieldSchema** describes individual fields, specifying:
  - Field name.
  - Data type (scalar, dense vector, sparse vector).
  - Whether the field is indexed and the specific index parameters.
  - Vector dimension for vector fields.
- **IndexMeta** represents index configuration metadata internally, describing:
  - Index type (e.g., HNSW, IVF, FLAT).
  - Metric type (e.g., L2, Inner Product).
  - Quantization parameters.
  - Vector dimension and storage format.

Sources: [src/include/zvec/db/schema.h](), [src/include/zvec/core/interface/index.h]()

---

## Vector Types and Metric Types

### Dense vs. Sparse Vectors

| Aspect                 | Dense Vectors                                   | Sparse Vectors                               |
|------------------------|------------------------------------------------|----------------------------------------------|
| Representation         | Fixed-length contiguous arrays of floats/quantized types | Pairs of indices and values (key-value pairs)     |
| Supported Data Types   | FP32, FP16, INT8                              | Sparse FP32, FP16 (indices + values vectors) |
| Typical Use Case       | Low to medium dimension dense embeddings       | High dimensional, sparse features or bag-of-words models |
| Supported Index Types  | FLAT, HNSW, HNSW-RaBitQ, IVF, IVF-RaBitQ, DISKANN, VAMANA | FLAT, HNSW only                           |
| Metric Support         | L2 squared (L2sq), Inner Product (IP), Cosine, MIPS | Only Inner Product (IP)                      |

Dense vectors are explicit fixed-length vectors stored in contiguous memory buffers (`std::vector<float>` for FP32). Sparse vectors store only nonzero entries via two vectors: one for `uint32_t` indices and another for their corresponding values (`float` or `float16_t`) [src/include/zvec/db/doc.h:49-50](), [src/db/index/common/query.cc:127-148]().

Sources: [src/db/index/common/query.cc:84-148](), [src/include/zvec/db/doc.h:34-50]()

---

### Metric Types

The metric types define the similarity or distance measure used for ANN search.

| Metric Type    | Description                                                  | Supported for Sparse? |
|----------------|--------------------------------------------------------------|----------------------|
| L2 squared (L2sq)           | Squared Euclidean distance                                   | No                   |
| Inner Product (IP)          | Dot product similarity                                       | Yes                  |
| Cosine                      | Cosine similarity using normalized vectors                  | No                   |
| MIPS (Maximum Inner Product Search) | Variants of inner product maximization for ANN searches | No                   |

Sources: [src/db/index/common/schema.cc]()

---

## Quantization

Quantization compresses vectors to reduce memory footprint and accelerate distance computations.

- Supported quantization types:
  - `FP16`: Half-precision floating point.
  - `INT8`, `INT4`: Integer quantization using 8 or 4 bits.
  - `RABITQ`: RaBitQ, a uniform quantization method with hardware acceleration optimized for HNSW-RaBitQ and IVF-RaBitQ indexes.
- Quantization parameters influence index construction and query execution, including optional vector rotation preprocessing to reduce quantization error.

Sources: [src/db/index/segment/segment.cc:40-42](), [src/include/zvec/db/index_params.h]()

---

## Index Types

Zvec supports multiple Approximate Nearest Neighbor index algorithms, optimized for different vector types and workloads:

| Index Type     | Description                                    | Dense Vectors Supported | Sparse Vectors Supported |
|----------------|------------------------------------------------|------------------------|-------------------------|
| FLAT           | Exact brute-force search by linear scan        | Yes                    | Yes                     |
| HNSW           | Hierarchical Navigable Small World graph       | Yes                    | Yes                     |
| HNSW-RaBitQ    | HNSW combined with RaBitQ quantization         | Yes                    | No                      |
| IVF            | Inverted file index with centroid clustering   | Yes                    | No                      |
| IVF-RaBitQ     | IVF plus RaBitQ quantization                     | Yes                    | No                      |
| DISKANN        | Disk-backed in-memory graph ANN                  | Yes                    | No                      |
| VAMANA         | In-memory graph ANN (variant of DiskANN)         | Yes                    | No                      |

Sources: [src/db/index/segment/segment.cc:47-53]()

---

## Full-Text Search (FTS)

- Zvec supports native full-text search indexing on string fields, enabling keyword search, tokenization, stemming, and filtering alongside vector search.
- **FTS index parameters** configure tokenizer selection, token filters, and scoring algorithms.
- The FTS module implements posting iterators for boolean queries and BM25 scoring [src/db/index/segment/segment.cc:177-182]().

Sources: [src/db/index/column/fts_column/fts_column_indexer.h](), [src/db/index/segment/segment.cc:177-182]()

---

## DocIterator and Query Execution

- **DocIterator** implements an abstraction to iterate over snapshots of documents produced by a query, including merging results from multiple segments.
- Iterators handle deleted doc IDs, filtering conditions, segment-level consistency, and result pagination.
- Queries are parsed, analyzed, and optimized into logical plans executed via Arrow Acero execution plans or direct vector/inverted index lookups [src/db/sqlengine/planner/doc_filter.cc:24-65]().

Sources: [src/db/collection.cc:141-143](), [src/db/sqlengine/planner/doc_filter.cc:24-65]()

---

## Implementation Overview: Collection, Segment, and Indexer Relationship

The following class diagram shows the relationships between main collection-level, segment-level, and index-level components:

```mermaid
classDiagram
    class CollectionImpl {
      +insert(docs)
      +update(docs)
      +upsert(docs)
      +delete(pks)
      +query(search_query)
    }
    class SegmentImpl {
      +Insert(doc)
      +Update(doc)
      +Upsert(doc)
      +Delete(pk)
      +Fetch(global_doc_id)
    }
    class Doc {
      +set(field_name, value)
      +get_field<T>(field_name)
      +serialize()
      +deserialize()
    }
    class CollectionSchema {
      +fields()
      +validate()
    }
    class IndexParams {
      +clone()
      +type()
    }

    CollectionImpl "1" *-- "*" SegmentImpl : "manages"
    SegmentImpl "1" *-- "*" VectorColumnIndexer : "holds"
    SegmentImpl "1" *-- "1" IDMap : "manages"
    SegmentImpl "1" *-- "1" DeleteStore : "manages"
    IndexParams <|-- VectorIndexParams
```

- `CollectionImpl` manages multiple `SegmentImpl` instances, each representing a shard of the collection's data and indexes [src/db/collection.cc:70-198]().
- `SegmentImpl` is responsible for document ingestion, deletion tracking (`DeleteStore`), and maintaining the vector indexers per field [src/db/index/segment/segment.cc:80-190]().
- The `Doc` class encapsulates documents' scalar and vector data, including serialization logic [src/include/zvec/db/doc.h:32-230]().

Sources: [src/db/collection.cc:70-198](), [src/db/index/segment/segment.cc:80-190](), [src/include/zvec/db/doc.h:32-230](), [tests/db/collection_test.cc:149-180]()

---

## Summary Table of Key Entities and Concepts

| Concept            | Description                                                                                     | Code Entities / Files                                |
|--------------------|-------------------------------------------------------------------------------------------------|-----------------------------------------------------|
| Collection         | Logical container for documents and indexes; interface for DML/DDL lifecycle and queries        | `Collection`, `CollectionImpl` [src/db/collection.cc] |
| Segment            | Physical partition managing WAL, ID mappings, deletes, and indexes                              | `Segment`, `SegmentImpl` [src/db/index/segment/segment.cc] |
| Doc                | Single record/document with scalar and vector fields                                            | `Doc` [src/include/zvec/db/doc.h]                   |
| Schema             | Collection schema defining fields, data types, indexing strategy                               | `CollectionSchema`, `FieldSchema` [src/include/zvec/db/schema.h] |
| IndexMeta          | Index configuration metadata for various ANN and FTS indexes                                   | `IndexParams` [src/include/zvec/db/index_params.h]  |
| Dense Vectors      | Fixed-dimension arrays with types like FP32, FP16, INT8                                        | `VECTOR_FP32`, `VECTOR_FP16` [src/db/index/common/doc.cc] |
| Sparse Vectors     | Index-value pairs supporting efficient high-dimensional sparse data                            | `SPARSE_VECTOR_FP32` [src/db/index/common/doc.cc]   |
| Metric Types       | Distance or similarity functions used for ANN search (L2sq, IP, Cosine, MIPS)                  | `MetricType` enum                                   |
| Quantization       | Vector compression methods to reduce memory and accelerate computation                         | `QuantizeType` enum                                 |
| Index Types        | Supported ANN indexing algorithms like HNSW, IVF, FLAT, DiskANN, VAMANA                        | `IndexType` enum                                    |
| Full-Text Search   | Tokenization, indexing, and querying for string fields integrated with vector search           | `FtsColumnIndexer` [src/db/index/column/fts_column/fts_column_indexer.h] |
| DocIterator        | Iterator abstraction for traversing query results and merging across segments                  | `DocIterator` [src/include/zvec/db/doc_iterator.h]   |
| In-Process Model   | Embedded, single-process vector database architecture with concurrency control and durability  | `Collection` locking and WAL [src/db/collection.cc] |

Sources: [src/db/collection.cc:70-198](), [src/db/index/segment/segment.cc:80-190](), [src/include/zvec/db/doc.h:32-230](), [src/db/index/common/doc.cc:35-120]()

---

# Page: Examples and Language SDKs

# Examples and Language SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/_build_wheel_job.yml](.github/workflows/_build_wheel_job.yml)
- [.github/workflows/build_test_wheel.yml](.github/workflows/build_test_wheel.yml)
- [.github/workflows/build_wheel.yml](.github/workflows/build_wheel.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [examples/c++/core/main.cc](examples/c++/core/main.cc)
- [examples/c++/db/main.cc](examples/c++/db/main.cc)
- [examples/c/basic_example.c](examples/c/basic_example.c)
- [examples/c/collection_schema_example.c](examples/c/collection_schema_example.c)
- [examples/c/doc_example.c](examples/c/doc_example.c)
- [examples/c/field_schema_example.c](examples/c/field_schema_example.c)
- [examples/c/index_example.c](examples/c/index_example.c)
- [examples/c/optimized_example.c](examples/c/optimized_example.c)
- [pyproject.toml](pyproject.toml)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/c/CMakeLists.txt](tests/c/CMakeLists.txt)
- [tests/c/utils.c](tests/c/utils.c)
- [tools/core/README.md](tools/core/README.md)

</details>



This section provides a comprehensive technical tour of the example programs, smoke-test utilities, and the external SDK surfaces provided by the zvec project. It articulates practical usage through multiple language bindings (C, C++, Python, Node.js, Go, Rust, Dart) and command-line tools, detailing their implementation, data flows, and interactions with core zvec modules.

---

## 1. Examples Directory Overview

The `examples/` directory hosts sample codebases illustrating how to use zvec’s APIs from C and C++. These examples demonstrate foundational operations such as collection schema creation, document insertion, index configuration, vector search, and advanced workflows like the DiskANN index integration.

### 1.1 C Examples (`examples/c/`)

The C examples use the zvec C API (`zvec/c_api.h`) to provide concrete, low-level illustrations of how to build applications leveraging zvec without direct C++ dependencies:

- **Basic Example (`basic_example.c`)**: Demonstrates initializing the API, creating a collection, inserting documents, and running simple vector queries.
- **Collection Schema Example (`collection_schema_example.c`)**: Focuses on schema definition and index parameter setup.
- **Field Schema Example (`field_schema_example.c`)**: Shows detailed field-specific schema and index configuration.
- **Doc Example (`doc_example.c`)**: Manages document creation and field data insertion.
- **Index Example (`index_example.c`)**: Demonstrates different index parameter configurations including HNSW, Inverted Index, Flat index, and quantization strategies.
- **Optimized Example (`optimized_example.c`)**: Presents best-practice patterns for optimized collection creation with mmap enabled [examples/c/optimized_example.c:114-129]() and bulk batch insertion [examples/c/optimized_example.c:131-195]().
- **DiskANN Example (`diskann_example.c`)**: End-to-end demonstration of DiskANN approximate nearest neighbor index usage.

Error handling across these C examples uses a standardized pattern checking `zvec_error_code_t` and retrieving error details via `zvec_get_last_error()` [examples/c/optimized_example.c:24-34]().

Sources: examples/c/optimized_example.c, tests/c/utils.c

---

### 1.2 C++ Examples (`examples/c++/`)

The C++ examples interface directly with zvec's internal C++ APIs, showcasing lower-level integration capabilities:

- **Core Example (`examples/c++/core/main.cc`)**: Demonstrates the creation and training of an ANN index using `IndexFactory` and `HNSWIndexParamBuilder` classes to configure an HNSW index with inner product metric and dimension 64.
- **Database Example (`examples/c++/db/main.cc`)**: Shows how to create a collection schema programmatically with fields of various data types (integer, float, string, dense, and sparse vectors) using `zvec::Doc` to pack documents.

Sources: examples/c++/core/main.cc, examples/c++/db/main.cc

---

## 2. Smoke-Test Programs

The example binaries and test harnesses double as smoke tests during compilation and packaging (e.g., inside CI workflows defined in `.github/workflows/_build_wheel_job.yml`). They validate:
- Schema setup and type validation
- Document insertion and batch commit cycles
- Vector index constructions and quantization pipelines
- Query execution correctness and persistence recovery

Sources: .github/workflows/_build_wheel_job.yml, tests/CMakeLists.txt

---

## 3. External SDKs Surface

Zvec extends beyond native C/C++ support by offering official SDKs across major languages:

| Language | Installation & Package | Details |
| -------- | ---------------------- | ------- |
| **Python** | `pip install zvec` | Python 3.10 to 3.14, pybind11-based high-performance bindings [README.md:16-17,65] |
| **Node.js** | `npm install @zvec/zvec` | JavaScript/TypeScript wrapper for vector database operations [README.md:18,66] |
| **Go** | See [zvec-go repository](https://github.com/zvec-ai/zvec-go) | High-performance Go bindings [README.md:67] |
| **Rust** | `cargo add zvec-rust` | Idiomatic Rust crate interface [README.md:68] |
| **Dart/Flutter** | `flutter pub add zvec` | Dart package for mobile/desktop Flutter apps [README.md:69] |

Sources: README.md, pyproject.toml

---

## 4. CLI Tools

- **zvec-grep (`zg`)**: A local-first workspace search CLI that unifies ripgrep regex, BM25 full-text search, and vector similarity search [README.md:40,71].
- **local_builder**: Offline index construction utility driven by YAML configuration files [tools/core/README.md:133-137].
- **recall** and **bench**: Evaluation binaries for computing recall accuracy against ground-truth datasets and measuring QPS and query latency under multi-threaded loads [tools/core/README.md:140-148].

Sources: README.md, tools/core/README.md

---

## 5. Code-Entity Bridging Diagrams

### Diagram 1: Natural Language Space to C API Code Entities (`zvec_collection_schema_create`, `zvec_collection_create_and_open`, `zvec_collection_insert`)

```mermaid
flowchart TD
  UserIntent[""User_Defines_Collection_And_Inserts_Docs""] --> CreateSchema[""zvec_collection_schema_create()""]
  CreateSchema --> AddField[""zvec_field_schema_create()""]
  AddField --> SetParams[""zvec_index_params_create()""]
  SetParams --> OpenCol[""zvec_collection_create_and_open()""]
  OpenCol --> CreateDoc[""zvec_doc_create()""]
  CreateDoc --> InsertBatch[""zvec_collection_insert()""]
  InsertBatch --> ExecuteQuery[""zvec_collection_query()""]

  subC1[""Schema Layer""]
  subC1 --> CreateSchema
  subC1 --> AddField
  subC1 --> SetParams

  subC2[""Database Runtime""]
  subC2 --> OpenCol
  subC2 --> CreateDoc
  subC2 --> InsertBatch
  subC2 --> ExecuteQuery
```

Sources: examples/c/optimized_example.c, tests/c/utils.c

---

### Diagram 2: Natural Language Space to C++ Core ANN Index Entities (`HNSWIndexParamBuilder`, `IndexFactory`, `Index::Pointer`)

```mermaid
flowchart TD
  UserIntent[""User_Builds_And_Queries_HNSW_Index""] --> ParamBuild[""HNSWIndexParamBuilder().build()""]
  ParamBuild --> FactoryCreate[""IndexFactory::CreateAndInitIndex()""]
  FactoryCreate --> IndexPtr[""Index::Pointer""]
  IndexPtr --> AddVec[""index->add(vector_data, doc_id)""]
  AddVec --> TrainIndex[""index->train()""]
  TrainIndex --> SearchQuery[""index->search(query_param)""]
  SearchQuery --> Res[""SearchResult""]

  subCore1[""Parameter Configuration""]
  subCore1 --> ParamBuild

  subCore2[""Core Execution Pipeline""]
  subCore2 --> FactoryCreate
  subCore2 --> IndexPtr
  subCore2 --> AddVec
  subCore2 --> TrainIndex
  subCore2 --> SearchQuery
```

Sources: examples/c++/core/main.cc

---

## 6. Summary of Key Functions and Classes

| Module / Language | Symbol / Class Name | Primary Responsibility |
|-------------------|---------------------|------------------------|
| **C API** | `zvec_collection_schema_create()` | Allocates collection schema descriptor |
| **C API** | `zvec_collection_create_and_open()`| Initializes storage and opens collection |
| **C++ Core** | `HNSWIndexParamBuilder` | Configures HNSW index construction parameters |
| **C++ Core** | `IndexFactory` | Instantiates vector search index plugins |
| **Python SDK** | `zvec.CollectionSchema` | High-level Python schema wrapper |
| **CLI Tools** | `local_builder` | Offline index compiler binary |

Sources: examples/c/optimized_example.c, examples/c++/core/main.cc, pyproject.toml

---

# Page: Python API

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

# Page: Collection and Document Model

# Collection and Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/test_collection_fts.py](python/tests/test_collection_fts.py)
- [python/tests/test_collection_group_by.py](python/tests/test_collection_group_by.py)
- [python/tests/test_convert.py](python/tests/test_convert.py)
- [python/tests/test_doc.py](python/tests/test_doc.py)
- [python/zvec/__init__.py](python/zvec/__init__.py)
- [python/zvec/__init__.pyi](python/zvec/__init__.pyi)
- [python/zvec/extension/multi_vector_reranker.py](python/zvec/extension/multi_vector_reranker.py)
- [python/zvec/model/collection.py](python/zvec/model/collection.py)
- [python/zvec/model/convert.py](python/zvec/model/convert.py)
- [python/zvec/model/doc.py](python/zvec/model/doc.py)
- [python/zvec/model/param/__init__.py](python/zvec/model/param/__init__.py)
- [python/zvec/model/schema/field_schema.py](python/zvec/model/schema/field_schema.py)
- [src/binding/python/model/python_collection.cc](src/binding/python/model/python_collection.cc)
- [src/include/zvec/db/collection.h](src/include/zvec/db/collection.h)

</details>



## Purpose and Scope
This page details the Python Collection and Document model (`Collection`, `Doc`, `DocIterator`) in `zvec`, serving as the primary bridge between user-facing Python operations and high-performance C++ core storage and execution engines. It covers collection lifecycle management (`create_and_open`, `open`, `destroy`, `flush`, `close`), Data Definition Language (DDL) and Data Manipulation Language (DML) operations, document internal structures, and snapshot semantics provided by `DocIterator`.

Sources: [python/zvec/model/collection.py:110-123](), [python/zvec/model/doc.py:29-63](), [src/include/zvec/db/collection.h:29-135]()

---

## 1. Document Data Structure (`Doc`)

The `Doc` class is a flexible container for multi-modal data. In the Python API, it encapsulates a Primary Key (PK), an optional relevance score, and key-value pairs representing scalar fields and named vector embeddings. It is designed to be immutable after creation and facilitates JSON serialization by normalizing vectors (such as `numpy.ndarray`) into plain Python lists [python/zvec/model/doc.py:29-77]().

### Supported Data Types & Normalization
`Doc` supports scalar fields (`bool`, integer types, floating point types, strings) and vector types (dense arrays and sparse dictionaries). In Python, input vectors containing `numpy.ndarray` instances are automatically converted via `_normalize_vectors` to standard lists to guarantee immutability and JSON serialization [python/zvec/model/doc.py:176-184]().

### Accessor Methods
- `has_field(name: str) -> bool`: Checks the presence of a scalar field [python/zvec/model/doc.py:78-87]().
- `has_vector(name: str) -> bool`: Checks the presence of a named vector [python/zvec/model/doc.py:89-98]().
- `field(name: str)`: Retrieves scalar field value [python/zvec/model/doc.py:111-120]().
- `vector(name: str)`: Retrieves vector value [python/zvec/model/doc.py:100-110]().
- `field_names() -> list[str]`: Lists all scalar field names [python/zvec/model/doc.py:130-136]().
- `vector_names() -> list[str]`: Lists all vector field names [python/zvec/model/doc.py:122-129]().

### Serialization and Conversion
- Field serialization and deserialization in C++ handle all supported types, including endian-aware byte conversions [src/binding/python/model/python_doc.cc:100-123]().
- Conversion between Python `Doc` objects and C++ `_Doc` instances is managed by `convert_to_cpp_doc` and `convert_to_py_doc` [python/zvec/model/convert.py:20-54]().

Sources: [python/zvec/model/doc.py:29-184](), [src/binding/python/model/python_doc.cc:100-123](), [python/zvec/model/convert.py:20-54]()

---

## 2. Collection Lifecycle Management

The `Collection` class represents an operational dataset in `zvec`, exposing methods for collection lifecycle, schema inspection, DML, DDL, and query execution [python/zvec/model/collection.py:110-123]().

### Factory Methods
- `create_and_open(path: str, schema: CollectionSchema, option: CollectionOption) -> Collection`: Creates a new collection on disk using the provided schema and options, then opens it [src/include/zvec/db/collection.h:41-43](), [python/zvec/__init__.pyi:135-137]().
- `open(path: str, option: CollectionOption) -> Collection`: Opens an existing collection from disk [src/include/zvec/db/collection.h:52-53](), [python/zvec/__init__.pyi:139]().

Both operations release the Python GIL during blocking filesystem and I/O tasks, returning an initialized Python `Collection` wrapping a native C++ `_Collection` [src/binding/python/model/python_collection.cc:130-150]().

### Lifecycle Methods
- **`close()`**: Flushes pending writes, releases native handles, and frees file locks so the path can be reopened or removed [python/zvec/model/collection.py:124-136]().
- **`destroy()`**: Irreversibly deletes collection data from disk [python/zvec/model/collection.py:170-176]().
- **`flush()`**: Forces all buffered writes to disk to ensure durability [python/zvec/model/collection.py:178-183]().
- **`stats`**: Returns runtime statistics (e.g., document count) [python/zvec/model/collection.py:165-168]().
- **`path`**: Returns the filesystem path [python/zvec/model/collection.py:150-153]().
- **`option`**: Returns the opening options [python/zvec/model/collection.py:155-158]().

Title: Collection Lifecycle Data Flow
```mermaid
flowchart TD
    NL_Init["InitializeCollection"] --> PY_CreateOpen["Collection.create_and_open / open"]
    PY_CreateOpen --> BIND_DB["ZVecPyCollection::bind_db_methods"]
    BIND_DB --> CPP_Collection["zvec::Collection"]

    NL_Close["CloseCollection"] --> PY_Close["Collection.close()"]
    PY_Close --> BIND_DDL["ZVecPyCollection::bind_ddl_methods"]
    BIND_DDL --> CPP_Close["Collection::close()"]

    NL_Flush["FlushWrites"] --> PY_Flush["Collection.flush()"]
    PY_Flush --> BIND_DDL
    BIND_DDL --> CPP_Flush["Collection::flush()"]

    NL_Destroy["DestroyCollection"] --> PY_Destroy["Collection.destroy()"]
    PY_Destroy --> BIND_DDL
    BIND_DDL --> CPP_Destroy["Collection::destroy()"]
```
Sources: [python/zvec/model/collection.py:110-183](), [src/include/zvec/db/collection.h:41-71](), [src/binding/python/model/python_collection.cc:130-199]()

---

## 3. Data Manipulation Language (DML) Operations

The `Collection` class provides batch mutation APIs, each returning a list of per-document `Status` objects.

- **`insert(docs: list[Doc]) -> list[Status]`**: Inserts new documents; fails on duplicate IDs [python/zvec/model/collection.py:312-326]().
- **`update(docs: list[Doc]) -> list[Status]`**: Replaces existing documents; fails if IDs are missing [python/zvec/model/collection.py:328-341]().
- **`upsert(docs: list[Doc]) -> list[Status]`**: Inserts or updates documents regardless of prior existence [python/zvec/model/collection.py:343-356]().
- **`delete(pks: list[str]) -> list[Status]`**: Removes documents by their primary keys [python/zvec/model/collection.py:358-372]().
- **`delete_by_filter(filter_expression: str) -> None`**: Deletes documents matching a SQL-like predicate [python/zvec/model/collection.py:374-381]().
- **`fetch(pks: list[str], output_fields: Optional[list[str]] = None, include_vector: bool = True) -> dict[str, Doc]`**: Retrieves documents by primary keys [python/zvec/model/collection.py:383-405]().

Title: DML Operations Data Flow
```mermaid
flowchart LR
    NL_DML["User DML Request"] --> PY_API["Collection.insert / update / upsert / delete / fetch"]
    PY_API --> BIND_DML["ZVecPyCollection::bind_dml_methods"]
    BIND_DML --> CPP_Core["zvec::Collection DML API"]
```
Sources: [python/zvec/model/collection.py:312-405](), [src/include/zvec/db/collection.h:94-114]()

---

## 4. Data Definition Language (DDL) Operations

DDL methods modify collection schema, indexes, or columns.

### Index & Column Management
- **`create_index(field_name: str, index_param: IndexParam, option: IndexOption = IndexOption()) -> None`**: Builds vector, inverted, or FTS indexes on specified fields [python/zvec/model/collection.py:186-224]().
- **`drop_index(field_name: str) -> None`**: Removes an existing index [python/zvec/model/collection.py:226-234]().
- **`add_column(...)`**, **`drop_column(...)`**, **`alter_column(...)`**: Manage schema column evolution [python/zvec/model/collection.py:246-300]().
- **`optimize(option: OptimizeOption = OptimizeOption()) -> None`**: Triggers segment merging and compaction [python/zvec/model/collection.py:236-244]().

Title: DDL Operations Data Flow
```mermaid
flowchart LR
    NL_DDL["User DDL Request"] --> PY_DDL["Collection.create_index / add_column / optimize"]
    PY_DDL --> BIND_DDL["ZVecPyCollection::bind_ddl_methods"]
    BIND_DDL --> CPP_DDL["zvec::Collection DDL API"]
```
Sources: [python/zvec/model/collection.py:186-300](), [src/include/zvec/db/collection.h:73-92]()

---

## 5. Document Iterator (`DocIterator`)

The `DocIterator` class provides snapshot isolation over a collection's documents taken at the time of call [src/include/zvec/db/collection.h:124-125]().

- Implements Python iterator and context manager protocols (`with collection.iter_docs() as docs:`) [python/zvec/model/collection.py:54-108]().
- Converts C++ `_Doc` instances into Python `Doc` objects via `convert_to_py_doc` [python/zvec/model/collection.py:81-82]().
- Closing the iterator releases the collection's active-iterator slot, allowing schema DDL changes, destruction, or optimization tasks that would otherwise be blocked [python/zvec/model/collection.py:64-67]().

Sources: [python/zvec/model/collection.py:54-108](), [src/include/zvec/db/collection.h:124-125]()

---

# Associations between Natural Language Concepts and Code Entities

Title: Natural Language to Code Entity Mapping (Models)
```mermaid
flowchart TD
    NL_COLL["Collection Dataset"] --> PY_COLL["zvec.model.collection.Collection"]
    PY_COLL -- "wraps" --> CPP_COLL["zvec::Collection"]
    NL_DOC["Document Model"] --> PY_DOC["zvec.model.doc.Doc"]
    PY_DOC -- "converts to/from" --> CPP_DOC["zvec::_Doc"]
    NL_ITER["Document Iterator"] --> PY_ITER["zvec.model.collection.DocIterator"]
    PY_ITER -- "wraps" --> CPP_ITER["zvec::DocIterator"]
```

Title: Natural Language to Code Entity Mapping (Operations)
```mermaid
flowchart TD
    NL_DDL_OP["DDL Operations"] --> PY_DDL["Collection.create_index / add_column / optimize"]
    PY_DDL --> CPP_DDL["zvec::Collection DDL methods"]
    
    NL_DML_OP["DML Operations"] --> PY_DML["Collection.insert / update / delete / fetch"]
    PY_DML --> CPP_DML["zvec::Collection DML methods"]
    
    NL_QUERY_OP["Query & Iteration"] --> PY_Q["Collection.query / iter_docs"]
    PY_Q --> CPP_Q["zvec::Collection query / create_iterator"]
```

Sources: [python/zvec/model/doc.py:29-184](), [python/zvec/model/collection.py:54-405](), [src/include/zvec/db/collection.h:29-137](), [src/binding/python/model/python_collection.cc:15-199](), [python/zvec/model/convert.py:20-54]()

---

# Page: Schema and Index Parameters

# Schema and Index Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/test_params.py](python/tests/test_params.py)
- [python/tests/test_schema.py](python/tests/test_schema.py)
- [python/zvec/model/param/__init__.pyi](python/zvec/model/param/__init__.pyi)
- [src/binding/python/model/param/python_param.cc](src/binding/python/model/param/python_param.cc)
- [src/db/index/common/schema.cc](src/db/index/common/schema.cc)
- [src/db/index/common/type_helper.h](src/db/index/common/type_helper.h)
- [src/include/zvec/db/index_params.h](src/include/zvec/db/index_params.h)
- [tests/db/index/common/schema_test.cc](tests/db/index/common/schema_test.cc)

</details>



This page provides an in-depth technical explanation of the schema structures and index parameter classes that define how data is organized and indexed in Zvec. It covers the `CollectionSchema`, `FieldSchema`, and `VectorSchema` classes, as well as detailed parameter classes for various index types: `HnswIndexParam`, `IVFIndexParam`, `FlatIndexParam`, `HnswRabitqIndexParam`, `IvfRabitqIndexParam`, `InvertIndexParam`, `DiskAnnIndexParam`, `VamanaIndexParam`, `FtsIndexParam`, plus enumerations such as `DataType`, `MetricType`, and `QuantizeType`. Validation rules on schema and index configurations are also described.

---

## Overview of Schema Components

Zvec organizes data collections via a hierarchical schema model implemented primarily in C++, with Python bindings exposed through pybind11.

- **CollectionSchema**: Represents the entire collection's schema, holding all field definitions (both scalar and vector). It controls schema validation and lifecycle. Implemented in C++ and exposed to Python [src/binding/c/c_api.cc:38]() (indirectly via `zvec/db/schema.h`), [python/zvec/model/schema/collection_schema.py:59-64]().

- **FieldSchema**: Defines a single field (or column) in the collection schema, including its name, data type, dimension (for vectors), and optionally attached `IndexParams`. Covers scalar types and vector fields (dense and sparse) [src/include/zvec/db/index_params.h:37-68](), [src/db/index/common/schema.cc:82-180]().

- **VectorSchema**: Python-layer subclass specializing `FieldSchema` for vector data. Requires a dimension attribute and supports vector-specific datatypes [python/zvec/model/schema/field_schema.py:189-212]().

### Schema Entity Mappings Across Layers

This diagram bridges natural language schema elements to Python and C++ code entities:

```mermaid
graph TD
    subgraph Natural_Language_Space
        Collection["Collection"]
        ScalarField["ScalarField"]
        VectorField["VectorField"]
        Index["IndexParams"]
    end

    subgraph Python_Entity_Space
        PyCollection["CollectionSchema (Python)"]
        PyField["FieldSchema (Python)"]
        PyVector["VectorSchema (Python)"]
    end

    subgraph Cpp_Entity_Space
        CppCollection["CollectionSchema (C++)"]
        CppField["FieldSchema (C++)"]
        CppIndex["IndexParams (base)"]
        CppVectorIndex["VectorIndexParams (derived)"]
    end

    Collection --> PyCollection
    ScalarField --> PyField
    VectorField --> PyVector
    Index --> CppIndex

    PyCollection -->|binds to| CppCollection
    PyField -->|binds to| CppField
    PyVector -->|binds to| CppField
    CppCollection -->|contains| CppField
    CppField -->|owns| CppIndex
    CppIndex -->|specializes| CppVectorIndex
```

Sources: [src/include/zvec/db/index_params.h:37-68](), [python/zvec/model/schema/field_schema.py:189-212](), [src/db/index/common/schema.cc:82-180]()

---

## Field and Vector Schemas

### FieldSchema

`FieldSchema` encapsulates the definition of a collection's field (column):

- **Attributes**: 
  - `name`: field name, must be unique and conform to regex validation (`FIELD_NAME_REGEX`).
  - `data_type`: enumerated `DataType` (e.g., INT32, FLOAT, STRING, VECTOR_FP32, SPARSE_VECTOR_FP32, etc.).
  - `dimension`: applicable for vector fields (dense/sparse).
  - `index_params`: optional pointer to an `IndexParams` subclass instance defining indexing.

- **Supported data types** include scalars like `INT32`, `INT64`, `FLOAT`, etc., and vectors: dense (`VECTOR_FP32`, `VECTOR_FP16`, `VECTOR_INT8`) and sparse (`SPARSE_VECTOR_FP32`, `SPARSE_VECTOR_FP16`).

- Field names are validated at the C++ level for conformity; vector dimensions for dense vectors must be in (0, 20000] [src/db/index/common/schema.cc:82-123](), [src/include/zvec/db/index_params.h:37-68]().

- The C++ schema layer performs extensive validation including index parameter compatibility with the field's data type and dimension.

- Python bindings mirror these attributes and enforce types [python/zvec/model/schema/field_schema.py:45-62]().

### VectorSchema

- Inherits `FieldSchema` with additional constraints required for vector fields:

  - `dimension`: positive integer.

  - Supports dense vector data types such as `VECTOR_FP32`, `VECTOR_FP16`, and `VECTOR_INT8`.

  - Sparse vector types supported include `SPARSE_VECTOR_FP32` and `SPARSE_VECTOR_FP16`.

- Python class specialized for vector fields, wrapping the C++ `FieldSchema` with vector-specific validation [python/zvec/model/schema/field_schema.py:189-212]().

### Vector DataType and Index Type Constraints

The following restrictions are enforced during schema validation:

| Property               | Dense Vector                                   | Sparse Vector                 |
|------------------------|-----------------------------------------------|------------------------------|
| Supported DataTypes    | `VECTOR_FP32`, `VECTOR_FP16`, `VECTOR_INT8`   | `SPARSE_VECTOR_FP32`, `SPARSE_VECTOR_FP16` |
| Supported Index Types  | `FLAT`, `HNSW`, `HNSW_RABITQ`, `IVF`, `IVF_RABITQ`, `DISKANN`, `VAMANA` | `FLAT`, `HNSW`                |
| Dimension Limits      | Must be between 1 and 20000                     | No fixed dimension constraints |
| Allowed QuantizeTypes | `FP16`, `INT8`, `INT4`, `RABITQ`               | `FP16`                       |

These constraints are implemented in C++ in `FieldSchema::validate()` [src/db/index/common/schema.cc:82-182]().

Sources: [src/db/index/common/schema.cc:33-59](), [python/zvec/model/schema/field_schema.py:45-62,189-212](), [src/include/zvec/db/index_params.h:158-207]()

---

## Index Parameters

Index parameters specify column index configurations and influence indexing algorithms and behaviors for both scalar and vector data.

### Base Class: `IndexParams`

- Abstract base class defined in C++ with virtual methods for cloning, equality comparison, and string serialization [src/include/zvec/db/index_params.h:37-68]().

- Property `type()` returns an `IndexType` enumerator indicating the index variant (e.g., `HNSW`, `IVF`, `FLAT`, `INVERT`, `FTS`, etc.).

- Supports a method `is_vector_index_type()` that returns true for vector index types.

---

### Scalar Index Parameter: `InvertIndexParams`

- Represents parameters for an inverted index used for scalar data like strings and tokens [src/include/zvec/db/index_params.h:73-121]().

- Key attributes:

  - `enable_range_optimization` (bool): Enables range query optimizations.

  - `enable_extended_wildcard` (bool): Enables suffix and infix wildcard searches (prefix always enabled).

- Methods provide cloning and equality.

- Python binding: `InvertIndexParam` exposes these parameters as read-only properties [python/zvec/model/param/__init__.pyi:192-209]().

---

### Full-Text Search (FTS) Index Parameters: `FtsIndexParams`

- Controls tokenizer and token filter settings for full-text search columns.

- Validation attempts to create a tokenizer pipeline based on tokenizer name and filter definitions to verify correctness.

- Supports tokenizer names like `"jieba"`, `"standard"`, `"ngram"`, and filters such as `"lowercase"`, `"ascii_folding"`, and `"stemmer"` [src/db/index/common/schema.cc:60-80]().

- Also exists as a Python class `FtsIndexParam` exposing these settings.

---

### Vector Index Parameters: `VectorIndexParams` and Derived Classes

The base vector index params class encapsulates:

- `metric_type`: Similarity/distance metric (e.g., `L2`, `IP`, `COSINE`).

- `quantize_type`: Vector quantization scheme (e.g., `FP16`, `INT8`, `INT4`, `RABITQ`, or undefined).

- `quantizer_param`: Nested parameter class containing additional quantization options such as rotation [src/include/zvec/db/index_params.h:158-217]().

Derived subclasses specify index-specific parameters.

---

#### HnswIndexParam

- Configuration for the Hierarchical Navigable Small World (HNSW) ANN index [src/include/zvec/db/index_params.h:222-265]().

- Primary parameters:

  - `m`: Number of neighbors per HNSW node (default 50).

  - `ef_construction`: Size of the candidate queue during graph building (default 500).

  - `quantize_type`: Vector quantization scheme applied.

  - `use_flat_contiguous_memory`: Whether flat data auxiliary index uses contiguous memory arena.

  - `flat_data_type`: Optional data type for the auxiliary flat index.

- Python binding: `HnswIndexParam` [python/zvec/model/param/__init__.pyi:347-380]().

---

#### IVFIndexParam

- Parameters for the Inverted File (IVF) index variant [src/include/zvec/db/index_params.h:298-324]().

- Key fields:

  - `n_list`: Number of coarse clusters (inverted lists).

  - `n_iters`: Number of iterations for k-means centroid training.

  - `use_soar`: Enable SOAR optimization heuristics.

  - `metric_type`, `quantize_type`.

- Python binding: `IVFIndexParam` [python/zvec/model/param/__init__.pyi:628-662]().

---

#### FlatIndexParam

- Implements brute-force exact search over vectors.

- Parameters include:

  - `metric_type` and `quantize_type` for distance and compression.

  - `use_contiguous_memory`: Optimize memory layout and allocation for speed [src/include/zvec/db/index_params.h:270-285]().

- Python binding: `FlatIndexParam` [python/zvec/model/param/__init__.pyi:212-244]().

---

#### HnswRabitqIndexParam

- Hybrid index combining HNSW with RaBitQ quantization (a specialized compressed approximation technique).

- Parameters include:

  - `total_bits`, `num_clusters`, `sample_count` for the RaBitQ quantizer training.

- Restricts data type to `VECTOR_FP32`, with dimension limits and metric restrictions.

- Validation disables if RaBitQ feature is unsupported at build time [src/include/zvec/db/index_params.h:237-268](), [src/db/index/common/schema.cc:159-178]().

- Python binding: `HnswRabitqIndexParam`.

---

#### IvfRabitqIndexParam

- Variant of IVF index using RaBitQ quantization.

- Parameters and constraints parallel those of HnswRabitq with IVF internals.

---

#### VamanaIndexParam

- Parameters for the in-memory DiskANN Vamana graph-based index [src/include/zvec/db/index_params.h:356-386]().

- Controls graph construction and search behavior:

  - `max_degree`: Max graph node out-degree.

  - `search_list_size`: Candidate counts during search.

  - `alpha`: Scaling factor controlling edge selection in graph pruning.

  - Flags for saturation and pruning.

- Supports quantization and compression configuration.

- Python binding: `VamanaIndexParam` [python/zvec/model/param/__init__.pyi:824-862]().

---

#### DiskAnnIndexParam (Python only)

- DiskAnn index combines compressed in-memory vectors with high-definition on-disk vectors.

- Parameters include max degree, list size, product quantization chunk count, and quantization type.

- Default values and argument validation are exposed in Python API [python/zvec/model/param/__init__.pyi:140-174]().

---

## Enumerations and Validation

### Enumerations

Defined types for data and parameters used across schemas and index params:

- **DataType**: Storage types for fields (e.g., `INT32`, `FLOAT`, `VECTOR_FP32`, `SPARSE_VECTOR_FP32`) [src/db/index/common/type_helper.h:132-212]().

- **IndexType**: Index algorithms supported like `HNSW`, `IVF`, `FLAT`, `INVERT`, `HNSW_RABITQ`, `IVF_RABITQ`, `DISKANN`, `VAMANA`, `FTS` [src/binding/python/model/param/python_param.cc:25-48]().

- **MetricType**: Similarity/distance metrics include:

  - `L2` (Euclidean)

  - `IP` (Inner Product)

  - `COSINE`

- **QuantizeType**: Vector compression schemes:

  - `UNDEFINED`: No quantization.

  - `FP16`: 16-bit floating point compression.

  - `INT8`, `INT4`: Integer quantization.

  - `RABITQ`: RaBitQ quantization scheme [src/binding/python/model/param/python_param.cc:50-78]().

### QuantizerParam

- Encapsulates quantization options such as rotation for INT8 quantization to reduce error [src/include/zvec/db/index_params.h:128-153]().

---

### Validation Rules in Schema Layer

The C++ schema validation ensures compatibility and correctness of configurations:

- Field names must be non-empty and match `FIELD_NAME_REGEX`.

- Dense vector fields must have dimensions in (0, 20000].

- Data types for dense vectors: only `VECTOR_FP32`, `VECTOR_FP16`, `VECTOR_INT8` supported.

- Data types for sparse vectors: only `SPARSE_VECTOR_FP32`, `SPARSE_VECTOR_FP16`.

- Allowed index types for dense vector fields: `FLAT`, `HNSW`, `HNSW_RABITQ`, `IVF`, `IVF_RABITQ`, `DISKANN`, `VAMANA`.

- Sparse vectors support only `FLAT` and `HNSW` indices.

- Sparse vector indices support only the `IP` metric type.

- RabitQ indices (`HNSW_RABITQ`, `IVF_RABITQ`) require dimension in [32, 512] and data type `VECTOR_FP32`. Only metrics `L2`, `IP`, `COSINE` allowed.

- Full-text search indices must provide valid `FtsIndexParams`; tokenizer pipeline construction is used to validate parameters.

- Quantize types allowed are constrained by data type:

  - Dense FP32 vectors support `FP16`, `INT8`, `INT4`, `RABITQ`.

  - Sparse FP32 vectors support only `FP16`.

- If RaBitQ is not supported on the platform (compile-time define), validation for RabitQ indices is bypassed.

Validation is implemented in `FieldSchema::validate()` in C++ [src/db/index/common/schema.cc:82-182]().

---

### DataType and QuantizeType Compatibility Diagram

The following graph summarizes compatibility between data types and quantization schemes:

```mermaid
graph LR
    FP32_Vector["DataType::VECTOR_FP32"]
    Sparse_FP32["DataType::SPARSE_VECTOR_FP32"]
    Quantize_FP16["QuantizeType::FP16"]
    Quantize_INT8["QuantizeType::INT8"]
    Quantize_INT4["QuantizeType::INT4"]
    Quantize_RABITQ["QuantizeType::RABITQ"]

    FP32_Vector -->|supports| Quantize_FP16
    FP32_Vector -->|supports| Quantize_INT8
    FP32_Vector -->|supports| Quantize_INT4
    FP32_Vector -->|supports| Quantize_RABITQ

    Sparse_FP32 -->|supports| Quantize_FP16
```

Sources: [src/db/index/common/schema.cc:33-39]()

- The `QuantizerParam` (enable_rotate) can affect quantization accuracy for `INT8` types.

---

## Python Param Classes

The Python API exposes these classes as mostly immutable data classes, matching the underlying C++ implementations.

- All index param classes derive from `IndexParam`.

- Examples:

  - `InvertIndexParam(enable_range_optimization=True, enable_extended_wildcard=False)` [python/tests/test_params.py:61-65]()

  - `HnswIndexParam(metric_type=MetricType.L2, m=10, ef_construction=1000)` [python/tests/test_params.py:97-104]()

  - `IVFIndexParam(n_list=1000, quantize_type=QuantizeType.FP16)` [python/tests/test_params.py:183-188]()

  - `DiskAnnIndexParam(max_degree=100, list_size=50, pq_chunk_num=8)` [python/zvec/model/param/__init__.pyi:140-174]()

- Read-only attributes ensure param validity after creation.

- Classes like `FtsIndexParam` control tokenizer and filter configurations.

- Query param counterparts (e.g., `HnswQueryParam`, `IVFQueryParam`) allow specifying parameters for runtime search behavior.

- Validation and type enforcement raise Python exceptions on incorrect usage.

Sources: [python/zvec/model/param/__init__.pyi:140-174,192-209,212-244,255-296,347-380,628-662,824-862](), [src/binding/python/model/param/python_param.cc:25-78](), [python/tests/test_params.py:61-65,97-104,183-188]()

---

## Summary

Zvec's schema and index parameter subsystem carefully delineates data layout and indexing structure, supporting a variety of scalar and vector types with compatible index algorithms. Validation is enforced at schema creation to ensure correctness and performance expectations. This robust framework enables flexible, performant ANN and full-text search implementations within collections.

The Python API mirrors these sophisticated C++ types in immutable, typed classes providing clear configuration options for users.

---

Sources:  
- [src/include/zvec/db/index_params.h:37-68,73-121,128-217,222-268,270-324,356-386]()  
- [src/db/index/common/schema.cc:33-80,82-182,159-180]()  
- [python/zvec/model/schema/field_schema.py:45-62,189-212]()  
- [python/zvec/model/schema/collection_schema.py:59-64,110-114]()  
- [python/zvec/model/param/__init__.pyi:140-174,192-209,212-244,255-296,347-380,628-662,824-862]()  
- [src/binding/python/model/param/python_param.cc:25-78]()
- [src/binding/c/c_api.cc:38]()
- [python/tests/test_params.py:61-65,97-104,183-188]()

---

# Page: Query Interface and Execution

# Query Interface and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/test_collection.py](python/tests/test_collection.py)
- [python/tests/test_fts_query.py](python/tests/test_fts_query.py)
- [python/tests/test_query_executor.py](python/tests/test_query_executor.py)
- [python/zvec/executor/query_executor.py](python/zvec/executor/query_executor.py)
- [python/zvec/model/param/query.py](python/zvec/model/param/query.py)
- [src/binding/python/include/python_doc.h](src/binding/python/include/python_doc.h)
- [src/binding/python/model/python_doc.cc](src/binding/python/model/python_doc.cc)
- [src/db/collection_query_internal.h](src/db/collection_query_internal.h)
- [src/include/zvec/core/interface/constants.h](src/include/zvec/core/interface/constants.h)
- [src/include/zvec/db/query_params.h](src/include/zvec/db/query_params.h)
- [tests/db/index/common/query_params_test.cc](tests/db/index/common/query_params_test.cc)

</details>



This page documents the lifecycle of a query in `zvec`, tracing the process from the high-level Python `Query` abstraction through to the low-level C++ `SQLEngine` execution. It focuses on the key classes `Query`, `QueryContext`, `QueryExecutor`, and the `query()` method on `Collection`. It covers filter expressions, top-k parameterization, vector inclusion flags, output fields selection, and also explores full-text search (FTS) and hybrid FTS + vector queries. The Python executor dispatching mechanism and C++ query planning and execution details are also explained.

## Query Workflow Overview

The query process starts when a user calls the `Collection.query()` method in Python, passing either a single `Query` or multiple queries. A `Query` represents search parameters for a single field and can express vector search, ID-based lookup, full-text search (FTS), or combinations thereof (but vector + FTS is forbidden in one query). These query objects are assembled into a `QueryContext` which captures execution parameters like `topk`, filtering expressions, output fields, and reranking strategies.

The `QueryExecutor` takes the `QueryContext` and the underlying native `_Collection` binding and performs query building and dispatch to C++ through pybind11. It routes either single queries directly or multi-queries with re-ranking via `_MultiQuery`. C++ then leverages the `SQLEngine` for query validation, planning, execution, and result materialization.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual search pipeline components to their concrete code implementations:

```mermaid
graph TD
    subgraph "Python User Space"
        User["UserQuery"] -- "Collection.query()" --> Q["Query (python/zvec/model/param/query.py:49-175)"]
    end

    subgraph "Python Execution Layer"
        Q -- "passed to" --> QC["QueryContext (python/zvec/executor/query_executor.py:59-103)"]
        QC -- "managed by" --> QE["QueryExecutor (python/zvec/executor/query_executor.py:104-197)"]
    end

    subgraph "C++ Engine Space"
        QE -- "calls pybind11 binding" --> CPP_COLL["_Collection::Query (python/zvec/__init__.pyi)"]
        CPP_COLL -- "executes query" --> SE["SQLEngineImpl (src/db/sqlengine/sqlengine_impl.cc)"]
        SE -- "builds QueryInfo" --> QA["QueryAnalyzer (src/db/sqlengine/analyzer/query_analyzer.cc)"]
        SE -- "plans execution" --> QP["QueryPlanner (src/db/sqlengine/planner/query_planner.cc)"]
    end
```

Sources:
[python/zvec/model/param/query.py:49-175](),
[python/zvec/executor/query_executor.py:59-197](),
[src/db/sqlengine/sqlengine_impl.cc](),
[src/db/sqlengine/analyzer/query_analyzer.cc](),
[src/db/sqlengine/planner/query_planner.cc]()

## The Query Interface

### The `Query` Class

The core query input object is the `Query` dataclass, representing either a vector search or a full-text search condition for a specified field in the collection.

| Parameter | Type | Description |
|:----------|:-----|:------------|
| `field_name` | `str` | Name of the vector or FTS field to query against. |
| `id` | `Optional[str]` | Document ID to fetch the query vector from (optional). |
| `vector` | `VectorType` (list or numpy array) | Explicit query vector (dense or sparse). |
| `param` | `Optional[Union[HnswQueryParam, HnswRabitqQueryParam, IVFQueryParam, IvfRabitqQueryParam, FtsQueryParam]]` | Index-specific parameters controlling search behavior. |
| `fts` | `Optional[Fts]` | Full-text search parameters encapsulating `query_string` or `match_string`. |

The `Query` class enforces validation rules to maintain semantic clarity and exclusivity:

- A query cannot specify both an ID and an explicit vector [python/zvec/model/param/query.py:150-151]().
- FTS search cannot be combined with vector or ID search within the same `Query` [python/zvec/model/param/query.py:152-155]().
- When `fts` is specified, exactly one of `query_string` or `match_string` must be non-empty but not both [python/zvec/model/param/query.py:158-162]().

`VectorQuery` is a deprecated alias for `Query`, maintained for backward compatibility but emits a warning on use [python/zvec/model/param/query.py:165-175]().

```python
@dataclass(frozen=True)
class Query:
    field_name: str
    id: Optional[str] = None
    vector: VectorType = None
    param: Optional[...] = None
    fts: Optional[Fts] = None
    
    def _validate(self) -> None:
        if self.has_id() and self.has_vector():
            raise ValueError("Cannot provide both id and vector")
        if self.has_fts() and (self.has_vector() or self.has_id()):
            raise ValueError("Cannot combine fts with vector search fields (id/vector) in a single Query")
        if self.fts is not None and not self.has_fts():
            raise ValueError("Fts requires a non-empty query_string or match_string")
        if self._fts_query_string() and self._fts_match_string():
            raise ValueError(
                "Cannot provide both query_string and match_string in Fts; "
                "they are mutually exclusive"
            )
```

Sources:
[python/zvec/model/param/query.py:49-175](),
[python/tests/test_fts_query.py:23-76](),
[python/tests/test_query_executor.py:60-143]()

### Index-Specific Query Parameters

C++ query parameters (`QueryParams`) support specific configurations for different index backends, defined in [src/include/zvec/db/query_params.h:27-322]() and tested in [tests/db/index/common/query_params_test.cc:20-104]()）：

- `HnswQueryParams`: Controls `ef` search parameter, radius, linear search flags, refiner usage, and prefetch settings [src/include/zvec/db/query_params.h:69-115]().
- `IVFQueryParams`: Controls `nprobe`, refiner usage, and scaling factors [src/include/zvec/db/query_params.h:117-147]().
- `HnswRabitqQueryParams` & `IvfRabitqQueryParams`: Configure quantization-aware search parameters and scaling factors [src/include/zvec/db/query_params.h:149-206]().
- `FlatQueryParams`: Exact brute-force search parameters [src/include/zvec/db/query_params.h:208-228]().
- `DiskAnnQueryParams`: Controls disk-resident search list size [src/include/zvec/db/query_params.h:230-250]().
- `VamanaQueryParams`: Configures in-memory DiskANN search parameters, ef_search, and prefetch settings [src/include/zvec/db/query_params.h:252-322]().

Sources:
[src/include/zvec/db/query_params.h:27-322](),
[tests/db/index/common/query_params_test.cc:20-104]()

## Query Execution and Dispatch

### Query Context (`QueryContext`)

`QueryContext` encapsulates query execution parameters and the query list itself. It includes:

- `topk` — the maximum number of results to return [python/zvec/executor/query_executor.py:62]().
- `filter` — optional string filter expression restricting matching documents by scalar fields [python/zvec/executor/query_executor.py:63]().
- `include_vector` — flag to control if result vectors should be included in output documents [python/zvec/executor/query_executor.py:64]().
- `output_fields` — optional list of scalar field names to include in results (defaults to all) [python/zvec/executor/query_executor.py:65]().
- `reranker` — optional re-ranking protocol to merge results from multiple queries [python/zvec/executor/query_executor.py:66]().

```python
class QueryContext:
    def __init__(self, topk: int,
                 filter: Optional[str] = None,
                 include_vector: bool = False,
                 queries: Optional[list[Query]] = None,
                 output_fields: Optional[list[str]] = None,
                 reranker: Optional[ReRanker] = None):
        # query param
        self._filter = filter
        self._queries = queries or []
        self._topk = topk
        self._include_vector = include_vector
        self._output_fields = output_fields

        # reranker
        self._reranker = reranker
```

Sources:
[python/zvec/executor/query_executor.py:59-103]()

### Query Executor (`QueryExecutor`)

`QueryExecutor` orchestrates query building, dispatch, reranking, and result materialization. It routes differently depending on the provided queries and reranking strategies:

- **Single Query:** Send a single `_SearchQuery` directly to C++ [python/zvec/executor/query_executor.py:136-144]().
- **Multi-Query with Built-in Rerankers:** Assemble a `_MultiQuery` with multiple `_SearchQuery` subqueries and dispatch once to C++ for integrated reranking [python/zvec/executor/query_executor.py:166-168]().
- **Multi-Query with Custom Python Rerankers:** Run each query separately via C++; then merge and rerank results in Python [python/zvec/executor/query_executor.py:162-164]().

#### Key Functions and Data Flow:

- `_build_queries(ctx, collection)` converts `Query` objects into internal `_SearchQuery` objects, applying data type-aware numpy conversions to vectors, setting search parameters, filter expressions, topk, output fields, and flags [python/zvec/executor/query_executor.py:110-118]().

- `execute(ctx, collection)` is the main entry [python/zvec/executor/query_executor.py:120-133]():

  1. Calls `_build_queries` to prepare search query objects [python/zvec/executor/query_executor.py:126]().
  2. If only one query, invokes `_execute_single_query` [python/zvec/executor/query_executor.py:130]().
  3. For multiple queries:
     - If reranker is `RrfReRanker`, `WeightedReRanker`, `CallbackReRanker`: builds a `_MultiQuery` and dispatches once [python/zvec/executor/query_executor.py:166-168]().
     - Otherwise, executes each query individually and merges results by reranking in Python [python/zvec/executor/query_executor.py:162-164]().

- `_execute_single_query(query, collection)` calls C++ `_Collection.Query(_SearchQuery)`, receiving raw tuples that are converted to `Doc` objects in batch [python/zvec/executor/query_executor.py:136-144]().

- `_execute_multi_query(ctx, queries, collection)` handles the multi-query dispatch and reranking as described above [python/zvec/executor/query_executor.py:147-168]().

- `_build_multi_query(ctx, queries)` constructs the `_MultiQuery` C++ variant, setting per-subquery candidate counts, filter, output fields, and inclusion flags. It also encodes the rerank strategy into the multi-query [python/zvec/executor/query_executor.py:170-189]().

```mermaid
sequenceDiagram
    participant User as "PythonUser"
    participant QE as "QueryExecutor"
    participant C as "_Collection (pybind11)"
    participant SE as "SQLEngineImpl (src/db/sqlengine/sqlengine_impl.cc)"
    participant QP as "QueryPlanner (src/db/sqlengine/planner/query_planner.cc)"
    participant QT as "QueryTarget"

    User->>QE: "execute(ctx, collection)"
    QE->>QE: "_build_queries(ctx, collection)"
    QE->>C: "Query(_SearchQuery / _MultiQuery)"
    C->>SE: "execute(schema, SearchQuery, segments)"
    SE->>QT: "validate(field_schema, need_sanitize)"
    QT-->>SE: "validation status"
    SE->>QP: "create_filter_node(QueryNode)"
    SE-->>C: "Result<DocPtrList>"
    C-->>QE: "list<_Doc>"
    QE-->>User: "DocList"
```

Sources:
[python/zvec/executor/query_executor.py:34-197](),
[src/db/sqlengine/sqlengine_impl.cc](),
[src/db/sqlengine/planner/query_planner.cc]()

### Vector Conversion

A critical step in `_build_queries` is converting input vectors from Python lists or numpy arrays into 1D numpy arrays with the dtype matching the field schema [python/zvec/executor/query_executor.py:42-57](). Supported dense vector dtypes are `float16`, `float32`, `float64`, and `int8` [python/zvec/executor/query_executor.py:34-39](). Sparse vectors convert into appropriate dictionary formats for C++ consumption [python/tests/test_query_executor.py:126-143]().

This conversion ensures that vectors transmitted to the C++ core match the expected format, avoiding runtime type errors.

Sources:
[python/zvec/executor/query_executor.py:34-58](),
[python/tests/test_query_executor.py:126-143]()

### Scalar Filter Expressions, Top-K, Output Fields, and Include Vector Flag

- Filter expressions, expressed as strings, define scalar field predicates like `"weight > 10 AND height < 200"`. These filters are parsed and validated in the C++ SQL engine layer [python/zvec/executor/query_executor.py:63]().

- `topk` limits the number of returned documents per query [python/zvec/executor/query_executor.py:62]().

- `include_vector` controls whether the raw vectors (from indexed vector fields) are included in the query result documents [python/zvec/executor/query_executor.py:64]().

- `output_fields` specifies scalar forward fields to be retrieved; if none specified, all fields are retrieved [python/zvec/executor/query_executor.py:65]().

All these parameters flow from `QueryContext` through `_SearchQuery` or `_MultiQuery` bindings and eventually control the C++ execution plan.

Sources:
[python/zvec/executor/query_executor.py:59-197](),
[python/zvec/model/param/query.py:49-175]()

## C++ SQL Engine and Query Planning

The C++ `SQLEngineImpl` class is the core executor of query logic in `zvec`. It interprets the high-level search queries, applies filters, and dispatches work to segment scans and index lookups.

- It receives a `SearchQuery` or `MultiQuery`, along with a `CollectionSchema` and the current set of Segments [src/include/zvec/db/collection.h:104-107]().

- The engine first validates the scalar filter expressions for satisfiability and compatibility.

- It creates a `QueryInfo` object for each segment. This includes building AST nodes representing the filter and vector search constraints.

- These `QueryInfo` objects are passed to a `QueryPlanner`, which converts the logical query AST into an optimized Apache Arrow Acero execution graph.

- The graph performs vector or inverted index scans, filter application, group-by aggregation (for group_by_query), and produces result batches.

- Results are collected, dereferenced to pick up forward and vector fields, and returned as a `DocPtrList` [src/binding/python/model/python_collection.cc:30-43]().

```mermaid
graph LR
    SE["SQLEngineImpl::execute() (src/db/sqlengine/sqlengine_impl.cc)"] --> QA["QueryAnalyzer (src/db/sqlengine/analyzer/query_analyzer.cc)"]
    QA --> QP["QueryPlanner (src/db/sqlengine/planner/query_planner.cc)"]
    QP --> AC["Arrow Acero Execution Graph"]
    AC --> SEGMENTS["Segments (vector, scalar, FTS stores)"]
    SEGMENTS --> FILL["fill_result()"]
    FILL --> SE
```

Sources:
[src/db/sqlengine/sqlengine_impl.cc](),
[src/db/sqlengine/analyzer/query_analyzer.cc](),
[src/db/sqlengine/planner/query_planner.cc](),
[src/include/zvec/db/collection.h:104-107]()

### Full-Text Search (FTS) Support

FTS search parameters use the `Fts` dataclass containing either:

- `query_string`: complex FTS query expressions (e.g. `"+vector -slow \"exact phrase\""`) [python/zvec/model/param/query.py:38]().

- `match_string`: plain natural language phrase combined with a default/operator tokenization [python/zvec/model/param/query.py:39]().

FTS query validation ensures exclusivity and rejects invalid combinations [python/zvec/model/param/query.py:158-162]().

Internally, this translates to a `_Fts` C++ structure embedded in `_SearchQuery` [python/zvec/__init__.pyi](). The `SQLEngine` parses the FTS syntax and builds a search query plan involving the BM25 scorer, posting iterators, and text tokenizers.

```mermaid
flowchart TD
    UserQuery["UserDefinedQuery"] --> QueryObj["Query (fts parameter)"]
    QueryObj --> QE["QueryExecutor"]
    QE --> _SearchQuery["_SearchQuery with _Fts param"]
    _SearchQuery --> CPP_COLL["_Collection (pybind11)"]
    CPP_COLL --> SE["SQLEngineImpl::parse_fts_query()"]
    SE --> QA["QueryAnalyzer (src/db/sqlengine/analyzer/query_analyzer.cc)"]
    QA --> QP["QueryPlanner (src/db/sqlengine/planner/query_planner.cc)"]
```

Sources:
[python/zvec/model/param/query.py:33-47](),
[python/zvec/model/param/query.py:158-162](),
[src/db/sqlengine/sqlengine_impl.cc](),
[src/db/sqlengine/analyzer/query_analyzer.cc](),
[src/db/sqlengine/planner/query_planner.cc]()

### Hybrid FTS + Vector Search

Hybrid queries combining FTS and vector search are supported by passing multiple `Query` objects specifying different fields and search modes inside a single `Collection.query()` call. The `QueryExecutor` detects multi-query usage and wraps the queries into a multi-query dispatch [python/zvec/executor/query_executor.py:129-131]().

The C++ engine executes these subqueries in parallel and merges results using C++ built-in rerankers (RRF, Weighted, Callback) [python/zvec/executor/query_executor.py:166-168](). This enables complex hybrid retrieval with tight latency by leveraging efficient multi-query plans.

Sources:
[python/zvec/executor/query_executor.py:129-131](),
[python/zvec/executor/query_executor.py:166-168]()

---

# References

- Query dataclasses and FTS params: [python/zvec/model/param/query.py:49-175]()
- Query executor orchestration, vector conversion, reranking: [python/zvec/executor/query_executor.py:34-197]()
- C++ query execution, filtering, and planning: [src/db/sqlengine/sqlengine_impl.cc]()
- Query planning with Arrow Acero: [src/db/sqlengine/planner/query_planner.cc]()
- Query parameter base classes and specific types: [src/include/zvec/db/query_params.h:27-322]()
- FTS query parsing and integration: [src/db/sqlengine/sqlengine_impl.cc]()

---

# Page: Embedding Functions and Re-rankers

# Embedding Functions and Re-rankers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/test_collection_fts_vector_hybrid.py](python/tests/test_collection_fts_vector_hybrid.py)
- [python/tests/test_reranker.py](python/tests/test_reranker.py)
- [python/tests/test_util.py](python/tests/test_util.py)
- [python/zvec/common/constants.py](python/zvec/common/constants.py)
- [python/zvec/extension/__init__.py](python/zvec/extension/__init__.py)
- [python/zvec/extension/bm25_embedding_function.py](python/zvec/extension/bm25_embedding_function.py)
- [python/zvec/extension/embedding_function.py](python/zvec/extension/embedding_function.py)
- [python/zvec/extension/http_embedding_function.py](python/zvec/extension/http_embedding_function.py)
- [python/zvec/extension/jina_embedding_function.py](python/zvec/extension/jina_embedding_function.py)
- [python/zvec/extension/jina_function.py](python/zvec/extension/jina_function.py)
- [python/zvec/extension/rerank_function.py](python/zvec/extension/rerank_function.py)
- [src/binding/python/model/python_reranker.cc](src/binding/python/model/python_reranker.cc)
- [src/db/reranker/reranker.cc](src/db/reranker/reranker.cc)

</details>



This wiki page covers section 2.4 of the `zvec` codebase. Its purpose is to detail the extension layer: dense and sparse embedding function protocols, their built-in implementations, and multi-vector re-rankers (RRF, weighted, multi-vector).

---

## Overview

The extension layer bridges the gap between raw data (text, images, audio) and the core vector search engine. It consists of two primary components:

1.  **Embedding Functions**: Implementations of the `DenseEmbeddingFunction` and `SparseEmbeddingFunction` protocols that map input data to vector embeddings.
2.  **Re-rankers**: Logic to re-order initial search results based on cross-encoders, heuristic fusion algorithms like Reciprocal Rank Fusion (RRF), weighted score combinations, or user-defined callbacks.

Sources:
[python/zvec/extension/__init__.py:16-58]()
[python/zvec/extension/embedding_function.py:23-147]()

---

## Embedding Functions

`zvec` defines two primary embedding function protocols using Python’s `typing.Protocol` with `@runtime_checkable`. These protocols enable flexible and extensible implementations that transform multimodal input into vector embeddings.

### Protocols and Data Flow Overview

| Protocol | Input Type (`MD`) | Output Type | Description |
| :------- | :---------------- | :---------- | :---------- |
| `DenseEmbeddingFunction` | `TEXT`, `IMAGE`, `AUDIO` | `DenseVectorType` (list/array) | Maps multimodal input to fixed-length dense vectors. |
| `SparseEmbeddingFunction` | `TEXT`, `IMAGE`, `AUDIO` | `SparseVectorType` (dict) | Maps input to sparse vector — dict of `{index: weight}`. |

-   `DenseVectorType` can be `list[float]`, `list[int]`, or `numpy.ndarray` [python/zvec/common/constants.py:21]().
-   `SparseVectorType` is a `dict[int, float]` with only non-zero dimensions [python/zvec/common/constants.py:22]().
-   `MD` is a type variable bound to embeddable data types (`TEXT`, `IMAGE`, or `AUDIO`) [python/zvec/common/constants.py:30-33]().

These protocols specify a single method `embed(input)` that accepts multimodal data and returns the appropriate vector type.

### Embedding Function Protocol Interfaces

-   `DenseEmbeddingFunction[MD]` defines [python/zvec/extension/embedding_function.py:23-84]():

    ```python
    @abstractmethod
    def embed(self, input: MD) -> DenseVectorType:
        ...
    ```

-   `SparseEmbeddingFunction[MD]` defines [python/zvec/extension/embedding_function.py:88-147]():

    ```python
    @abstractmethod
    def embed(self, input: MD) -> SparseVectorType:
        ...
    ```

Users can implement these protocols to provide custom embedding functions.

Sources:
[python/zvec/extension/embedding_function.py:23-147]()
[python/zvec/common/constants.py:21-33]()

### Data Transformation Flow from Natural Language to C++ Binding

The flow from user raw input (text, images, audio) to C++ native query vector representations passes through embedding function implementations in Python, transforming inputs into dense or sparse vector formats consumed by the search engine.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input[""Hello World" (TEXT or IMAGE or AUDIO)"]
    end

    subgraph "PythonExtensionLayer (Embedding Functions)"
        EF["DenseEmbeddingFunction::embed()"]
        S_EF["SparseEmbeddingFunction::embed()"]

        DefaultLocal["DefaultLocalDenseEmbedding"]
        OpenAI["OpenAIDenseEmbedding"]
        QwenD["QwenDenseEmbedding"]
        QwenS["QwenSparseEmbedding"]
        Jina["JinaDenseEmbedding"]
        HTTP["HTTPDenseEmbedding"]

        BM25["BM25EmbeddingFunction"]
        LocalSparse["DefaultLocalSparseEmbedding"]
    end

    subgraph "C++BindingLayer (Search Query Embed Setters)"
        DenseVectorCPP["_SearchQuery::set_vector (dense)"]
        SparseVectorCPP["_SearchQuery::set_vector (sparse)"]
    end

    Input --> EF
    Input --> S_EF
    EF --> DefaultLocal
    EF --> OpenAI
    EF --> HTTP
    EF --> Jina
    EF --> QwenD
    S_EF --> BM25
    S_EF --> QwenS
    S_EF --> LocalSparse

    DefaultLocal -->|list[float]| DenseVectorCPP
    OpenAI -->|list[float]| DenseVectorCPP
    HTTP -->|list[float]| DenseVectorCPP
    Jina -->|list[float]| DenseVectorCPP
    QwenD -->|list[float]| DenseVectorCPP
    BM25 -->|dict[int,float]| SparseVectorCPP
    QwenS -->|dict[int,float]| SparseVectorCPP
    LocalSparse -->|dict[int,float]| SparseVectorCPP
```

Sources:
[python/zvec/common/constants.py:21-33]()
[python/zvec/extension/embedding_function.py:23-147]()
[python/zvec/extension/http_embedding_function.py:26-102]()
[python/zvec/extension/jina_embedding_function.py:24-155]()
[python/zvec/extension/__init__.py:16-58]()

---

### Built-in Embedding Function Implementations

#### Dense Embedding Functions

-   **`DefaultLocalDenseEmbedding`**:
    Provides local embedding using `sentence-transformers` models without network calls. Suitable for offline or privacy-sensitive deployments.
    Sources: [python/zvec/extension/__init__.py:29-33]()

-   **`OpenAIDenseEmbedding`**:
    Connects to OpenAI API for dense vector embeddings. Caches results and manages authentication.
    Sources: [python/zvec/extension/__init__.py:22]()

-   **`QwenDenseEmbedding`**:
    Uses Alibaba DashScope/Qwen API for dense embeddings with configurable models. Supports text and image input.
    Sources: [python/zvec/extension/__init__.py:24]()

-   **`HTTPDenseEmbedding`**:
    Minimal HTTP client calling any OpenAI-compatible embedding server (`/v1/embeddings`) using Python standard library, with LRU caching and automatic dimension detection [python/zvec/extension/http_embedding_function.py:26-162]().
    Sources: [python/zvec/extension/http_embedding_function.py:26-162]()

-   **`JinaDenseEmbedding`**:
    Integrates Jina AI embeddings API with support for task-specific embedding modes and Matryoshka representation learning (variable dimension) [python/zvec/extension/jina_embedding_function.py:24-155](). Base API connection shared via `JinaFunctionBase` [python/zvec/extension/jina_function.py:23-182]().
    Sources: [python/zvec/extension/jina_embedding_function.py:24-155](), [python/zvec/extension/jina_function.py:23-182]()

#### Sparse Embedding Functions

-   **`BM25EmbeddingFunction`**:
    BM25 sparse embeddings, returning a sparse dictionary of `{term_id: BM25Score}` suitable for FTS-like hybrid search [python/zvec/extension/bm25_embedding_function.py:24-149]().
    Sources: [python/zvec/extension/bm25_embedding_function.py:24-149]()

-   **`DefaultLocalSparseEmbedding`**:
    A local sparse embedding function implementation, useful for local sparse text vectorization.
    Sources: [python/zvec/extension/__init__.py:31]()

-   **`QwenSparseEmbedding`**:
    Qwen API sparse embedding counterpart to the dense embedding, returning sparse dictionary vectors for text input.
    Sources: [python/zvec/extension/__init__.py:24]()

---

## Re-rankers

Re-rankers are mechanisms to refine and reorder the set of candidate documents returned from initial retrieval. They work by fusing multiple results, weighting scores, or invoking model-based scoring functions for final ordering.

### Re-ranker Classes and Capabilities

| Class | Type | Description | Backend |
| :--- | :--- | :---------- | :------ |
| `RrfReRanker` | Heuristic fusion | Implements Reciprocal Rank Fusion (RRF) algorithm to combine multiple ranked lists. | C++ native via `_reranker_rerank` [src/binding/python/model/python_reranker.cc:39-61]() |
| `WeightedReRanker` | Weighted fusion | Combines scores from multiple queries with specified weights and normalization per metric type. | C++ native via `_reranker_rerank` [src/binding/python/model/python_reranker.cc:39-61]() |
| `CallbackReRanker` | Custom callback | Calls user-provided Python function for arbitrary reranking logic (bridged to C++ for efficiency). | C++ native via `_CallbackParams` [src/binding/python/model/python_reranker.cc:35-36]() |
| `DefaultLocalReRanker` | Model-based | Local Cross-Encoder re-ranker using SentenceTransformer for semantic reranking of candidate docs. | Python only |
| `QwenReRanker` | API-based | API-based reranking via Alibaba DashScope TextReRank service (`"gte-rerank-v2"`). | Python only |

Sources:
[python/zvec/extension/__init__.py:38-58]()
[python/zvec/extension/rerank_function.py:25-56]()
[python/zvec/extension/multi_vector_reranker.py:19-197]()
[python/zvec/extension/sentence_transformer_rerank_function.py:24-100]()
[python/zvec/extension/qwen_rerank_function.py:29-177]()
[src/binding/python/model/python_reranker.cc:23-88]()

### Data Flow for Multi-Vector Search and Re-ranking

```mermaid
graph LR
    subgraph "User Query Layer"
        InputQueries["Multi-Vector Queries"]
    end

    subgraph "Python QueryExecutor"
        QE["QueryExecutor::execute()"]
        RANK_LOCAL["DefaultLocalReRanker / QwenReRanker"]
    end

    subgraph "C++ Database Search"
        CollQuery["_Collection::Query()"]
        MQ["_MultiQuery"]
        RRF["RrfReRanker (C++)"]
        WGT["WeightedReRanker (C++)"]
        CALLBACK["CallbackReRanker (C++)"]
    end

    subgraph "Results Aggregation"
        Aggregated["Document Results (DocList)"]
    end

    InputQueries --> QE
    QE -- "Batch sub-queries" --> MQ
    MQ --> CollQuery
    CollQuery --> RRF
    CollQuery --> WGT
    CollQuery --> CALLBACK
    RRF --> Aggregated
    WGT --> Aggregated
    CALLBACK --> Aggregated
    QE -- "Python model-based rerank" --> RANK_LOCAL
    RANK_LOCAL --> Aggregated
```

Sources:
[python/zvec/extension/multi_vector_reranker.py:19-197]()
[python/zvec/extension/rerank_function.py:25-56]()
[src/db/reranker/reranker.cc:114-164]()
[src/binding/python/model/python_reranker.cc:63-88]()

---

### Implementation Highlights of C++ Native Re-ranker

The reranking core logic is implemented in `src/db/reranker/reranker.cc`:

-   **Score-based Reranking**: Uses a priority queue to efficiently select the top-N documents by score [src/db/reranker/reranker.cc:30-87](). The `score_based_rerank` function takes a `ScoreFn` to calculate contribution scores for each document.
-   **Normalization**: The `normalize_score` function converts scores from different metric types (e.g., L2, Inner Product, Cosine, BM25) into a normalized `[0, 1]` range for fair combination in weighted re-ranking [src/db/reranker/reranker.cc:89-108]().
-   **Dispatcher**: The `reranker::rerank` function dispatches reranking logic based on parameter variant (`RrfParams`, `WeightedParams`, or `CallbackParams`) [src/db/reranker/reranker.cc:114-164]().

These native rerankers directly work on the `Doc` C++ document wrapper, updating scores and returning a reordered top-N list.

Sources:
[src/db/reranker/reranker.cc:15-166]()

---

### Python Wrappers for Re-ranking

The Python module `python/zvec/extension/multi_vector_reranker.py` provides wrappers bridging to the C++ reranker implementations:

-   **Input/Output Conversion**: Python lists of `Doc` instances are converted to/from lists of C++ wrappers before and after reranking.
-   **`RrfReRanker`**: Exposes an API for RRF with a configurable rank constant, calling the C++ `_reranker_rerank` function [python/zvec/extension/multi_vector_reranker.py:19-59](), [src/binding/python/model/python_reranker.cc:39-61]().
-   **`WeightedReRanker`**: Accepts per-query weights and field schemas for normalization [python/zvec/extension/multi_vector_reranker.py:60-105]().
-   **`CallbackReRanker`**: Allows user callback functions for custom reranking logic [python/zvec/extension/multi_vector_reranker.py:106-145]().

Example usage (RRF):

```python
from zvec.extension import RrfReRanker
reranker = RrfReRanker(rank_constant=60)
merged_results = reranker.rerank([results_a, results_b], topn=10)
```

Sources:
[python/zvec/extension/multi_vector_reranker.py:19-197]()
[src/db/reranker/reranker.cc:114-164]()
[src/binding/python/model/python_reranker.cc:39-61]()
[python/tests/test_reranker.py:38-66]()
[python/tests/test_collection_fts_vector_hybrid.py:166-176]()

---

## Glossary of Terms and Classes

| Term | Description | Code Entity / File |
| :--- | :---------- | :----------------- |
| `DenseEmbeddingFunction` | Protocol for dense vector embedding functions | `python/zvec/extension/embedding_function.py` [python/zvec/extension/embedding_function.py:23-84]() |
| `SparseEmbeddingFunction` | Protocol for sparse vector embedding functions | `python/zvec/extension/embedding_function.py` [python/zvec/extension/embedding_function.py:88-147]() |
| `DefaultLocalDenseEmbedding` | Local dense embedding via SentenceTransformer | `python/zvec/extension/__init__.py` [python/zvec/extension/__init__.py:29-33]() |
| `OpenAIDenseEmbedding` | Dense embedding via OpenAI API | `python/zvec/extension/__init__.py` [python/zvec/extension/__init__.py:22]() |
| `QwenDenseEmbedding` | Dense embedding via Qwen API | `python/zvec/extension/__init__.py` [python/zvec/extension/__init__.py:24]() |
| `JinaDenseEmbedding` | Dense embedding via Jina AI API | `python/zvec/extension/jina_embedding_function.py` [python/zvec/extension/jina_embedding_function.py:24-155]() |
| `HTTPDenseEmbedding` | Dense embedding via generic HTTP OpenAI-compatible server | `python/zvec/extension/http_embedding_function.py` [python/zvec/extension/http_embedding_function.py:26-162]() |
| `BM25EmbeddingFunction` | Sparse BM25 text embedding | `python/zvec/extension/bm25_embedding_function.py` [python/zvec/extension/bm25_embedding_function.py:24-149]() |
| `RrfReRanker` | Reciprocal Rank Fusion heuristic re-ranker | `python/zvec/extension/multi_vector_reranker.py` [python/zvec/extension/multi_vector_reranker.py:19-59]() |
| `WeightedReRanker` | Weighted linear combination re-ranker | `python/zvec/extension/multi_vector_reranker.py` [python/zvec/extension/multi_vector_reranker.py:60-105]() |
| `CallbackReRanker` | Custom callback based reranker | `python/zvec/extension/multi_vector_reranker.py` [python/zvec/extension/multi_vector_reranker.py:106-145]() |
| `_MultiQuery` | C++ batch multi-vector query for efficient reranking | `src/binding/python/model/python_reranker.cc` [src/binding/python/model/python_reranker.cc:63-88]() |
| `_RrfParams` | C++ structure for RRF parameters | `src/binding/python/model/python_reranker.cc` [src/binding/python/model/python_reranker.cc:25-27]() |
| `_WeightedParams` | C++ structure for Weighted reranker parameters | `src/binding/python/model/python_reranker.cc` [src/binding/python/model/python_reranker.cc:29-32]() |
| `_CallbackParams` | C++ structure for Callback reranker parameters | `src/binding/python/model/python_reranker.cc` [src/binding/python/model/python_reranker.cc:34-36]() |

Sources: All above-linked files.

---

## References

-   `python/zvec/extension/__init__.py:16-58`
-   `python/zvec/extension/embedding_function.py:23-147`
-   `python/zvec/common/constants.py:21-33`
-   `python/zvec/extension/http_embedding_function.py:26-162`
-   `python/zvec/extension/jina_embedding_function.py:24-155`
-   `python/zvec/extension/bm25_embedding_function.py:24-149`
-   `python/zvec/extension/multi_vector_reranker.py:19-197`
-   `src/db/reranker/reranker.cc:15-166`
-   `python/zvec/extension/qwen_rerank_function.py:29-177`
-   `src/binding/python/model/python_reranker.cc:23-88`
-   `python/tests/test_reranker.py:38-66`
-   `python/tests/test_collection_fts_vector_hybrid.py:166-176`

---

# Page: Runtime Configuration and Typing

# Runtime Configuration and Typing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/detail/test_db_config.py](python/tests/detail/test_db_config.py)
- [python/tests/test_typing.py](python/tests/test_typing.py)
- [python/zvec/typing/__init__.pyi](python/zvec/typing/__init__.pyi)
- [python/zvec/zvec.py](python/zvec/zvec.py)
- [src/ailego/io/io_backend_def.h](src/ailego/io/io_backend_def.h)
- [src/ailego/parallel/thread_pool.cc](src/ailego/parallel/thread_pool.cc)
- [src/binding/python/model/common/python_config.cc](src/binding/python/model/common/python_config.cc)
- [src/binding/python/typing/python_type.cc](src/binding/python/typing/python_type.cc)
- [src/db/common/cgroup_util.cc](src/db/common/cgroup_util.cc)
- [src/db/common/cgroup_util.h](src/db/common/cgroup_util.h)
- [src/db/common/config.cc](src/db/common/config.cc)
- [src/include/zvec/ailego/io/io_backend.h](src/include/zvec/ailego/io/io_backend.h)
- [src/include/zvec/db/config.h](src/include/zvec/db/config.h)
- [tests/db/common/config_test.cc](tests/db/common/config_test.cc)
- [tests/db/common/global_resource_test.cc](tests/db/common/global_resource_test.cc)
- [tools/core/bench.cc](tools/core/bench.cc)

</details>



This section provides an in-depth technical description of the runtime configuration mechanisms and type system exposed by the zvec project. It covers global initialization and shutdown, logging configurations, memory and threading limits, the configuration of jieba tokenizer dictionary directories, introspection of I/O backends, and the typing enums provided by the `zvec.typing` Python module via the C++/Python binding layer. This page explains core implementation details, data flow, and key classes and functions involved.

---

## 1. Global Initialization and Runtime Configuration

### 1.1 Overview

zvec supports process-wide global configuration and initialization that affects core aspects such as logging, memory limits, threading behavior, and tokenizer dictionary paths. This global configuration is designed to be initialized once per process and provides runtime settings that influence various subsystems in a unified manner.

The global configuration struct `GlobalConfig::ConfigData` contains parameters including:

- Memory limit in bytes
- Log configuration (console/file, level, file rotation)
- Number of query and optimization threads and their CPU affinity binding
- Ratios affecting query planning heuristics (e.g., invert-to-forward scan ratio)
- Default jieba dictionary directory path for full-text search tokenization

Initialization is **idempotent** and guarded to only apply once to prevent conflicts during the lifetime of the process.

### 1.2 Key Classes and Data Structures

- `GlobalConfig` is a singleton class managing the global configuration state [src/include/zvec/db/config.h:35-36]().
- `GlobalConfig::ConfigData` is a POD struct holding all configurable fields [src/include/zvec/db/config.h:88-114]().
- Log configuration is represented by two subclasses:
  - `GlobalConfig::ConsoleLogConfig` [src/include/zvec/db/config.h:56-62]()
  - `GlobalConfig::FileLogConfig`, defining directory, basename, max file size, and overdue log cleanup retention [src/include/zvec/db/config.h:65-85]().

Sources:
- [src/include/zvec/db/config.h:35-114]()

### 1.3 Initialization Flow and Validation

The initialization is triggered in C++ or via Python bindings, calling the method:

```cpp
Status GlobalConfig::initialize(const ConfigData &config);
```
[src/include/zvec/db/config.h:117]()

This method validates the provided configuration (e.g., positive thread counts, memory limits greater than zero, valid ratio ranges) and sets the internal state. If initialization has already occurred, a specific status error is returned to indicate the process-wide singleton cannot be reinitialized [src/db/common/config.cc:120-125]().

Validation examples include:

- `memory_limit_bytes` must be > 0 and less than cgroup limits [src/db/common/config.cc:47-55]()
- `query_thread_count` and `optimize_thread_count` must be positive [src/db/common/config.cc:57-60](), [src/db/common/config.cc:83-86]()
- Ratios like `invert_to_forward_scan_ratio`, `brute_force_by_keys_ratio`, and `fts_brute_force_by_keys_ratio` must be in [0,1] inclusive [src/db/common/config.cc:63-80]()

Thread binding flags control whether query or optimize threads should have CPU affinity applied [src/include/zvec/db/config.h:97](), [src/include/zvec/db/config.h:107]().

The jieba dictionary directory can be set via configuration or overridden independently for tokenizer usage [src/include/zvec/db/config.h:111-112]().

Sources:
- [src/db/common/config.cc:46-152]()
- [src/include/zvec/db/config.h:97-117]()

### 1.4 Python Binding for Initialization

In the Python binding (`python_config.cc`), an exposed function `Initialize` receives a dictionary of configuration parameters and performs parsing, validation, and initialization with error checking [src/binding/python/model/common/python_config.cc:61-186](). Supported keys include `"memory_limit_mb"`, `"log_type"`, `"log_level"`, logging file parameters (directory, basename, file size, overdue days), `"query_threads"`, `"optimize_threads"`, and the scan/force ratios.

If no configuration is provided, initialization returns immediately with no effect [src/binding/python/model/common/python_config.cc:81-83]().

**Example Python usage:**

```python
import zvec

zvec.Initialize({
    "memory_limit_mb": 2048,
    "log_type": "file",
    "log_level": "info",
    "log_dir": "/var/log/zvec",
    "log_basename": "zvec.log",
    "query_threads": 8,
    "optimize_threads": 4,
    "invert_to_forward_scan_ratio": 0.85,
    "brute_force_by_keys_ratio": 0.1,
    "fts_brute_force_by_keys_ratio": 0.05,
})
```
[python/tests/detail/test_db_config.py:117-123]()

Sources:
- [src/binding/python/model/common/python_config.cc:60-186]()
- [python/tests/detail/test_db_config.py:117-123]()

### 1.5 GlobalConfig Accessors

After initialization, read-only methods provide access:

- `memory_limit_bytes()` [src/include/zvec/db/config.h:127]()
- `log_config()` (polymorphic to console or file config) [src/include/zvec/db/config.h:129-131]()
- `query_thread_count()`, `optimize_thread_count()` [src/include/zvec/db/config.h:169-171](), [src/include/zvec/db/config.h:194-196]()
- Thread binding flags: `query_thread_binding()`, `optimize_thread_binding()` [src/include/zvec/db/config.h:174-176](), [src/include/zvec/db/config.h:199-201]()
- Jieba tokenizer dict directory via `jieba_dict_dir()` [src/include/zvec/db/config.h:204-206]()
- Scan and brute force ratios (`invert_to_forward_scan_ratio()`, etc.) [src/include/zvec/db/config.h:179-192]()

Sources:
- [src/include/zvec/db/config.h:127-206]()

---

## 2. DiskAnn I/O Backend Introspection and Logging

### 2.1 Overview

A performance-sensitive subsystem in zvec is the DiskAnn index's asynchronous I/O backend abstraction for reading disk-resident vector data efficiently. To support cross-platform compatibility and optimal performance, zvec auto-selects an I/O backend on Linux/macOS/Windows, picking the best available async I/O mechanism, or falling back to synchronous `pread`.

### 2.2 I/O Backend Types

The configured or detected backend type is represented by the `ailego::IOBackendType` enum [src/include/zvec/ailego/io/io_backend.h:35-40](), which includes:

- `kPread` (value 0): Synchronous `pread()` fallback with no async I/O.
- `kLibAio` (value 1): Linux asynchronous I/O via `libaio`, runtime-loaded by `dlopen`.
- `kIoUring` (value 2): Linux `io_uring` async I/O via raw syscalls.
- `kWindowsOverlapped` (value 3): Windows overlapped I/O using unbuffered file handles and per-context I/O completion ports (IOCP).

These types have corresponding symbols exposed in the Python `zvec.typing` module [src/binding/python/typing/python_type.cc:145-164]().

Sources:
- [src/include/zvec/ailego/io/io_backend.h:35-40]()
- [src/binding/python/typing/python_type.cc:145-164]()

### 2.3 Backend Selection and Logging

The `IOBackend` singleton probes available backends lazily on first use (`available()` method) [src/ailego/io/io_backend_def.h:99-115](). On Linux, it favors `io_uring` if supported [src/ailego/io/io_backend_def.h:105](), or `libaio` if loadable and available [src/ailego/io/io_backend_def.h:106-108](), else falls back to `pread` [src/ailego/io/io_backend_def.h:101](). MacOS ARM64 uses `pread` synchronously. Windows always uses `WINDOWS_OVERLAPPED` [src/ailego/io/io_backend_def.h:103]().

The first time the DiskAnn index subsystem triggers I/O, it logs the selected backend exactly once per process, providing helpful warnings if falling back to synchronous `pread` and advising users how to enable async backends [src/ailego/io/io_backend_def.h:68-75]().

Sources:
- [src/ailego/io/io_backend_def.h:60-115]()

---

## 3. Jieba Dictionary Directory Configuration

For full-text search using the jieba tokenizer, zvec supports configuring the dictionary directory used for tokenization.

- The global default jieba dict dir can be set independently of full global initialization via:

```cpp
void GlobalConfig::set_default_jieba_dict_dir(const std::string &dir);
```
[src/include/zvec/db/config.h:124]()

- If a non-empty `jieba_dict_dir` is provided during initialization, it overrides the default [src/db/common/config.cc:134-138]().
- Per-field tokenizer config can override even this [src/db/index/column/fts_column/tokenizer/jieba_tokenizer.cc:36-40]().

This directory is exposed read-only via the accessor:

```cpp
std::string GlobalConfig::jieba_dict_dir() const;
```
[src/include/zvec/db/config.h:204]()

Sources:
- [src/db/common/config.cc:134-162]()
- [src/include/zvec/db/config.h:124-125]()
- [src/include/zvec/db/config.h:204-206]()

---

## 4. zvec.typing Python Module: Exposed Data Type Enums

### 4.1 Purpose

The `zvec.typing` submodule exposes a collection of enums that describe core Zvec data types, index types, distance metrics, quantization types, I/O backend types, and status codes for errors and operation success. These enums allow Python users to write strongly typed, self-describing code referring to Zvec internals.

### 4.2 Exposed Enum Classes

Within the C++ binding layer (`python_type.cc`), the following enums are registered under the Python `zvec.typing` module:

| Enum Name        | Description                                             |
|------------------|---------------------------------------------------------|
| `DataType`       | Supported data types (scalar, dense/sparse vectors, arrays). |
| `IndexType`      | Supported index types (e.g., HNSW, IVF, DISKANN, FTS).  |
| `MetricType`     | Distance metric types (COSINE, IP, L2).                  |
| `QuantizeType`   | Vector quantization types (FP16, INT8, INT4, RABITQ).    |
| `IOBackendType`  | Disk I/O backend types used in DiskAnn (PREAD, LIBAIO, IO_URING, WINDOWS_OVERLAPPED). |
| `StatusCode`     | Error/success status codes used in `Status` results.     |

**Example from `python_type.cc`:**

```cpp
py::enum_<DataType>(m, "DataType")
    .value("FLOAT", DataType::FLOAT)
    .value("VECTOR_FP32", DataType::VECTOR_FP32)
    // ...
    ;

py::enum_<IndexType>(m, "IndexType")
    .value("HNSW", IndexType::HNSW)
    .value("DISKANN", IndexType::DISKANN)
    // ...
    ;

py::enum_<ailego::IOBackendType>(m, "IOBackendType")
    .value("PREAD", ailego::IOBackendType::kPread)
    .value("LIBAIO", ailego::IOBackendType::kLibAio)
    .value("IO_URING", ailego::IOBackendType::kIoUring)
    .value("WINDOWS_OVERLAPPED", ailego::IOBackendType::kWindowsOverlapped)
    ;
```
[src/binding/python/typing/python_type.cc:31-164]()

The module also exposes the `Status` class wrapping operation result codes with human-readable descriptions and message accessors [src/binding/python/typing/python_type.cc:186-191]().

### 4.3 Python Typing Stubs

The `python/zvec/typing/__init__.pyi` file provides an interface stub listing these enums with documented members and usage examples, helping Python type checkers and developers [python/zvec/typing/__init__.pyi:1-179]().

### 4.4 Testing

Python tests (`test_typing.py`) verify that these enums correctly expose all members, that names and values are consistent, and provide coverage across all enums including I/O backend and status codes [python/tests/test_typing.py:34-185]().

Sources:
- [src/binding/python/typing/python_type.cc:31-191]()
- [python/tests/test_typing.py:34-185]()
- [python/zvec/typing/__init__.pyi:1-179]()

---

## 5. Relationships and Data Flow

### Global Initialization Data Flow

```mermaid
flowchart TD
    PythonInit["ZVecPyConfig::Initialize"] -->|parses kwargs| ConfigDict["py::dict config_dict"]
    ConfigDict -->|constructs| ConfigData["GlobalConfig::ConfigData"]
    ConfigData -->|validates via| Validate["GlobalConfig::validate"]
    Validate -->|success| GlobalInstance["GlobalConfig::Instance().initialize"]
    GlobalInstance --> LogInit["LogUtil::Init"]
    GlobalInstance --> ResourceInit["GlobalResource::Instance().initialize"]
```
Sources:
- [src/binding/python/model/common/python_config.cc:60-186]()
- [src/db/common/config.cc:46-152]()

### DiskAnn I/O Backend Probing Flow

```mermaid
flowchart TD
    DiskAnnRead["DiskAnn Read Operation"] --> IOBackendInstance["ailego::IOBackend::Instance()"]
    IOBackendInstance --> CallOnce["std::call_once(probe_once_)"]
    CallOnce --> CheckPlatform{"Platform Check"}
    CheckPlatform -->|Linux| CheckIoUring["io_uring_supported()"]
    CheckIoUring -->|Supported| SelectedIoUring["kIoUring"]
    CheckIoUring -->|Unsupported| CheckLibAio["LibAioLoader::Instance().load()"]
    CheckLibAio -->|Available| SelectedLibAio["kLibAio"]
    CheckLibAio -->|Unavailable| SelectedPread["kPread"]
    CheckPlatform -->|Windows| SelectedWin["kWindowsOverlapped"]
    CheckPlatform -->|macOS/Other| SelectedPread
```
Sources:
- [src/ailego/io/io_backend_def.h:99-115]()
- [src/include/zvec/ailego/io/io_backend.h:35-40]()

### Typing Module Exposure Flow

```mermaid
flowchart TD
    ImportTyping["import zvec.typing"] --> PyTypingInit["ZVecPyTyping::Initialize"]
    PyTypingInit --> BindDataTypes["bind_datatypes(m) -> DataType"]
    PyTypingInit --> BindIndexTypes["bind_index_types(m) -> IndexType"]
    PyTypingInit --> BindMetricTypes["bind_metric_types(m) -> MetricType"]
    PyTypingInit --> BindQuantizeTypes["bind_quantize_types(m) -> QuantizeType"]
    PyTypingInit --> BindIOBackend["bind_io_backend_types(m) -> IOBackendType"]
    PyTypingInit --> BindStatus["bind_status(m) -> Status, StatusCode"]
```
Sources:
- [src/binding/python/typing/python_type.cc:19-29]()
- [python/zvec/typing/__init__.pyi:1-17]().

---

## 6. Summary

This page documented the runtime configuration and typing subsystem of zvec, providing technical insight into:

- Global configuration management (`GlobalConfig`), including memory, logging, threads, and dictionary directories, guarded for single initialization.
- DiskAnn I/O backend detection and logging infrastructure supporting high performance asynchronous disk reads with backend fallback and diagnostics.
- The comprehensive Python `zvec.typing` module exposing enums for data types, index types, I/O backends, and status codes via pybind11 bindings.
- The associated data flow of configuration initialization and I/O backend usage to provide a robust and flexible runtime environment.

---

## 7. References to Source Files

- GlobalConfig and runtime config: [`src/include/zvec/db/config.h:35-213`]() [`src/db/common/config.cc:1-171`]()
- Python initialization binding: [`src/binding/python/model/common/python_config.cc:15-186`]()
- DiskAnn I/O backend enum and detection: [`src/include/zvec/ailego/io/io_backend.h:25-56`]() and [`src/ailego/io/io_backend_def.h:14-174`]()
- Python typing bindings: [`src/binding/python/typing/python_type.cc:15-191`]()
- Python typing stubs and test coverage: [`python/zvec/typing/__init__.pyi:1-214`]() and [`python/tests/test_typing.py:1-186`]()
- GlobalConfig unit tests illustrating config validation and initialization: [`tests/db/common/config_test.cc:1-169`]()

---

This completes the detailed technical documentation of the zvec runtime configuration and typing system.

---

# Page: Database Layer (zvec_db)

# Database Layer (zvec_db)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cmake/sdk-smoke/CMakeLists.txt](.github/cmake/sdk-smoke/CMakeLists.txt)
- [.github/cmake/sdk-smoke/smoke.c](.github/cmake/sdk-smoke/smoke.c)
- [src/db/CMakeLists.txt](src/db/CMakeLists.txt)
- [src/db/collection.cc](src/db/collection.cc)
- [src/db/index/CMakeLists.txt](src/db/index/CMakeLists.txt)
- [src/db/index/column/fts_column/tokenizer/token_filter.h](src/db/index/column/fts_column/tokenizer/token_filter.h)
- [src/db/index/common/delete_store.h](src/db/index/common/delete_store.h)
- [src/db/index/segment/segment.cc](src/db/index/segment/segment.cc)
- [src/db/index/segment/segment.h](src/db/index/segment/segment.h)
- [src/db/index/storage/memory_forward_store.cc](src/db/index/storage/memory_forward_store.cc)
- [src/db/index/storage/memory_forward_store.h](src/db/index/storage/memory_forward_store.h)
- [src/db/sqlengine/planner/doc_filter.cc](src/db/sqlengine/planner/doc_filter.cc)
- [tests/db/collection_test.cc](tests/db/collection_test.cc)
- [tests/db/concurrent_read_test.cc](tests/db/concurrent_read_test.cc)
- [tests/db/index/storage/mem_store_test.cc](tests/db/index/storage/mem_store_test.cc)
- [tests/db/sqlengine/mock_segment.h](tests/db/sqlengine/mock_segment.h)
- [thirdparty/CMakeLists.txt](thirdparty/CMakeLists.txt)

</details>



The `zvec_db` layer forms the core C++ database engine of the zvec project. It orchestrates collections, document ingestion, segment and column management, indexing, and query execution to provide durable, efficient, and high-performance vector and scalar data storage. This layer ensures durability through Write-Ahead Logging (WAL), coordinated metadata management, and persistent segment storage, and exposes a rich query interface powered by a SQL-like engine.

## Architecture Overview

### High-Level Components

- **Collections** represent logical containers of documents and manage segment lifecycles, schema, and concurrency.
- **Segments** are immutable data partitions plus a writable segment for ongoing ingestion, each encapsulating indexing and storage complexities.
- The **SQL Engine (SQLEngine)** parses, plans, and executes vector, inverted, forward, and hybrid queries across segments.
- **Storage and Persistence** include WAL files, RocksDB metadata, and various forward storage implementations for fast access and crash recovery.

### Conceptual to Code Entity Mapping

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Collection["Collection"]
    Segment["Segment"]
    SQLEngine["SQL Engine"]
    WAL["Write-Ahead Log (WAL)"]
    VersionMgr["VersionManager (Metadata)"]
    Schema["Schema & IndexParams"]
    QueryPlanner["QueryPlanner and Analyzer"]
  end

  subgraph "CodeEntitySpace"
    CollectionImpl["CollectionImpl (src/db/collection.cc)"]
    SegmentImpl["SegmentImpl (src/db/index/segment/segment.cc)"]
    SQLEngineImpl["SQLEngineImpl (src/db/sqlengine/sqlengine.h)"]
    WalFile["WalFile (src/db/index/storage/wal/wal_file.h)"]
    VersionManagerImpl["VersionManager (src/db/index/common/version_manager.h)"]
    FieldSchemaImpl["FieldSchema (src/db/schema.h)"]
    QueryAnalyzer["QueryAnalyzer (src/db/sqlengine/analyzer/query_analyzer.cc)"]
  end

  Collection -->|"Manages lifecycle of"| Segment
  Collection -->|"Delegates queries to"| SQLEngine
  Segment -->|"Handles durability with"| WAL
  Segment -->|"Uses"| VersionMgr
  Collection -->|"Validated against"| Schema
  SQLEngine -->|"Uses"| QueryPlanner
  QueryPlanner -->|"Powered by"| QueryAnalyzer

  CollectionImpl -.-> Collection
  SegmentImpl -.-> Segment
  SQLEngineImpl -.-> SQLEngine
  WalFile -.-> WAL
  VersionManagerImpl -.-> VersionMgr
  FieldSchemaImpl -.-> Schema
```

**Sources:** [src/db/collection.cc:70-80](), [src/db/index/segment/segment.cc:80-130](), [src/db/sqlengine/sqlengine.h:30-40](), [src/db/sqlengine/planner/doc_filter.cc:22-34](), [src/db/index/common/version_manager.h:20-30](), [src/db/schema.h:30-40]().

---

## Key Components

### Collection Management (`CollectionImpl`)

`CollectionImpl` is the primary API surface for managing the lifecycle of a collection and its underlying segments.

- **Lifecycle:** Create, open, close, flush, destroy, and recover collections while managing concurrency via shared mutexes to synchronize schema and query operations [src/db/collection.cc:71-180]().
- **Data Mutations:** Insert, upsert, update, and delete documents by forwarding changes to writable segments and coordinating with WAL for durable logging [src/db/collection.cc:120-200]().
- **Schema and Index Control:** Supports DDL operations like add, drop, and alter columns, as well as creating and dropping indexes, with atomic version updates coordinated through a `VersionManager` [src/db/collection.cc:100-130]().
- **Query Interfaces:** Facilitates search queries, multi-queries, and group-by queries directing execution to the SQL engine or segments as appropriate.

**Sources:** [src/db/collection.cc:71-180](), [src/db/collection.cc:120-200](), [src/db/collection.cc:100-130]().

---

### Segment Architecture (`SegmentImpl`)

Segments partition data and indexing for scalable storage and querying.

- **Durability & WAL Integration:** Incoming document changes are appended to WAL files ensuring crash consistency, then applied to various indexes [src/db/index/segment/segment.cc:137-150]().
- **Indexing:** Manages vector indexes (`VectorColumnIndexer`), quantized vector indexes, inverted indexes, and full-text search (FTS) indexes, exposing accessors and index management APIs [src/db/index/segment/segment.cc:152-175]().
- **Forward Storage:** Stores raw document fields using multiple backends (memory, mmap, buffer pool) optimized for differing performance and memory scenarios [src/db/index/segment/segment.cc:55-60]().
- **Batch Access:** Implements Apache Arrow `RecordBatchReader` based scanning and batch fetching that enables efficient columnar data retrieval for queries [src/db/index/segment/segment.h:160-170]().

For details, see [Segment Architecture](#3.1).

**Sources:** [src/db/index/segment/segment.cc:137-150](), [src/db/index/segment/segment.cc:152-175](), [src/db/index/segment/segment.cc:55-60](), [src/db/index/segment/segment.h:160-170]().

---

### SQL Engine and Query Planning

The SQL engine acts as the coordinator across all segments for executing queries.

- **Parsing and Analysis:** `QueryAnalyzer` constructs query ASTs, validates filters, rewrites, and optimizes logical query plans against the collection schema [src/db/sqlengine/planner/doc_filter.cc:22-34]().
- **Plan Generation:** Converts ASTs into execution graphs via Apache Arrow Acero, enabling vector, inverted, and forward index scans [src/db/sqlengine/planner/doc_filter.cc:37-49]().
- **Execution:** Dispatches plans across segments, merges and ranks results for client consumption [src/db/sqlengine/planner/doc_filter.cc:73-86]().

For details, see [SQL Engine and Query Planning](#3.2).

**Sources:** [src/db/sqlengine/planner/doc_filter.cc:22-34](), [src/db/sqlengine/planner/doc_filter.cc:37-49](), [src/db/sqlengine/planner/doc_filter.cc:73-86]().

---

### Storage and Persistence

Data durability and metadata consistency are critical for reliable operation.

- **WAL Logging:** Encapsulates the durable log where all writes are appended prior to indexing, enabling replay on crash recovery.
- **Version Management:** The `VersionManager` tracks schema versions, segment changes, and atomic updates using RocksDB to maintain metadata durability [src/db/index/common/version_manager.h:20-45]().
- **Forward Stores:** Multiple implementations store raw document columns efficiently:
  - `MemForwardStore` for in-memory [src/db/index/storage/memory_forward_store.h:35-48](),
  - `MmapForwardStore` for memory-mapped file access,
  - `BufferPoolForwardStore` leveraging buffer pools for high-throughput I/O [src/db/index/segment/segment.cc:55-60]().

For details, see [Storage and Persistence](#3.3).

**Sources:** [src/db/index/common/version_manager.h:20-45](), [src/db/index/storage/memory_forward_store.h:35-48](), [src/db/index/segment/segment.cc:55-60]().

---

## Data Flow Lifecycle: Document Ingestion and Query Execution

### Document Ingestion Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Collection as "CollectionImpl"
    participant Segment as "SegmentImpl"
    participant WAL as "WalFile"
    participant ForwardStore as "ForwardStore"

    App->>Collection: "insert(docs)"
    Collection->>Collection: "write_impl(docs, INSERT)"
    Collection->>Segment: "Insert(doc)"
    Segment->>WAL: "Append WAL entry (durable log)"
    WAL->>WAL: "Flush to disk"
    Segment->>ForwardStore: "Store document fields"
    Segment-->>Collection: "Confirmation status"
    Collection-->>App: "WriteResults (success/failure)"
```
**Sources:** [src/db/collection.cc:197-197](), [src/db/collection.cc:119-120](), [src/db/index/segment/segment.cc:141-141](), [src/db/index/storage/memory_forward_store.cc:127-155]()

### Query Execution Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant SQLEngine as "SQLEngineImpl"
    participant QueryPlanner as "QueryPlanner"
    participant Segment as "SegmentImpl"
    participant Index as "Vector/Inverted Indexers"

    Client->>SQLEngine: "Execute query"
    SQLEngine->>QueryPlanner: "Build Execution Plan"
    QueryPlanner->>Segment: "Dispatch plan (scan indexes)"
    Segment->>Index: "Vector/Inverted/FTS Scan"
    Index-->>Segment: "Partial results"
    Segment-->>SQLEngine: "Merged segment results"
    SQLEngine-->>Client: "Final sorted/ranked documents"
```
**Sources:** [src/db/sqlengine/planner/doc_filter.cc:22-34](), [src/db/sqlengine/planner/doc_filter.cc:37-49](), [src/db/sqlengine/planner/doc_filter.cc:73-86](), [tests/db/sqlengine/mock_segment.h:88-99]()

---

## Technical Summary

| Component | Description |
|---|---|
| Collection (C++) | Lifecycle manager for segments, schema, DDL/DML, concurrency control |
| Segment (C++) | Storage unit managing WAL replay, indexing, forward stores, batch scan |
| Vector Column Indexer | Manages vector and quantized vector indexes using Proxima and others |
| WAL Files | Write-Ahead Log for crash-safe persistent write buffering |
| Version Manager | RocksDB-backed metadata/version control for atomic consistency |
| Forward Store Types | In-memory, mmap, buffer-pool abstractions for raw document field storage |
| SQL Engine | Query parser, analyzer, planner, and executor based on Apache Arrow |
| Apache Arrow | Columnar data format and execution engine (Acero) for query processing |

**Sources:** [src/db/CMakeLists.txt:36-56]()

---

## Child Pages for Detailed Exploration

- [Segment Architecture](#3.1) — Explores `SegmentImpl` internals: WAL logging, IDMap and DeleteStore coordination, forward stores, column merging readers, crash recovery via WAL replay, and Arrow-based data fetch.
- [SQL Engine and Query Planning](#3.2) — Covers the `SQLEngine` interface, parsing and analysis pipeline (`QueryInfo`, `QueryNode` AST), query optimization, and Arrow Acero execution graph generation for vector, inverted, and forward scans.
- [Storage and Persistence](#3.3) — Focuses on RocksDB metadata and scalar storage, mmap and buffer pool forward stores, Arrow columnar batch layouts, manifest codecs, `VersionManager` atomic updates, WAL files, and on-disk block layout.
- [Full-Text Search Subsystem](#3.4) — Details the FTS column indexer, BM25 scorer, tokenizers, posting iterators, RocksDB reducers, and hybrid FTS plus vector query flows.
- [Column Indexers (Vector, Inverted, Scalar)](#3.5) — Discusses per-column indexers, including vector, inverted, and scalar index engines, dispatch mechanisms, and their integration with core indexing infrastructure.

**Sources:**  
- [src/db/collection.cc:71-200]()  
- [src/db/index/segment/segment.cc:80-180]()  
- [src/db/index/segment/segment_helper.cc:50-165]()  
- [src/db/index/segment/segment.h:44-170]()  
- [src/db/index/column/vector_column/vector_column_indexer.h:37-130]()  
- [src/db/index/storage/wal/wal_file.h:20-60]()  
- [src/db/index/common/version_manager.h:20-45]()
- [src/db/index/common/delete_store.h:28-153]()
- [src/db/index/storage/memory_forward_store.h:35-48]()
- [src/db/sqlengine/planner/doc_filter.cc:22-34]()
- [src/db/CMakeLists.txt:36-56]()

---

# Page: Segment Architecture

# Segment Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/zvec/tool/util.py](python/zvec/tool/util.py)
- [src/core/mixed_reducer/mixed_streamer_reducer.cc](src/core/mixed_reducer/mixed_streamer_reducer.cc)
- [src/db/index/column/vector_column/combined_vector_column_indexer.cc](src/db/index/column/vector_column/combined_vector_column_indexer.cc)
- [src/db/index/column/vector_column/combined_vector_column_indexer.h](src/db/index/column/vector_column/combined_vector_column_indexer.h)
- [src/db/index/column/vector_column/vector_column_indexer.h](src/db/index/column/vector_column/vector_column_indexer.h)
- [src/db/index/segment/column_merging_reader.cc](src/db/index/segment/column_merging_reader.cc)
- [src/db/index/segment/column_merging_reader.h](src/db/index/segment/column_merging_reader.h)
- [src/db/index/segment/segment_helper.cc](src/db/index/segment/segment_helper.cc)
- [src/db/index/segment/segment_helper.h](src/db/index/segment/segment_helper.h)
- [src/db/index/segment/segment_manager.cc](src/db/index/segment/segment_manager.cc)
- [src/db/index/segment/segment_manager.h](src/db/index/segment/segment_manager.h)
- [src/include/zvec/db/type.h](src/include/zvec/db/type.h)
- [tests/db/index/segment/add_column_batch_boundaries_test.cc](tests/db/index/segment/add_column_batch_boundaries_test.cc)
- [tests/db/index/segment/column_merging_reader_test.cc](tests/db/index/segment/column_merging_reader_test.cc)
- [tests/db/index/segment/segment_helper_test.cc](tests/db/index/segment/segment_helper_test.cc)
- [tests/db/index/segment/segment_row_id_test.cc](tests/db/index/segment/segment_row_id_test.cc)
- [tests/db/index/segment/segment_test.cc](tests/db/index/segment/segment_test.cc)
- [tests/db/index/segment/segment_test_fixture.h](tests/db/index/segment/segment_test_fixture.h)
- [tests/db/sqlengine/recall_base.h](tests/db/sqlengine/recall_base.h)

</details>



## Purpose and Scope
This page details the internal architecture and implementation of segments within the `zvec` database engine (`zvec_db`). A **Segment** represents the fundamental unit of horizontal data partitioning and persistence inside a collection. It encapsulates raw document fields (the forward store), vector indices, scalar indexes, and full-text search indexes. The primary concrete class governing this lifecycle is `SegmentImpl` (alongside supporting classes like `SegmentManager`, `SegmentHelper`, `ColumnMergingReader`, and `CombinedVectorColumnIndexer`), handling data ingestion, WAL durability, crash recovery, compaction, and Apache Arrow-based fetch and scan paths.

---

## 1. Segment Lifecycle & Ingestion Infrastructure

### 1.1 Write-Ahead Logging (WAL), IDMap, and DeleteStore
To achieve durability and transactional write semantics, all modifications (`Insert`, `Update`, `Upsert`, `Delete`) applied to a segment are recorded in a Write-Ahead Log (WAL) before updating in-memory data structures.
- **WAL (`WalFile`)**: Managed under `src/db/index/storage/wal/wal_file.h`, WAL records are appended synchronously per segment write.
- **IDMap (`IDMap`)**: Defined in `src/db/index/common/id_map.h`, `IDMap` provides bi-directional mapping between external primary keys (`PK`) and internal dense surrogate IDs (`LocalRowID`) [tests/db/index/segment/segment_test.cc:35]().
- **DeleteStore (`DeleteStore`)**: Located in `src/db/index/common/delete_store.h`, logical deletes are tracked via an in-memory and persistent bitmap of deleted `LocalRowID`s, avoiding immediate physical removal during scans [tests/db/index/segment/segment_test.cc:34]().

### 1.2 SegmentManager Coordination
Active segments within a collection are coordinated by `SegmentManager` (`src/db/index/segment/segment_manager.cc`). It provides thread-safe access (using `std::shared_mutex`) to segment instances, maintaining them sorted by `min_doc_id` for consistent querying and compaction [src/db/index/segment/segment_manager.cc:31-74](). It also handles parallel schema evolution tasks like `add_column`, `alter_column`, and `drop_column` across all managed segments [src/db/index/segment/segment_manager.cc:93-182]().

```mermaid
graph TD
    SegmentManager["SegmentManager\n(src/db/index/segment/segment_manager.cc)"] -->|Manages| SegmentImpl["SegmentImpl\n(src/db/index/segment/segment.cc)"]
    SegmentImpl -->|Logs writes to| WalFile["WalFile\n(src/db/index/storage/wal/wal_file.h)"]
    SegmentImpl -->|Resolves keys via| IDMap["IDMap\n(src/db/index/common/id_map.h)"]
    SegmentImpl -->|Tracks deletes via| DeleteStore["DeleteStore\n(src/db/index/common/delete_store.h)"]
```

Sources:  
[src/db/index/segment/segment_manager.cc:26-91](),  
[src/db/index/storage/wal/wal_file.h:1-20](),  
[src/db/index/common/id_map.h:1-20](),  
[src/db/index/common/delete_store.h:1-15]()

---

## 2. Forward Stores, Column Merging Reader, and Persistence

### 2.1 Forward Store Layers
Raw document columns are maintained in forward stores, which switch representation depending on lifecycle state:
- **MemForwardStore**: In-memory buffer accumulating Arrow record batches during active writes [src/db/index/storage/memory_forward_store.cc:35-45]().
- **MmapForwardStore**: Memory-mapped reader over persisted Arrow/Parquet data blocks [src/db/index/storage/mmap_forward_store.cc:30-64]().
- **BufferPoolForwardStore**: Combines memory mapping with block caching and eviction queues (`ailego::BlockEvictionQueue`) for low-footprint random access.

### 2.2 Column Merging Reader
To scan multiple columnar streams into a unified Arrow `RecordBatch` stream, `SegmentImpl` utilizes `ColumnMergingReader` (`src/db/index/segment/column_merging_reader.cc`). It aligns multiple underlying `arrow::ipc::RecordBatchReader` streams, handles batch offsets, validates row counts, and projects columns according to a target schema [src/db/index/segment/column_merging_reader.cc:35-148]().

### 2.3 SegmentHelper Background Tasks
Heavy background tasks such as segment compaction, vector index building, scalar indexing, and full-text search (FTS) index creation are dispatched through `SegmentHelper` (`src/db/index/segment/segment_helper.cc`). `SegmentHelper::Execute()` dispatches tasks encapsulated in `SegmentTask` variants (`CompactTask`, `CreateVectorIndexTask`, `CreateFtsIndexTask`, etc.) [src/db/index/segment/segment_helper.cc:51-83]().

```mermaid
graph TD
    SegmentHelper["SegmentHelper\n(src/db/index/segment/segment_helper.cc)"] -->|Executes| SegmentTask["SegmentTask\n(src/db/index/segment/segment_helper.h)"]
    SegmentTask -->|CompactTask| ReduceScalar["ReduceScalar / ReduceVectorIndex\n(src/db/index/segment/segment_helper.cc)"]
    SegmentTask -->|CreateVectorIndexTask| VectorColumnIndexer["VectorColumnIndexer\n(src/db/index/column/vector_column/vector_column_indexer.h)"]
    SegmentTask -->|CreateFtsIndexTask| FtsIndexer["FtsIndexer\n(src/db/index/column/fts_column/fts_column_indexer.h)"]
    SegmentImpl["SegmentImpl\n(src/db/index/segment/segment.cc)"] -->|Scans via| ColumnMergingReader["ColumnMergingReader\n(src/db/index/segment/column_merging_reader.cc)"]
```

Sources:  
[src/db/index/segment/segment_helper.cc:51-160](),  
[src/db/index/segment/segment_helper.h:46-173](),  
[src/db/index/segment/column_merging_reader.cc:35-148](),  
[src/db/index/storage/memory_forward_store.cc:35-45]()

---

## 3. Crash Recovery via WAL Replay

Crash recovery ensures that unflushed segments or collections are successfully restored to their last consistent state upon restart:
1. **WAL Detection**: During collection initialization (`CollectionImpl::recovery`), the engine scans segment directories for active WAL files [src/db/collection.cc:173]().
2. **Replay Execution**: WAL records are sequentially read and replayed against `SegmentImpl` state, repopulating `IDMap`, `DeleteStore`, and forward storage entries.
3. **Consistency Verification**: Version metadata is validated via `VersionManager` prior to accepting incoming client queries.

```mermaid
sequenceDiagram
    participant Startup as "CollectionImpl::Open\n(src/db/collection.cc)"
    participant Recovery as "CollectionImpl::recovery\n(src/db/collection.cc)"
    participant WalFile as "WalFile\n(src/db/index/storage/wal/wal_file.h)"
    participant SegmentImpl as "SegmentImpl\n(src/db/index/segment/segment.cc)"

    Startup->>Recovery: Trigger recovery check on segments
    Recovery->>WalFile: Locate & parse unflushed WAL files
    loop Replay Record
        WalFile->>SegmentImpl: Replay Insert / Update / Delete
    end
    Recovery-->>Startup: Recovery complete, ready for queries
```

Sources:  
[src/db/collection.cc:173](),  
[src/db/index/storage/wal/wal_file.h:1-20]()

---

## 4. Arrow Fetch Path and Combined Vector Indexers

### 4.1 Arrow Fetch and Scan API
`SegmentImpl` exposes zero-copy Apache Arrow interfaces for retrieving document data:
- **`SegmentImpl::Fetch(uint64_t g_doc_id)`**: Single-document fetch returning a `Doc::Ptr` [tests/db/index/segment/segment_test.cc:186]().
- **`SegmentImpl::fetch(...)`**: Batch fetch returning an `arrow::Table` for a specified list of columns and local row IDs [tests/db/index/segment/segment_test.cc:81-86]().
- **`SegmentImpl::scan(...)`**: Streaming scan returning an `arrow::ipc::RecordBatchReader` [tests/db/index/segment/segment_test.cc:63-64]().

### 4.2 CombinedVectorColumnIndexer
When queries span multiple blocks or vector index partitions within a segment, `CombinedVectorColumnIndexer` (`src/db/index/column/vector_column/combined_vector_column_indexer.h`) orchestrates parallel searches across constituent indexers (`VectorColumnIndexer`). It applies `BlockOffsetFilter` to translate block-local IDs to segment-level IDs, accumulates results via `VectorResultAccumulator` or `GroupResultAccumulator`, and merges scores according to the configured `MetricType` [src/db/index/column/vector_column/combined_vector_column_indexer.cc:24-170]().

```mermaid
sequenceDiagram
    participant QueryExec as "QueryExecutor / SQLEngine"
    participant SegmentImpl as "SegmentImpl\n(src/db/index/segment/segment.cc)"
    participant CombinedIndexer as "CombinedVectorColumnIndexer\n(src/db/index/column/vector_column/combined_vector_column_indexer.h)"
    participant VectorIndexer as "VectorColumnIndexer\n(src/db/index/column/vector_column/vector_column_indexer.h)"

    QueryExec->>SegmentImpl: Search vector column
    SegmentImpl->>CombinedIndexer: Search(vector_data, query_params)
    loop Across Blocks / Partitions
        CombinedIndexer->>VectorIndexer: Search block index
        VectorIndexer-->>CombinedIndexer: Return IndexResults
    end
    CombinedIndexer->>CombinedIndexer: Accumulate, sort & filter by metric_type
    CombinedIndexer-->>SegmentImpl: Return consolidated VectorIndexResults
```

Sources:  
[src/db/index/column/vector_column/combined_vector_column_indexer.h:24-81](),  
[src/db/index/column/vector_column/combined_vector_column_indexer.cc:24-185](),  
[tests/db/index/segment/segment_test.cc:63-86]()

---

# Page: SQL Engine and Query Planning

# SQL Engine and Query Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/db/index/column/inverted_column/inverted_column_indexer.h](src/db/index/column/inverted_column/inverted_column_indexer.h)
- [src/db/index/column/inverted_column/inverted_column_indexer_search.cc](src/db/index/column/inverted_column/inverted_column_indexer_search.cc)
- [src/db/sqlengine/analyzer/query_analyzer.cc](src/db/sqlengine/analyzer/query_analyzer.cc)
- [src/db/sqlengine/analyzer/query_info.h](src/db/sqlengine/analyzer/query_info.h)
- [src/db/sqlengine/analyzer/query_node.h](src/db/sqlengine/analyzer/query_node.h)
- [src/db/sqlengine/analyzer/simple_rewriter.cc](src/db/sqlengine/analyzer/simple_rewriter.cc)
- [src/db/sqlengine/parser/node.h](src/db/sqlengine/parser/node.h)
- [src/db/sqlengine/parser/sql_info_helper.cc](src/db/sqlengine/parser/sql_info_helper.cc)
- [src/db/sqlengine/parser/sql_info_helper.h](src/db/sqlengine/parser/sql_info_helper.h)
- [src/db/sqlengine/parser/zvec_sql_parser.cc](src/db/sqlengine/parser/zvec_sql_parser.cc)
- [src/db/sqlengine/planner/query_planner.cc](src/db/sqlengine/planner/query_planner.cc)
- [src/db/sqlengine/sqlengine.h](src/db/sqlengine/sqlengine.h)
- [src/db/sqlengine/sqlengine_impl.cc](src/db/sqlengine/sqlengine_impl.cc)
- [src/db/sqlengine/sqlengine_impl.h](src/db/sqlengine/sqlengine_impl.h)
- [tests/db/index/column/inverted_column/inverted_column_indexer_empty_array_test.cc](tests/db/index/column/inverted_column/inverted_column_indexer_empty_array_test.cc)
- [tests/db/index/column/inverted_column/inverted_column_indexer_string_test.cc](tests/db/index/column/inverted_column/inverted_column_indexer_string_test.cc)
- [tests/db/sqlengine/like_test.cc](tests/db/sqlengine/like_test.cc)
- [tests/db/sqlengine/optimizer_test.cc](tests/db/sqlengine/optimizer_test.cc)
- [tests/db/sqlengine/query_info_test.cc](tests/db/sqlengine/query_info_test.cc)
- [tests/db/sqlengine/simple_rewriter_test.cc](tests/db/sqlengine/simple_rewriter_test.cc)

</details>



The SQL Engine and Query Planning subsystem is the critical layer in `zvec` that transforms high-level, user-facing vector and hybrid scalar queries into executable physical plans. It manages the semantic understanding, optimization, and execution plan generation stages, exploiting Apache Arrow Acero for efficient columnar data processing, concurrency, and hardware-accelerated execution. This section explains the detailed implementation, data flow, key classes, and functions involved in the interface and pipeline from parsing and analyzing the query, through rewriting and planning, to executing using different scan strategies optimized for vector and scalar index types.

---

## SQLEngine Interface

The entry point for query processing is the `SQLEngine` abstract interface, fully implemented by `SQLEngineImpl`. This class orchestrates the end-to-end lifecycle of queries:

- Build and analyze an internal representation `QueryInfo` from the user's `SearchQuery`
- Optimize and rewrite filter expressions
- Create a query plan using the `QueryPlanner` to generate an Arrow Acero execution graph
- Run the plan across segments and materialize results back to host memory

### Key Public Methods

```cpp
class SQLEngineImpl : public SQLEngine {
public:
  SQLEngineImpl(zvec::Profiler::Ptr profiler);

  Result<QueryInfo::Ptr> build_query_info(CollectionSchema::Ptr collection,
                                          const SearchQuery &request,
                                          std::shared_ptr<GroupBy> group_by);

  Result<std::unique_ptr<arrow::RecordBatchReader>> search_by_query_info(
      CollectionSchema::Ptr collection,
      const std::vector<Segment::Ptr> &segments,
      std::vector<sqlengine::QueryInfo::Ptr> *query_infos);

  // Single query execution producing document pointers
  Result<DocPtrList> execute(
      CollectionSchema::Ptr collection, SearchQuery query,
      const std::vector<Segment::Ptr> &segments) override;

  // Group-by query execution producing grouped results
  Result<GroupResults> execute_group_by(
      CollectionSchema::Ptr collection,
      const GroupByVectorQuery &group_by_query,
      const std::vector<Segment::Ptr> &segments) override;

  const std::string &execution_time_info();

private:
  Result<DocPtrList> fill_result(
      const std::vector<FieldAndSchema> &output_fields,
      arrow::RecordBatchReader *reader);

  Result<GroupResults> fill_group_by_result(const QueryInfo &query_info,
                                            arrow::RecordBatchReader *reader);

  Result<FtsCondInfo::Ptr> parse_fts_query(
      CollectionSchema::Ptr collection, const std::string &field_name,
      const FtsClause &fts, const QueryParams::Ptr &query_params);

  zvec::Profiler::Ptr profiler_;
  std::string execution_time_info_;
};
```
Sources: [src/db/sqlengine/sqlengine_impl.h:33-81]()

### Global Initialization

The SQL Engine requires a one-time initialization of the Apache Arrow compute environment and registration of custom operations before processing any query:

```cpp
void global_init() {
  static std::once_flag once;
  std::call_once(once, []() {
    auto status = arrow::compute::Initialize();
    if (!status.ok()) {
      LOG_ERROR("arrow compute init failed: [%s]", status.ToString().c_str());
      abort();
    }
    status = OpRegister::register_ops();
    if (!status.ok()) {
      LOG_ERROR("arrow compute register op failed: [%s]",
                status.ToString().c_str());
      abort();
    }
  });
}
```
This ensures Arrow’s kernels and extensions such as vector indexing ops are ready for query execution.
Sources: [src/db/sqlengine/sqlengine_impl.cc:36-52]()

### Execution Flow Overview

When `SQLEngineImpl::execute()` is called with a `SearchQuery` and target segments, the following occurs:

1. **Build initial `QueryInfo`** from the collection, query, and optional grouping information. [src/db/sqlengine/sqlengine_impl.cc:68-75]()
2. **Filter unsatisfiability check**: If the filter predicates are unsatisfiable, return an early empty result. [src/db/sqlengine/sqlengine_impl.cc:68-75]()
3. **Build per-segment `QueryInfo` copies** to allow each segment optimizer to work independently. [src/db/sqlengine/sqlengine_impl.cc:83-92]()
4. **Invoke the Query Planner and execute** by calling `search_by_query_info()`, which generates Arrow Acero plans. [src/db/sqlengine/sqlengine_impl.cc:93-97]()
5. **Fill the results:** Transform the streamed Arrow record batches into `DocPtrList` or grouped result formats. [src/db/sqlengine/sqlengine_impl.cc:98-99]()

Title: SQLEngine Execution Flow
```mermaid
flowchart TD
  UQ["User SearchQuery, CollectionSchema, Segments"]
  BQI["SQLEngineImpl::build_query_info()"]
  UNSAT{"Is filter unsatisfiable?"}
  EMPTY["Return empty result"]
  QPLAN["SQLEngineImpl::search_by_query_info()"]
  MATERIALIZE["fill_result() or fill_group_by_result()"]
  RESULTS["Final Document List or GroupResults"]

  UQ --> BQI
  BQI --> UNSAT
  UNSAT -- Yes --> EMPTY
  UNSAT -- No --> QPLAN
  QPLAN --> MATERIALIZE
  MATERIALIZE --> RESULTS
```
This modular pipeline separates query construction, optimization, execution, and result handling tightly.

Sources: [src/db/sqlengine/sqlengine_impl.cc:36-161](), [src/db/sqlengine/sqlengine_impl.h:33-81]()

---

## Query Parsing and Analyzer Pipeline

`zvec` uses a layered pipeline that starts from parsing the user's search query and scalar filter strings into structured internal representations, validates them, and produces a unified query object used by the planner.

### SQLInfo and AST Node Construction (`SQLInfoHelper`)

The first step combines a vector clause with an optional scalar filter into an AST:

- The vector condition is represented by a `VectorMatrixNode` containing dense/sparse vector data and query parameters. [src/db/sqlengine/parser/sql_info_helper.cc:29-39]()
- The scalar filter string is parsed separately into a filter AST. [src/db/sqlengine/parser/zvec_sql_parser.cc:188-194]()
- These expressions are combined into an AND condition if both exist. [src/db/sqlengine/parser/sql_info_helper.cc:84-92]()
- The `SelectInfo` holds output field selections and the top-level combined filter. [src/db/sqlengine/parser/sql_info_helper.cc:94-96]()

`SQLInfoHelper::BuildSQLInfoFromSearchQuery()` executes this merging, producing SQLInfo that forms the input to the analyzer. [src/db/sqlengine/parser/sql_info_helper.cc:68-115]()

### QueryNode Abstract Syntax Tree (AST)

The `QueryNode` class hierarchy forms the core of the logical filtering AST:

- It supports logical (`Q_AND`, `Q_OR`), relational (`Q_EQ`, `Q_IN`, `Q_LT`), and functional nodes (`Q_FUNCTION_CALL`). [src/db/sqlengine/analyzer/query_node.h:28-44]()
- Nodes can represent constants, identifiers, vectors, and lists. [src/db/sqlengine/analyzer/query_node.h:45-53]()
- `QueryVectorMatrixNode` wraps vector data. [src/db/sqlengine/analyzer/query_node.h:196-227]()
- Supports predicate result flags for rewrite optimization. [src/db/sqlengine/analyzer/query_node.h:176-181]()

The enum `QueryNodeOp` defines operators reflecting SQL-like semantics. [src/db/sqlengine/analyzer/query_node.h:26-56]()

### QueryAnalyzer: Semantic Validation and QueryInfo Object

`QueryAnalyzer::analyze()` consumes the `SQLInfo` AST and the collection schema to create a fully-fledged `QueryInfo` object that encapsulates:

- Vector condition info (`QueryVectorCondInfo`): vector field schema, dimension, metrics, query vector data (dense/sparse), and index params. [src/db/sqlengine/analyzer/query_info.h:46-128]()
- Scalar filter condition trees split between:
  - `filter_cond_` for forward scans [src/db/sqlengine/analyzer/query_info.h:151-157]()
  - `invert_cond_` for inverted index scans [src/db/sqlengine/analyzer/query_info.h:143-149]()
- Additional filter conditions for post filtering after ANN candidate retrieval. [src/db/sqlengine/analyzer/query_analyzer.cc:130-138]()
- Select item schema pointers for output field metadata. [src/db/sqlengine/analyzer/query_info.h:199-214]()
- Ensures that all referenced fields exist and meet semantic criteria. [src/db/sqlengine/analyzer/query_analyzer.cc:80-93]()
- Detects and rejects unsupported queries (too many filters, invalid data types, or unsupported constructs). [src/db/sqlengine/analyzer/query_analyzer.cc:110-114]()

### QueryInfo Structure Sample

```cpp
class QueryInfo {
public:
  using Ptr = std::shared_ptr<QueryInfo>;

  void set_search_cond(QueryNode::Ptr value) {
    search_cond_ = std::move(value);
  }
  QueryNode::Ptr search_cond() const {
    return search_cond_;
  }

  void set_invert_cond(QueryNode::Ptr value) {
    invert_cond_ = std::move(value);
  }
  QueryNode::Ptr invert_cond() const {
    return invert_cond_;
  }

  void set_filter_cond(QueryNode::Ptr value) {
    filter_cond_ = std::move(value);
  }
  QueryNode::Ptr filter_cond() const {
    return filter_cond_;
  }

  void set_vector_cond_info(QueryVectorCondInfo::Ptr value) {
    vector_cond_info_ = std::move(value);
  }
  const QueryVectorCondInfo::Ptr &vector_cond_info() const {
    return vector_cond_info_;
  }

  void set_query_topn(uint32_t value) {
    query_topn_ = value;
  }
  uint32_t query_topn() const {
    return query_topn_;
  }

  const std::vector<QueryFieldInfo::Ptr> &query_fields() const {
    return query_fields_;
  }
  void add_query_field(QueryFieldInfo::Ptr &&query_field_info) {
    query_fields_.emplace_back(query_field_info);
  }

  const std::vector<FieldAndSchema> &select_item_schema_ptrs() const {
    return select_item_schema_ptrs_;
  }
  void add_select_item_schema_ptr(std::string field,
                                  const zvec::FieldSchema *select_item_schema_ptr) {
    bool is_vector_field = false;
    if (select_item_schema_ptr != nullptr &&
        FieldSchema::is_vector_field(select_item_schema_ptr->data_type())) {
      is_vector_field = true;
    }
    add_fetched_schema(field, select_item_schema_ptr);
    if (is_vector_field) {
      selected_vector_fields_.emplace_back(field, select_item_schema_ptr);
    } else {
      selectd_scalar_field_names_.emplace_back(field);
    }
    select_item_schema_ptrs_.emplace_back(std::move(field),
                                          std::move(select_item_schema_ptr));
  }

  // ...
};
```
Sources: [src/db/sqlengine/analyzer/query_info.h:131-214]()

---

## Filter Rewrite with SimpleRewriter

Before planning, filter trees undergo rewrite optimizations via `SimpleRewriter` to enhance efficiency and enable better execution plans. [src/db/sqlengine/analyzer/simple_rewriter.cc:23-45]()

### EqualOrRewriteRule

- Transforms disjunctions of equality predicates like `age=10 OR age=20` into `age IN (10, 20)`. [src/db/sqlengine/analyzer/simple_rewriter.cc:116-129]()
- Collapses multiple OR branches into compact IN list nodes. [src/db/sqlengine/analyzer/simple_rewriter.cc:116-129]()
- Avoids inefficient query plans from repeated OR-predicate evaluations.

### ContainRewriteRule

- Simplifies containment operators (`CONTAIN_ALL`, `CONTAIN_ANY`) especially when value lists are empty. [src/db/sqlengine/analyzer/simple_rewriter.cc:181-192]()
- `not contain_all ()` and `contain_any ()` with empty lists are rewritten to false predicates. [src/db/sqlengine/analyzer/simple_rewriter.cc:190-192]()
- May replace some containment predicates with `IS NOT NULL` predicates for optimization.

These rewrites simplify the AST, reducing overall complexity during query planning and improving run-time efficiency.

Sources: [src/db/sqlengine/analyzer/simple_rewriter.cc:23-203](), [tests/db/sqlengine/simple_rewriter_test.cc:15-218]()

---

## Query Planner and Apache Arrow Acero Execution Graph

The `QueryPlanner` translates a logical `QueryInfo` into an executable plan graph composed of **Apache Arrow Acero** nodes. Apache Arrow Acero provides a flexible, hardware-efficient streaming processing engine based on the Arrow columnar format. [src/db/sqlengine/planner/query_planner.cc:46]()

### Plan Generation and Nodes

The planner composes the computation graph by:

- Converting scalar filter `QueryNode` trees into `arrow::compute::Expression` trees. [src/db/sqlengine/planner/query_planner.cc:142-183]()
- Creating nodes to perform vector ANN scans across index types. [src/db/sqlengine/planner/vector_recall_node.h]()
- Incorporating nodes for inverted index filtering and scalar forward scanning. [src/db/sqlengine/planner/invert_recall_node.h](), [src/db/sqlengine/planner/segment_node.h]()
- Support for FTS via specialized recall nodes. [src/db/sqlengine/planner/fts_recall_node.h]()
- Assembling plan fragments into a composite execution graph that is compiled and executed over segments.

### Filter Expression Creation

The core method is `QueryPlanner::create_filter_node(const QueryNode* query_node)` which recursively translates `QueryNode` ASTs to `arrow::compute::Expression`: [src/db/sqlengine/planner/query_planner.cc:142-183]()

| QueryNodeOp               | Arrow Expression                                    | Notes                                        |
|--------------------------|----------------------------------------------------|----------------------------------------------|
| `Q_IS_NULL`               | `cp::is_null(left_exp)`                             | Checks nullity of a field                     |
| `Q_IS_NOT_NULL`           | `cp::is_valid(left_exp)`                            | Checks non-nullity                            |
| `Q_EQ`, `Q_NE`, `Q_LT`, etc. | Binary comparison expressions using `cp::field_ref` | Left side expects field ref, right side: literal |
| `Q_IN`                   | `cp::call("is_in", {left_exp, literal_array})`      | Uses literal Arrow array for set membership  |
| `Q_CONTAIN_ALL`/`ANY`    | Customized scalar or list predicates                | Currently handled in rewrite                   |

The planner uses helper templates to build Arrow arrays from lists of typed query constants for `IN`-style sets. [src/db/sqlengine/planner/query_planner.cc:71-114]()

### Arrow Array Conversion Helpers

```cpp
template <typename ArrowType>
arrow::Result<std::shared_ptr<arrow::Array>> to_arrow_array(
    const std::vector<QueryNode::Ptr> &input);

arrow::Result<std::shared_ptr<arrow::Array>> to_arrow_string_array(
    const std::vector<QueryNode::Ptr> &input);

arrow::Result<std::shared_ptr<arrow::Array>> to_arrow_bool_array(
    const std::vector<QueryNode::Ptr> &input);

arrow::Result<std::shared_ptr<arrow::Array>> create_array_from_list_node(
    DataType data_type, const QueryListNode *list_node);
```
Sources: [src/db/sqlengine/planner/query_planner.cc:71-140]()
These aid filter expressions with typed literals for efficient execution.

### Scan Strategies

`QueryPlanner` employs specialized node types for different scan strategies depending on the index and predicate type:

| Scan Strategy         | Description                                                | QueryPlanner Node/Module        |
|-----------------------|------------------------------------------------------------|--------------------------------|
| `vector_scan`         | Approximate or exact vector similarity search on ANN indexes. | `VectorRecallNode`              |
| `invert_scan`         | Filter using inverted indices for fast categorical or text matching. | `InvertRecallNode`              |
| `forward_scan`        | Linear or bitmap-filtered scan on scalar forward stores for fields without invert index. | `SegmentNode`                   |
| `fts_scan`            | Full-text search via FTS column indexer and BM25 scorer.    | `FtsRecallNode`                 |

This layered approach achieves performance optimizations by selecting the best available index or scan method.

Sources: [src/db/sqlengine/planner/query_planner.cc:15-183](), [src/db/sqlengine/analyzer/query_info.h:42-228](), [src/db/sqlengine/analyzer/query_node.h:26-194]()

---

## Bridging Natural Language Query Space to Code Entities

Title: NaturalLanguageToCodeMapping
```mermaid
graph TD
  NL["User Input: SearchQuery / Filter String"]
  AST["AST Build: SQLInfoHelper (parser/sql_info_helper.cc)"]
  QN["QueryNode AST (analyzer/query_node.h)"]
  QA["QueryAnalyzer (analyzer/query_analyzer.cc)"]
  SR["SimpleRewriter (analyzer/simple_rewriter.cc)"]
  QI["QueryInfo (analyzer/query_info.h)"]
  OPT["Optimizer (planner/optimizer.h)"]
  QP["QueryPlanner (planner/query_planner.cc)"]
  EXEC["SQLEngineImpl (sqlengine_impl.cc)"]

  NL --> AST
  AST --> QN
  QN --> QA
  QA --> SR
  SR --> QI
  QI --> OPT
  OPT --> QP
  QP --> EXEC
```
Sources: [src/db/sqlengine/sqlengine_impl.cc:36-161](), [src/db/sqlengine/analyzer/query_analyzer.cc:30-140](), [src/db/sqlengine/analyzer/simple_rewriter.cc:15-46](), [src/db/sqlengine/planner/query_planner.cc:15-183]()

---

## Vector / Inverted / Forward Scan Strategies

In `QueryPlanner`, scans correspond to specialized recall nodes:

- **VectorRecallNode:** handles dense and sparse vector search using the underlying ANN indices (e.g., HNSW, IVF).
- **InvertRecallNode:** handles filters optimized through inverted index structures, including categorical and negated/inverted conditions.
- **FtsRecallNode:** supports full-text search queries by integrating BM25 scoring and token iterators.
- **SegmentNode:** performs forward scanning on segments, particularly for scalar columns lacking indexes or for post-filtering.

These strategies correspond to physical scan stages optimized by the planner based on the query predicates and available indexes.

Sources: [src/db/sqlengine/planner/query_planner.cc:15-40]()

---

## Summary

The **SQL Engine and Query Planning** layer in `zvec` translates user search queries combining vectors, attribute filters, and full-text search into high-performance physical execution plans. The pipeline components are:

- **SQLEngineImpl**: Entry point managing query lifecycle including parsing, analyzing, planning, execution, and result assembly.
- **SQLInfoHelper**: Converts user API requests to unified logical ASTs.
- **QueryAnalyzer**: Converts ASTs to semantic rich `QueryInfo`, separates filter conditions, validates schema constraints.
- **SimpleRewriter**: Rewrites filters to simplify and optimize predicate structure.
- **QueryPlanner**: Converts logical query info into Apache Arrow Acero execution graphs with vector, inverted, forward scan nodes.
- **Scan Strategies**: Specialized plan operators for vector ANN search, inverted index filtering, and forward scan.
- **Filter Translation**: Recursive conversion of query AST nodes to Arrow compute expressions enabling efficient predicate pushdown.

This design supports complex hybrid queries, supports concurrency and scale via segment parallelism, and leverages Arrow’s compute power for efficient in-memory execution.

---

# Additional Diagrams

### SQL Engine Execution Flow Bridging Concepts to Code Class Methods

Title: SqlEngineClassFlow
```mermaid
flowchart TD
  ClientApp["Client: SearchQuery"]
  SQLE["SQLEngineImpl"]
  BQI["build_query_info() -> QueryInfo"]
  PLNR["QueryPlanner::create_plan()"]
  EXECP["Execute Arrow Acero Graph"]
  RESULT["DocPtrList / GroupResults"]

  ClientApp -->|Call execute()| SQLE
  SQLE --> BQI
  BQI --> PLNR
  PLNR --> EXECP
  EXECP --> RESULT
```
Sources: [src/db/sqlengine/sqlengine_impl.cc:59-161]()

### Query Nodes to Arrow Expression Conversion

Title: QueryNodeToArrowExpression
```mermaid
graph TD
  QNODE[QueryNode AST]
  Conv["QueryPlanner::create_filter_node()"]
  AEXP[Arrow compute::Expression]
  PLANNODE[Arrow Acero FilterNode]

  QNODE --> Conv
  Conv --> AEXP
  AEXP --> PLANNODE
```
Sources: [src/db/sqlengine/planner/query_planner.cc:142-183]()

---

Sources:  
[src/db/sqlengine/sqlengine_impl.cc:1-176](), [src/db/sqlengine/sqlengine_impl.h:15-80](), [src/db/sqlengine/analyzer/query_info.h:40-230](), [src/db/sqlengine/analyzer/query_node.h:25-194](), [src/db/sqlengine/analyzer/query_analyzer.cc:30-140](), [src/db/sqlengine/analyzer/simple_rewriter.cc:15-193](), [src/db/sqlengine/parser/sql_info_helper.cc:15-115](), [src/db/sqlengine/planner/query_planner.cc:10-183]()

---

# Page: Storage and Persistence

# Storage and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ailego/io/file.cc](src/ailego/io/file.cc)
- [src/ailego/utility/file_helper.cc](src/ailego/utility/file_helper.cc)
- [src/db/common/file_helper.cc](src/db/common/file_helper.cc)
- [src/db/common/global_resource.cc](src/db/common/global_resource.cc)
- [src/db/common/logger.h](src/db/common/logger.h)
- [src/db/index/common/version_manager.cc](src/db/index/common/version_manager.cc)
- [src/db/index/common/version_manager.h](src/db/index/common/version_manager.h)
- [src/db/index/storage/bufferpool_forward_store.cc](src/db/index/storage/bufferpool_forward_store.cc)
- [src/db/index/storage/bufferpool_forward_store.h](src/db/index/storage/bufferpool_forward_store.h)
- [src/db/index/storage/lazy_record_batch_reader.h](src/db/index/storage/lazy_record_batch_reader.h)
- [src/db/index/storage/mmap_forward_store.cc](src/db/index/storage/mmap_forward_store.cc)
- [src/db/index/storage/parquet_buffer_pool.cc](src/db/index/storage/parquet_buffer_pool.cc)
- [src/db/index/storage/parquet_buffer_pool.h](src/db/index/storage/parquet_buffer_pool.h)
- [src/db/index/storage/store_helper.h](src/db/index/storage/store_helper.h)
- [src/db/sqlengine/parser/zvec_parser.cc](src/db/sqlengine/parser/zvec_parser.cc)
- [src/include/zvec/ailego/utility/file_helper.h](src/include/zvec/ailego/utility/file_helper.h)
- [tests/core/algorithm/flat/flat_streamer_buffer_test.cc](tests/core/algorithm/flat/flat_streamer_buffer_test.cc)
- [tests/core/algorithm/flat/flat_streamer_buffer_time_test.cc](tests/core/algorithm/flat/flat_streamer_buffer_time_test.cc)
- [tests/core/algorithm/flat_sparse/flat_sparse_streamer_buffer_test.cc](tests/core/algorithm/flat_sparse/flat_sparse_streamer_buffer_test.cc)
- [tests/core/algorithm/flat_sparse/flat_sparse_streamer_test.cc](tests/core/algorithm/flat_sparse/flat_sparse_streamer_test.cc)
- [tests/core/algorithm/hnsw/hnsw_streamer_buffer_test.cc](tests/core/algorithm/hnsw/hnsw_streamer_buffer_test.cc)
- [tests/core/utility/buffer_storage_test.cpp](tests/core/utility/buffer_storage_test.cpp)
- [tests/core/utility/buffer_storage_write_test.cc](tests/core/utility/buffer_storage_write_test.cc)
- [tests/db/CMakeLists.txt](tests/db/CMakeLists.txt)
- [tests/db/index/common/version_manager_test.cc](tests/db/index/common/version_manager_test.cc)
- [tests/db/index/storage/mmap_store_test.cc](tests/db/index/storage/mmap_store_test.cc)
- [tests/db/utf8_acp/CMakeLists.txt](tests/db/utf8_acp/CMakeLists.txt)
- [tests/db/utf8_acp/acp.manifest.in](tests/db/utf8_acp/acp.manifest.in)
- [tests/db/utf8_acp/utf8_acp_test.cc](tests/db/utf8_acp/utf8_acp_test.cc)
- [tests/db/utf8_collection_test.cc](tests/db/utf8_collection_test.cc)

</details>



The storage and persistence layer of `zvec` provides a durable and efficient infrastructure to store and manage vector data, accompanying scalar metadata, and indexing structures. It employs a suite of complementary storage technologies and abstractions tailored to optimized access patterns for different data types. This layer underpins the core database segment and collection abstractions with transactional durability, efficient batch access, and crash recovery.

---

## 1. Storage Architecture Overview

`zvec` uses a multi-layered storage architecture assigning each component the storage model best suited for its data and query characteristics:

| **Component**             | **Storage Technology**                                   | **Purpose and Role**                                                     |
|---------------------------|----------------------------------------------------------|-------------------------------------------------------------------------|
| **Database Metadata & Manifest**  | `VersionManager` + Manifest files (`ManifestCodec` Protobuf encoding) [src/db/index/common/version_manager.cc:37-111]() | Atomic persistence and recovery of collection schema, versions, and segment metadata |
| **Scalar and Inverted Data**       | RocksDB Embedded Key-Value Store (`RocksdbContext`) [src/db/common/rocksdb_context.cc:29-62]() | Durable storage for scalar fields and inverted indexes with WAL durability   |
| **Forward Stores (Raw Fields)**    | Memory-mapped files (`MmapForwardStore`), Buffer-Pooled Parquet columns (`BufferPoolForwardStore`) [src/db/index/storage/mmap_forward_store.cc:28-64](), [src/db/index/storage/bufferpool_forward_store.cc:132-151]() | Efficient zero-copy, batched access for raw scalar fields using Arrow IPC/Parquet |
| **Forward Store Cache**             | `ParquetBufferPool` Cache [src/db/index/storage/parquet_buffer_pool.cc:132-151]() | Caches frequently accessed Parquet column chunks to optimize reads         |
| **Segmented Memory Management**    | `VectorPageTable` [src/ailego/buffer/vector_page_table.cc:71-177]() | Manages MMap block lifetimes, ref-counts, and eviction for forward stores    |
| **ANN Vector Index Files**         | Custom Proxima binary formats via `IndexFactory` [src/core/framework/index_factory.cc]() | Compact formats for approximate nearest neighbor indexes                     |

---

### Storage Entity to Code Entity Mapping

```mermaid
graph TD
    subgraph Database_Core["Database Core"]
        VersionManager["VersionManager\n(src/db/index/common/version_manager.cc)"]
        RocksdbContext["RocksdbContext\n(src/db/common/rocksdb_context.cc)"]
        SegmentManager["SegmentManager\n(src/db/index/segment/segment_manager.cc)"]
        ParquetBufferPool["ParquetBufferPool\n(src/db/index/storage/parquet_buffer_pool.cc)"]
        MmapForwardStore["MmapForwardStore\n(src/db/index/storage/mmap_forward_store.cc)"]
        BufferPoolForwardStore["BufferPoolForwardStore\n(src/db/index/storage/bufferpool_forward_store.cc)"]
        MemForwardStore["MemForwardStore\n(src/db/index/storage/memory_forward_store.cc)"]
        StoreHelper["StoreHelper\n(src/db/index/storage/store_helper.h)"]
    end

    subgraph Persistence_Layer["Persistence Layer"]
        RocksDB["RocksDB\n(external dependency)"]
        FileHelper["FileHelper\n(src/ailego/utility/file_helper.cc)"]
        VectorPageTable["VectorPageTable\n(src/ailego/buffer/vector_page_table.cc)"]
        File["File\n(src/ailego/io/file.cc)"]
    end

    subgraph Columnar_Formats["Columnar Formats"]
        Arrow["Apache Arrow\n(external dependency)"]
        Parquet["Parquet\n(external dependency)"]
        ManifestCodec["ManifestCodec\n(src/db/index/common/manifest_codec.cc)"]
    end

    VersionManager -->|uses ManifestCodec| ManifestCodec
    VersionManager -->|interacts with filesystem| FileHelper
    RocksdbContext -->|wraps RocksDB| RocksDB
    SegmentManager -->|manages lifecycles| VersionManager
    MmapForwardStore -->|memory maps & Arrow/Parquet| Arrow
    BufferPoolForwardStore -->|Parquet reading| Parquet
    ParquetBufferPool -. "caches chunks" .-> Parquet
    VectorPageTable -. "manages blocks" .-> FileHelper
    FileHelper -->|UTF-8 path utils| File
    StoreHelper -->|formatting utilities| Arrow
    MemForwardStore -->|buffers rows| Arrow
```
Sources:  
[src/db/index/common/version_manager.cc:37-111](), [src/db/common/rocksdb_context.cc:29-62](), [src/db/index/segment/segment_manager.cc:26-59](), [src/db/index/storage/mmap_forward_store.cc:28-64](), [src/db/index/storage/bufferpool_forward_store.cc:132-151](), [src/db/index/storage/parquet_buffer_pool.cc:132-151](), [src/ailego/utility/file_helper.cc:66-120](), [src/ailego/io/file.cc:136-202]()

---

## 2. RocksDB Metadata and Scalar Storage

RocksDB is embedded as the robust key-value store backend for scalar field data and inverted indexes. It provides:

- **Durability and Crash Recovery** via write-ahead-logs (WAL) capturing insert/update entries that can be replayed on startup.
- **Column Families** to isolate metadata, scalar data, and full-text search postings.
- **Consistent Snapshot Reads and Write Batches** for concurrent, transactional updates.

The `RocksdbContext` class configures and manages the underlying RocksDB instance, offering a consistent API to segments and indexes for persistence [src/db/common/rocksdb_context.cc:29-62](). Path handling and file utilities ensure robustness across operating systems via `FileHelper` [src/ailego/utility/file_helper.cc:66-120]() and low-level safe file operations [src/ailego/io/file.cc:36-120]().

Sources:  
[src/db/common/rocksdb_context.cc:29-62](), [src/ailego/utility/file_helper.cc:66-120](), [src/ailego/io/file.cc:36-120]()

---

## 3. MMap and Buffer-Pool Forward Stores

Forward stores hold raw scalar columns in columnar fashion for efficient batch retrieval.

### 3.1 MmapForwardStore
`MmapForwardStore` provides read-only access to columnar data stored as Arrow IPC or Parquet files mapped into memory:
- **File Opening & Inspection:** Opens random access streams and infers formats via `InferFileFormat()` [src/db/index/storage/mmap_forward_store.cc:30-64]().
- **Parquet / IPC Readers:** Utilizes `parquet::arrow::FileReader` for Parquet [src/db/index/storage/mmap_forward_store.cc:66-94]() and `arrow::ipc::RecordBatchFileReader` for IPC [src/db/index/storage/mmap_forward_store.cc:96-143]().
- **Column Validation & Scanning:** Validates requested projections and supports pseudo-columns such as `_zvec_row_id_` [src/db/index/storage/mmap_forward_store.cc:145-187]().

### 3.2 BufferPoolForwardStore and ParquetBufferPool
`BufferPoolForwardStore` specializes in caching frequently requested Parquet column chunks using `ParquetBufferPool` [src/db/index/storage/parquet_buffer_pool.cc:132-151]().
- **`ParquetBufferID`**: Identifies a unique chunk by file path, inode, modification time, column index, and row group [src/db/index/storage/parquet_buffer_pool.cc:29-48]().
- **`ParquetBufferContextHandle`**: Manages RAII acquisition and release of cached Arrow chunked arrays [src/db/index/storage/parquet_buffer_pool.cc:60-72]().
- **`ParquetBufferLoader`**: Loads row group columns from disk into memory when cache misses occur [src/db/index/storage/parquet_buffer_pool.cc:74-125]().

### Forward Store Data Flow

```mermaid
sequenceDiagram
    participant Client as "QueryExecutor"
    participant MemStore as "MemForwardStore"
    participant FileStore as "MmapForwardStore / BufferPoolForwardStore"
    participant Pool as "ParquetBufferPool"
    participant Arrow as "Arrow IPC/Parquet Reader"

    Client->>MemStore: insert(Doc)
    MemStore-->>MemStore: buffer in RAM
    MemStore->>FileStore: flush as Arrow/Parquet files
    Client->>FileStore: fetch(columns, row_indices)
    FileStore->>Pool: acquire_buffer(ParquetBufferID)
    alt Cache Miss
        Pool->>Arrow: ParquetBufferLoader::load()
        Arrow-->>Pool: populate cache payload
    end
    Pool-->>FileStore: return chunked array
    FileStore-->>Client: return TablePtr record batches
```
Sources:  
[src/db/index/storage/mmap_forward_store.cc:28-187](), [src/db/index/storage/parquet_buffer_pool.cc:29-151]()

---

## 4. Manifest Codec and VersionManager Atomic Updates

`VersionManager` manages atomic persistence and recovery of collection schemas, segment metadata, and version state via manifest files encoded through `ManifestCodec`.

- **`Version::Load` & `Version::Save`**: Reads/writes collection manifests in binary format [src/db/index/common/version_manager.cc:37-111]().
- **Recovery Workflow**: Validates storage paths via `FileHelper::PathFromUtf8` and inspects directory trees during `VersionManager::Recovery` [src/db/index/common/version_manager.cc:185-199]().

```mermaid
flowchart TD
    VM["VersionManager::Recovery\n(src/db/index/common/version_manager.cc)"] -->|Checks path exists| FS["std::filesystem"]
    VM -->|Opens manifest file| File["std::ifstream"]
    File -->|Decodes binary stream| MC["ManifestCodec::Decode\n(src/db/index/common/manifest_codec.cc)"]
    MC -->|Populates schema & segments| Ver["Version Object"]
```
Sources:  
[src/db/index/common/version_manager.cc:37-111,185-199]()

---

## 5. Block Layout and Write-Ahead Log (WAL) Files

Segment data on disk is organized into modular block types:
- **`SCALAR`**: Columnar raw data via Arrow IPC or Parquet.
- **`SCALAR_INDEX`**: RocksDB inverted index block.
- **`VECTOR_INDEX`**: Proxima vector index block (HNSW, IVF, Flat, DiskANN).
- **WAL Files**: Write-ahead transaction logs ensuring durability prior to block flushing [src/db/index/segment/segment_manager.cc]().

Sources:  
[src/db/index/segment/segment_manager.cc:26-59]()

---

## 6. Apache Arrow Columnar Batches

Forward stores leverage Apache Arrow for zero-copy memory layouts:
- **`RecordBatch` and `Table`**: Fundamental types for batch operations and projections [src/db/index/storage/mmap_forward_store.cc:104]().
- **Safe File Access**: Low-level read/write primitives (`PreadSafely`, `PwriteSafely`) handle large data blocks safely across Unix and Windows platforms [src/ailego/io/file.cc:59-83]().

Sources:  
[src/db/index/storage/mmap_forward_store.cc:96-143](), [src/ailego/io/file.cc:59-83]()

---

## 7. Summary

The `zvec` storage and persistence layer integrates RocksDB, Apache Arrow, custom vector indexes, and `VersionManager` to provide durable, high-throughput vector and scalar data management with crash recovery guarantees.

---

# References and Source File Citations
- `[src/db/index/common/version_manager.cc:37-111,185-199]()`
- `[src/db/common/rocksdb_context.cc:29-62]()`
- `[src/db/index/storage/mmap_forward_store.cc:28-187]()`
- `[src/db/index/storage/parquet_buffer_pool.cc:29-151]()`
- `[src/ailego/utility/file_helper.cc:66-120]()`
- `[src/ailego/io/file.cc:36-120]()`

---

# Page: Full-Text Search Subsystem

# Full-Text Search Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [scripts/generate_standard_tokenizer_unicode.py](scripts/generate_standard_tokenizer_unicode.py)
- [src/ailego/utility/memory_helper.cc](src/ailego/utility/memory_helper.cc)
- [src/ailego/utility/memory_helper.h](src/ailego/utility/memory_helper.h)
- [src/db/index/column/fts_column/bm25_scorer.cc](src/db/index/column/fts_column/bm25_scorer.cc)
- [src/db/index/column/fts_column/fts_column_indexer.cc](src/db/index/column/fts_column/fts_column_indexer.cc)
- [src/db/index/column/fts_column/fts_rocksdb_reducer.cc](src/db/index/column/fts_column/fts_rocksdb_reducer.cc)
- [src/db/index/column/fts_column/fts_rocksdb_reducer.h](src/db/index/column/fts_column/fts_rocksdb_reducer.h)
- [src/db/index/column/fts_column/fts_types.h](src/db/index/column/fts_column/fts_types.h)
- [src/db/index/column/fts_column/iterator/fts_conjunction_iterator.cc](src/db/index/column/fts_column/iterator/fts_conjunction_iterator.cc)
- [src/db/index/column/fts_column/iterator/fts_conjunction_iterator.h](src/db/index/column/fts_column/iterator/fts_conjunction_iterator.h)
- [src/db/index/column/fts_column/iterator/fts_disjunction_iterator.cc](src/db/index/column/fts_column/iterator/fts_disjunction_iterator.cc)
- [src/db/index/column/fts_column/iterator/fts_phrase_iterator.h](src/db/index/column/fts_column/iterator/fts_phrase_iterator.h)
- [src/db/index/column/fts_column/tokenizer/standard_tokenizer.cc](src/db/index/column/fts_column/tokenizer/standard_tokenizer.cc)
- [src/db/index/column/fts_column/tokenizer/standard_tokenizer.h](src/db/index/column/fts_column/tokenizer/standard_tokenizer.h)
- [src/db/index/column/fts_column/tokenizer/standard_tokenizer_unicode.inc](src/db/index/column/fts_column/tokenizer/standard_tokenizer_unicode.inc)
- [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc](src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc)
- [src/db/index/column/fts_column/tokenizer/tokenizer_factory.h](src/db/index/column/fts_column/tokenizer/tokenizer_factory.h)
- [tests/db/index/column/fts_column/fts_column_indexer_test.cc](tests/db/index/column/fts_column/fts_column_indexer_test.cc)
- [tests/db/index/column/fts_column/fts_conjunction_opt_test.cc](tests/db/index/column/fts_column/fts_conjunction_opt_test.cc)
- [tests/db/index/column/fts_column/fts_rocksdb_reducer_test.cc](tests/db/index/column/fts_column/fts_rocksdb_reducer_test.cc)
- [tests/db/index/column/fts_column/standard_tokenizer_test.cc](tests/db/index/column/fts_column/standard_tokenizer_test.cc)
- [tests/db/index/column/fts_column/stemmer_token_filter_test.cc](tests/db/index/column/fts_column/stemmer_token_filter_test.cc)
- [tests/db/sqlengine/fts_parser_test.cc](tests/db/sqlengine/fts_parser_test.cc)
- [tests/db/sqlengine/fts_recall_test.cc](tests/db/sqlengine/fts_recall_test.cc)
- [thirdparty/snowball/CMakeLists.txt](thirdparty/snowball/CMakeLists.txt)
- [thirdparty/snowball/snowball_codegen.cmake](thirdparty/snowball/snowball_codegen.cmake)

</details>



The Full-Text Search (FTS) subsystem in zvec provides text indexing and retrieval capabilities complementing vector similarity search. It includes components for tokenizing text into searchable terms, filters for token normalization (such as stemming), BM25-based scoring for relevance ranking, posting list iteration with support for conjunctive and phrase queries, and integration of sparse text retrieval with dense vector queries in a hybrid query execution flow. The subsystem persists its inverted index data in RocksDB and offers a built-in reducer to efficiently merge FTS postings during segment merges.

---

## 3.4.1 Architecture and Key Components

The FTS subsystem operates primarily within the `zvec::fts` namespace and revolves around the `FtsColumnIndexer` class, which manages the lifecycle of FTS index data structures per column. Internally, it encompasses:

- **Tokenizers:** Several tokenizer implementations exist, including a standard Unicode-aware tokenizer, Jieba (for Chinese segmentation), an n-gram-based tokenizer, and a whitespace tokenizer.
- **Token Filters:** Filters such as lowercase, ASCII folding, and Snowball-based stemmer filters normalize tokens post-tokenization.
- **BM25 Scorer:** A BM25 ranking implementation scores documents for relevance to search queries.
- **Posting Iterators:** Classes support conjunctive (AND), disjunctive (OR), phrase, and term-level posting list iteration.
- **RocksDB Reducer:** Merges multiple input posting lists during segment compaction, remapping document IDs.
- **Hybrid Query Flow:** Enables integration of FTS results with vector search for combined retrieval.

This approach aligns with zvec's architecture of column indexers managing indexing and lookup per field.

---

## 3.4.2 FtsColumnIndexer — Core Class

The heart of the subsystem is the `FtsColumnIndexer` class responsible for indexing a single column of text and executing search queries against it.

### Lifecycle and Initialization

- On opening (mutable or immutable), `FtsColumnIndexer::open()` loads the FTS pipeline configuration from field index parameters, including the tokenizer and filter chain (`TokenizerPipeline`) [src/db/index/column/fts_column/fts_column_indexer.cc:102-138]().
- It opens RocksDB column families for postings, positions, term frequencies, max term frequency, and document lengths [src/db/index/column/fts_column/fts_column_indexer.cc:52-73]().
- It instantiates the `BM25Scorer`, which loads segment-wide statistics such as total document count and total token count from RocksDB [src/db/index/column/fts_column/fts_column_indexer.cc:74-88]().
- Closing the indexer cleans up the pointers and releases resources [src/db/index/column/fts_column/fts_column_indexer.cc:148-166]().

### Query Execution

- Search queries are executed with `FtsColumnIndexer::search()`, receiving an abstract syntax tree (`FtsAstNode`) representing the parsed query and query parameters (`FtsQueryParams`) [src/db/index/column/fts_column/fts_column_indexer.cc:172-181](), [src/db/index/column/fts_column/fts_types.h:25-37]().
- It orchestrates evaluation of the query AST using posting list iterators (term/conjunction/disjunction/phrase).
- Results are ranked using BM25 scores generated from term frequencies and document lengths.
- Support exists for filtering documents during search using a push-down `IndexFilter` [src/db/index/column/fts_column/fts_types.h:28-30]().

Sources:
- [src/db/index/column/fts_column/fts_column_indexer.cc:40-181]()
- [src/db/index/column/fts_column/fts_types.h:25-37]()

---

## 3.4.3 Tokenizers and Token Filter Pipeline

The tokenization process in the FTS subsystem involves two major stages:

### Tokenizers

- Implemented tokenizer types include:
  - **StandardTokenizer:** Unicode-aware, modeled after Elasticsearch’s standard tokenizer. It respects Unicode word boundary rules (UAX #29) and treats CJK ideographs as single-character tokens [src/db/index/column/fts_column/tokenizer/standard_tokenizer.h:28-51]().
  - **JiebaTokenizer:** Chinese text segmentation [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:86-87]().
  - **NGramTokenizer:** Breaks text into n-grams for languages without word boundaries [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:84-85]().
  - **WhitespaceTokenizer:** Splits on whitespace [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:88-89]().

- Each tokenizer implements a `tokenize()` method producing a vector of `Token` objects (tokens with text, offset, position) [src/db/index/column/fts_column/tokenizer/standard_tokenizer.h:40]().
- Tokenizer configuration supports parameters (e.g., maximum token length in `StandardTokenizer`) [src/db/index/column/fts_column/tokenizer/standard_tokenizer.h:31-36]().

### Token Filters

- Filters transform token streams for normalization and improved matching:
  - **LowercaseTokenFilter:** Converts tokens to lowercase [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:104-105]().
  - **AsciiFoldingTokenFilter:** Turns accented characters into ASCII equivalents [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:106-107]().
  - **StemmerTokenFilter:** Applies stemming using Snowball stemming algorithms compiled from third-party Snowball sources [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:108-111](), [thirdparty/snowball/CMakeLists.txt:1-100]().

### Tokenizer Pipeline Construction

- `TokenizerFactory::create()` constructs a `TokenizerPipeline` from `FtsIndexParams` containing the tokenizer name, filters list, and optional JSON parameters [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:27-69]().
- The pipeline applies tokenizer → filters sequentially during index time and query time tokenization [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:71-76]().

Sources:
- [src/db/index/column/fts_column/tokenizer/standard_tokenizer.h:28-51]()
- [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:27-115]()
- [src/db/index/column/fts_column/tokenizer/tokenizer_factory.h:29-41]()
- [thirdparty/snowball/CMakeLists.txt:1-100]()

---

## 3.4.4 BM25 Scorer

The BM25 implementation (`BM25Scorer`) provides probabilistic relevance ranking via:

- Loading segment-wide statistics like total documents and total tokens from RocksDB [src/db/index/column/fts_column/bm25_scorer.cc:27-77]().
- Computing inverse document frequency (IDF) via Robertson-Sparck Jones formula [src/db/index/column/fts_column/bm25_scorer.cc:82-92]().
- Calculating document-term scores using normalized term frequency and document length [src/db/index/column/fts_column/bm25_scorer.cc:104-132]().
- Offering an upper bound function for optimizations such as wand pruning [src/db/index/column/fts_column/bm25_scorer.cc:94-101]().

The scorer is shared within the column indexer and applied during query scoring [src/db/index/column/fts_column/fts_column_indexer.cc:74]().

Sources:
- [src/db/index/column/fts_column/bm25_scorer.cc:1-196]()

---

## 3.4.5 Posting Iterators and Query AST Evaluation

The query AST (abstract syntax tree) representing the parsed query is evaluated with specialized posting iterators:

- **FtsTermIterator:** Iterates postings for a single token term [src/db/index/column/fts_column/fts_column_indexer.cc:30]().
- **FtsConjunctionIterator:** Implements AND semantics by intersecting sub-iterators [src/db/index/column/fts_column/fts_column_indexer.cc:27]().
- **FtsDisjunctionIterator:** Implements OR semantics by merging posting sets [src/db/index/column/fts_column/fts_column_indexer.cc:28]().
- **FtsPhraseIterator:** Matches ordered phrases based on positional information [src/db/index/column/fts_column/fts_column_indexer.cc:29]().

These iterators efficiently traverse compressed posting lists (such as bitpacked posting lists) stored in RocksDB column families [src/db/index/column/fts_column/fts_column_indexer.cc:31]().

Sources:
- [src/db/index/column/fts_column/fts_column_indexer.cc:26-31]()

---

## 3.4.6 RocksDB Reducer for Posting List Merging

During segment merges, multiple FTS posting lists are combined using a RocksDB merge operator (`FtsPostingsMerge`) implemented in the reducer. It re-maps local segment document IDs to global doc IDs while aggregating postings to provide a consistent merged view [tests/db/index/column/fts_column/fts_column_indexer_test.cc:144-145]().

Sources:
- [tests/db/index/column/fts_column/fts_column_indexer_test.cc:144-145]()

---

## 3.4.7 Hybrid FTS + Vector Query Flow

zvec supports hybrid retrieval combining dense vector similarity search and sparse FTS retrieval in a unified query execution:

- At query time, vector indexes and the FTS column indexes are queried separately [tests/db/sqlengine/fts_recall_test.cc:60-87]().
- Results are merged, potentially re-ranked, or combined according to configured query parameters.
- The FTS subsystem integrates cleanly with the vector retrieval flow managed by the higher-level SQL engine [tests/db/sqlengine/fts_recall_test.cc:68]().

Sources:
- [tests/db/sqlengine/fts_recall_test.cc:60-117]()

---

## Data Flow Diagram: From Text Input to Search Results in FTS

```mermaid
flowchart TD
  A["Application text input"] -->|Index document| B["FtsColumnIndexer"]
  B -->|Tokenize & Filter| C["TokenizerPipeline"]
  C -->|Token vector| D["Posting List Update"]
  D --> E["RocksDB FTS Column Families"]
  E -->|Persistent inverted index| F["FtsColumnIndexer"]
  F -->|Query parse| G["FtsQueryParser"]
  G -->|AST| H["FtsColumnIndexer::search()"]
  H -->|Use| I["Posting Iterators"]
  I -->|Intersects/Merges| J["BM25Scorer"]
  J -->|Ranked results| K["Search Results"]
```
Sources:
- [src/db/index/column/fts_column/fts_column_indexer.cc:172-181]()
- [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:71-76]()
- [src/db/index/column/fts_column/bm25_scorer.cc:104-132]()

---

## System to Code Entity Mapping: Tokenizers and Filters

```mermaid
graph TD
  TS["Tokenizers"] -->|Factory| TF["TokenizerFactory::create()"]
  TF --> ST["StandardTokenizer"]
  TF --> JT["JiebaTokenizer"]
  TF --> NT["NGramTokenizer"]
  TF --> WT["WhitespaceTokenizer"]

  TF -->|Configures| TP["TokenizerPipeline"]
  TP -->|Applies filters| TFILTERS["Token filters"]
  TFILTERS --> LF["LowercaseTokenFilter"]
  TFILTERS --> AF["AsciiFoldingTokenFilter"]
  TFILTERS --> SF["StemmerTokenFilter"]

  TP -->|Used by| FCI["FtsColumnIndexer"]
```
Sources:
- [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:79-93]()
- [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:103-115]()
- [src/db/index/column/fts_column/tokenizer/tokenizer_factory.h:29-41]()
- [src/db/index/column/fts_column/fts_column_indexer.cc:133-134]()

---

## System to Code Entity Mapping: Query Execution Flow

```mermaid
graph TD
  SQ["FTS Search Query"] --> FQP["FtsQueryParser"]
  FQP --> AST["FtsAstNode"]
  AST --> FCI["FtsColumnIndexer::search()"]

  FCI --> PI["Posting Iterators"]
  PI --> TI["FtsTermIterator"]
  PI --> CI["FtsConjunctionIterator"]
  PI --> DI["FtsDisjunctionIterator"]
  PI --> PHI["FtsPhraseIterator"]

  FCI --> BM25["BM25Scorer"]
  BM25 --> R["Ranked FtsResult vector"]

  R --> HY["Hybrid Query Merge"]
```
Sources:
- [tests/db/index/column/fts_column/fts_column_indexer_test.cc:75-87]()
- [src/db/index/column/fts_column/fts_column_indexer.cc:172-181]()
- [src/db/index/column/fts_column/bm25_scorer.cc:104-132]()

---

## Technical Details and File References

### FtsColumnIndexer

- The main class handling lifecycle, opening the index, loading pipelines, managing RocksDB column families, querying the inverted index, and closing the index [src/db/index/column/fts_column/fts_column_indexer.cc:41-166]().
- Manages BM25 scorer for ranking [src/db/index/column/fts_column/fts_column_indexer.cc:74]().

### FTS Tokenizer Pipeline

- Factory creates a pipeline by selecting a tokenizer and configuring a set of token filters [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:27-69]().
- Tokenizers include:
  - StandardTokenizer: Unicode word-boundary compliant tokenizer [src/db/index/column/fts_column/tokenizer/standard_tokenizer.cc:1-228]()
  - JiebaTokenizer, NGramTokenizer, WhitespaceTokenizer implemented similarly [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:84-89]().
- Token filters apply lowercase, ascii folding, and Snowball stemming using externally generated sources from `thirdparty/snowball` [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:103-115](), [thirdparty/snowball/CMakeLists.txt:1-100]().
- The pipeline applies tokenizers then filters sequentially [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:71-76](), [src/db/index/column/fts_column/tokenizer/tokenizer_factory.h:29-41]().

### BM25 Scoring

- BM25Scorer loads per-segment statistics (total docs/tokens) from RocksDB [src/db/index/column/fts_column/bm25_scorer.cc:27-77]().
- Scores documents using normalized frequency and document length [src/db/index/column/fts_column/bm25_scorer.cc:104-132]().
- Implements IDF functions and bounding heuristics for optimizations [src/db/index/column/fts_column/bm25_scorer.cc:82-101]().

### Posting Iterators

- Implement different logical operators on posting lists for conjunctive, disjunctive, phrase matching queries [src/db/index/column/fts_column/fts_column_indexer.cc:26-30]().
- Posting lists stored compressed in RocksDB column families and accessed by iterators [src/db/index/column/fts_column/fts_column_indexer.cc:31]().

### RocksDB Reducer

- Handles merging postings and remapping doc IDs when segments are merged [tests/db/index/column/fts_column/fts_column_indexer_test.cc:144-145]().

### Snowball Stemming Integration

- Stemmer filter wraps Snowball stemming algorithms compiled from the third-party snowball subtree controlled by `thirdparty/snowball/CMakeLists.txt` and `snowball_codegen.cmake` [thirdparty/snowball/CMakeLists.txt:1-100](), [thirdparty/snowball/snowball_codegen.cmake:1-25]().
- StemmerTokenFilter applies these stems as a normalization filter [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:108-111]().

### Testing

- There is a suite of tests for FtsColumnIndexer, tokenizer correctness, and overall recall including integration with SQLEngine [tests/db/index/column/fts_column/fts_column_indexer_test.cc:1-177](), [tests/db/sqlengine/fts_recall_test.cc:1-117](), [tests/db/index/column/fts_column/standard_tokenizer_test.cc:1-207]().

---

### Sources

- [src/db/index/column/fts_column/fts_column_indexer.cc:1-181]()
- [src/db/index/column/fts_column/fts_types.h:1-61]()
- [src/db/index/column/fts_column/bm25_scorer.cc:1-196]()
- [src/db/index/column/fts_column/tokenizer/standard_tokenizer.cc:1-228]()
- [src/db/index/column/fts_column/tokenizer/standard_tokenizer.h:1-51]()
- [src/db/index/column/fts_column/tokenizer/tokenizer_factory.cc:1-117]()
- [src/db/index/column/fts_column/tokenizer/tokenizer_factory.h:1-66]()
- [tests/db/index/column/fts_column/fts_column_indexer_test.cc:1-177]()
- [tests/db/sqlengine/fts_recall_test.cc:1-189]()
- [thirdparty/snowball/CMakeLists.txt:1-100]()
- [thirdparty/snowball/snowball_codegen.cmake:1-206]()

---

# Page: Column Indexers (Vector, Inverted, Scalar)

# Column Indexers (Vector, Inverted, Scalar)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/interface/index.cc](src/core/interface/index.cc)
- [src/core/interface/index_param.cc](src/core/interface/index_param.cc)
- [src/core/utility/utility_params.h](src/core/utility/utility_params.h)
- [src/db/common/file_helper.h](src/db/common/file_helper.h)
- [src/db/common/rocksdb_context.h](src/db/common/rocksdb_context.h)
- [src/db/index/column/fts_column/fts_indexer.cc](src/db/index/column/fts_column/fts_indexer.cc)
- [src/db/index/column/fts_column/fts_indexer.h](src/db/index/column/fts_column/fts_indexer.h)
- [src/db/index/column/inverted_column/inverted_column_indexer.h](src/db/index/column/inverted_column/inverted_column_indexer.h)
- [src/db/index/column/inverted_column/inverted_column_indexer_search.cc](src/db/index/column/inverted_column/inverted_column_indexer_search.cc)
- [src/db/index/column/inverted_column/inverted_indexer.cc](src/db/index/column/inverted_column/inverted_indexer.cc)
- [src/db/index/column/vector_column/engine_helper.hpp](src/db/index/column/vector_column/engine_helper.hpp)
- [src/db/index/common/meta.h](src/db/index/common/meta.h)
- [src/include/zvec/core/interface/index_param.h](src/include/zvec/core/interface/index_param.h)
- [src/include/zvec/core/interface/index_param_builders.h](src/include/zvec/core/interface/index_param_builders.h)
- [tests/core/interface/index_interface_test.cc](tests/core/interface/index_interface_test.cc)
- [tests/db/index/column/inverted_column/inverted_column_indexer_empty_array_test.cc](tests/db/index/column/inverted_column/inverted_column_indexer_empty_array_test.cc)
- [tests/db/index/column/inverted_column/inverted_column_indexer_string_test.cc](tests/db/index/column/inverted_column/inverted_column_indexer_string_test.cc)
- [tests/db/index/column/vector_column_indexer_test.cc](tests/db/index/column/vector_column_indexer_test.cc)
- [tests/db/sqlengine/like_test.cc](tests/db/sqlengine/like_test.cc)

</details>



This section (3.5) deeply documents the per-column indexing subsystem in the zvec database engine, focusing on the implementation and interaction of `VectorColumnIndexer`, `CombinedVectorColumnIndexer`, inverted and scalar indexers, as well as type helper utilities. We explain how individual column indexes translate into core index instances, the dispatch logic between engines, and how query/filter operations intertwine with these components.

---

## Purpose and Scope

The column indexers represent the core mechanism by which zvec manages and queries index data on a per-column basis within segments. Each column in a segment may have a specific index type — vector, inverted (scalar), or full-text search. This page covers:

- The dispatch and operation of `VectorColumnIndexer` and `CombinedVectorColumnIndexer` classes for handling vector-type indexes.
- The handling and creation of inverted/scalar column indexers via `InvertedColumnIndexer` and `InvertedIndexer`.
- Type helper mechanisms that enable abstraction over various data and index types.
- The mapping of logical column indexes in schema to underlying core index instances provided by the zvec core and Proxima engines via `ProximaEngineHelper`.
- Interaction patterns during index creation, execution, compaction, and searching.

Sources:
- [src/db/index/column/vector_column/engine_helper.hpp:28-138]()
- [src/db/index/column/inverted_column/inverted_column_indexer.h:50-58]()

---

## 1. Overview of Column Indexers

Column indexers are responsible for encapsulating indexing logic per column within individual segments. Based on the column schema and index parameters, different index engines can be instantiated and operated for vector fields or scalar fields.

The main vector indexer classes are:

- **`VectorColumnIndexer`** — Encapsulates a single vector engine index instance for a column. It wraps the `core_interface::Index` [src/core/interface/index.cc:26-58]() and manages operations like open, insert, search, flush, and close.
- **`CombinedVectorColumnIndexer`** — Aggregates multiple `VectorColumnIndexer` instances (typically for multiple data blocks) into unified search and fetch dispatching. It manages concurrent querying over these individual block indexes and merges results.

Scalar (inverted) indexes revolve around `InvertedColumnIndexer` and `InvertedIndexer` — managing scalar field index data, usually backed by RocksDB [src/db/index/column/inverted_column/inverted_column_indexer_search.cc:26-38](), for efficient filtering and exact match queries.

Some key roles:

- Column-specific index task types are handled uniformly in segment execution helpers [tests/db/index/segment/segment_helper_test.cc:115-116]().
- Indexers tie their schema column and indexing parameters (`IndexParams`) to build or load underlying core index instances.
- Index query parameter builders from the core interface (`FlatIndexParamBuilder`, `HNSWIndexParamBuilder`) configure engine details for the vector indexes [src/include/zvec/core/interface/index_param_builders.h:118-189]().

Sources:
- [src/core/interface/index.cc:26-58]()
- [src/db/index/column/inverted_column/inverted_column_indexer_search.cc:26-38]()
- [src/include/zvec/core/interface/index_param_builders.h:118-189]()

---

## 2. VectorColumnIndexer and Engine Dispatch

`VectorColumnIndexer` is the fundamental class managing a vector index on a single column. It manages the lifecycle of the underlying core index instance and exposes vector operations.

### Key Aspects

- Constructed with the index file path, corresponding `FieldSchema`, and optionally the engine name which defaults to `"proxima"`.
- Internally holds a `core_interface::Index::Pointer` representing the core vector index.
- Supports lifecycle operations:
  - `Open()` loads the vector index engine data.
  - `Flush()`, `Close()`, and `Destroy()` manage persistence and cleanup.
- Supports data operations:
  - `Insert()` inserts a vector for a given document.
  - `Search()` executes approximate nearest neighbor or exact search depending on the engine.
  - `Fetch()` retrieves stored vector data by document ID.

### Engine Conversion Helpers

Via `ProximaEngineHelper` (in `engine_helper.hpp`), the `VectorColumnIndexer` converts vector data and query parameters between the DB internal representation (`vector_column_params::VectorData`, `QueryParams`) and the underlying core engine protocol (`core_interface::VectorData`, `BaseIndexQueryParam`) [src/db/index/column/vector_column/engine_helper.hpp:28-138]().

### Internal Engine Index Param Usage

`VectorColumnIndexer` obtains the `IndexParams` from its `FieldSchema` to configure exactly which core engine index type and parameters to instantiate. This may be `FlatIndexParam`, `HNSWIndexParam`, or IVF-related params [src/include/zvec/core/interface/index_param_builders.h:118-163](). The management of different index types is abstracted through the core interface and factory pattern.

Sources:
- [src/db/index/column/vector_column/engine_helper.hpp:28-138]()
- [src/include/zvec/core/interface/index_param_builders.h:118-163]()

---

## 3. CombinedVectorColumnIndexer

`CombinedVectorColumnIndexer` aggregates multiple `VectorColumnIndexer`s and manages vector search and fetch requests across them. This is used when a segment’s vector column is internally partitioned into blocks, each with its own `VectorColumnIndexer`.

### Construction & Search Process

- Receives a vector query and query parameters.
- Dispatches search to each underlying `VectorColumnIndexer` block.
- Adjusts document IDs by block offsets for unified segment-level ID space using an internal `BlockOffsetFilter`.
- Accumulates and merges results from all blocks using internal accumulators to sort and truncate by top-k.

### Fetch Process

- Dispatches fetch calls by document ID to the corresponding underlying block indexer.

Sources:
- [src/db/index/column/vector_column/combined_vector_column_indexer.cc:54-122]()

---

## 4. Scalar and Inverted Indexers (`InvertedColumnIndexer`)

While primarily focused on vector indexers, zvec supports scalar (inverted) indexers for exact-match or filtering operations on scalar columns.

Managed via `InvertedColumnIndexer` (defined in `inverted_column_indexer.h`), which:

- Represents indexes for scalar types like strings, ints, bools, and arrays [tests/db/index/column/inverted_column/inverted_column_indexer_empty_array_test.cc:61-125]().
- Is tightly coupled with RocksDB storage via `RocksdbContext` for on-disk persistent indexing [src/db/index/column/inverted_column/inverted_column_indexer.h:50-58]().
- Provides querying and filtering capabilities supporting operations like `EQ`, `NE`, `LIKE`, range operators, and multi-search (`CONTAIN_ANY`, `CONTAIN_ALL`) [src/db/index/column/inverted_column/inverted_column_indexer_search.cc:26-170](), [tests/db/index/column/inverted_column/inverted_column_indexer_string_test.cc:79-177]().

Sources:
- [src/db/index/column/inverted_column/inverted_column_indexer.h:50-58]()
- [src/db/index/column/inverted_column/inverted_column_indexer_search.cc:26-170]()
- [tests/db/index/column/inverted_column/inverted_column_indexer_empty_array_test.cc:61-125]()
- [tests/db/index/column/inverted_column/inverted_column_indexer_string_test.cc:79-177]()

---

## 5. Data Flow and Code-Space Integration

### Diagram: Schema to Core Index Mapping (Code Entity Space)

```mermaid
graph TD
  subgraph "DB Schema Space"
    FS["FieldSchema"]
    IP["IndexParams"]
  end
  subgraph "Column Indexer Layer"
    VCI["VectorColumnIndexer"]
    ICI["InvertedColumnIndexer"]
    CVCI["CombinedVectorColumnIndexer"]
  end
  subgraph "Core Engine Space"
    IF["IndexFactory"]
    IDX["core_interface::Index"]
    PEH["ProximaEngineHelper"]
  end

  FS --> IP
  IP --> VCI
  IP --> ICI
  VCI --> IDX
  CVCI --> VCI
  VCI --> PEH
  PEH --> IF
  IF --> IDX
```

*This diagram bridges natural language collection descriptions to specific code entities like `FieldSchema`, `VectorColumnIndexer`, `InvertedColumnIndexer`, `IndexFactory`, and `core_interface::Index`.*

Sources:
- [src/core/interface/index.cc:26-58]()
- [src/db/index/column/vector_column/engine_helper.hpp:28-138]()
- [src/db/index/column/inverted_column/inverted_column_indexer.h:50-58]()

---

## 6. Class Overview and Inheritance

### Diagram: Column Indexer Class Relationships

```mermaid
classDiagram
  class SegmentHelper{
    +Execute(task: SegmentTask::Ptr) : Status
  }
  class VectorColumnIndexer {
    +Open(read_options) : Status
    +Flush() : Status
    +Close() : Status
    +Destroy() : Status
    +Insert(vector_data, doc_id) : Status
    +Search(vector_data, query_params) : Result
    +Fetch(doc_id) : Result
  }
  class CombinedVectorColumnIndexer {
    +Search(vector_data, query_params) : Result
    +Fetch(doc_id) : Result
  }
  class InvertedColumnIndexer {
    +search(value, op) : InvertedSearchResult::Ptr
    +multi_search(values, op) : InvertedSearchResult::Ptr
    +insert(id, value) : Status
  }
  class FieldSchema {
    +index_params() : IndexParams::Ptr
    +is_sparse_vector() : bool
  }

  SegmentHelper --> VectorColumnIndexer
  SegmentHelper --> InvertedColumnIndexer
  VectorColumnIndexer <|-- CombinedVectorColumnIndexer
  VectorColumnIndexer --> FieldSchema
  CombinedVectorColumnIndexer --> VectorColumnIndexer
```

*This class diagram illustrates the key classes involved in column-level index management within `zvec_db` and their dependencies.*

Sources:
- [src/db/index/column/inverted_column/inverted_column_indexer.h:50-77]()
- [src/db/index/column/vector_column/combined_vector_column_indexer.h:33-42]()

---

### Sources

- `src/core/interface/index.cc`
- `src/db/index/column/inverted_column/inverted_column_indexer.h`
- `src/db/index/column/inverted_column/inverted_column_indexer_search.cc`
- `src/db/index/column/vector_column/engine_helper.hpp`
- `src/include/zvec/core/interface/index_param_builders.h`
- `tests/core/interface/index_interface_test.cc`
- `tests/db/index/column/inverted_column/inverted_column_indexer_empty_array_test.cc`
- `tests/db/index/column/inverted_column/inverted_column_indexer_string_test.cc`

---

# Page: Core Search Engine (zvec_core)

# Core Search Engine (zvec_core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/algorithm/flat/CMakeLists.txt](src/core/algorithm/flat/CMakeLists.txt)
- [src/core/algorithm/flat_sparse/CMakeLists.txt](src/core/algorithm/flat_sparse/CMakeLists.txt)
- [src/core/algorithm/hnsw/CMakeLists.txt](src/core/algorithm/hnsw/CMakeLists.txt)
- [src/core/algorithm/hnsw_sparse/CMakeLists.txt](src/core/algorithm/hnsw_sparse/CMakeLists.txt)
- [src/core/algorithm/ivf/CMakeLists.txt](src/core/algorithm/ivf/CMakeLists.txt)
- [src/core/algorithm/vamana/CMakeLists.txt](src/core/algorithm/vamana/CMakeLists.txt)
- [src/core/interface/index.cc](src/core/interface/index.cc)
- [src/core/interface/index_param.cc](src/core/interface/index_param.cc)
- [src/core/metric/CMakeLists.txt](src/core/metric/CMakeLists.txt)
- [src/core/mixed_reducer/CMakeLists.txt](src/core/mixed_reducer/CMakeLists.txt)
- [src/db/index/column/vector_column/engine_helper.hpp](src/db/index/column/vector_column/engine_helper.hpp)
- [src/include/zvec/core/interface/index_param.h](src/include/zvec/core/interface/index_param.h)
- [src/include/zvec/core/interface/index_param_builders.h](src/include/zvec/core/interface/index_param_builders.h)
- [tests/core/interface/index_interface_test.cc](tests/core/interface/index_interface_test.cc)

</details>



The `zvec_core` layer is the central C++ algorithmic foundation of the zvec vector database. It provides a unified, extensible framework for approximate nearest neighbor (ANN) search supporting a variety of index types, distance metrics, quantization schemes, and query refinement strategies. This modular design promotes flexibility via a plugin-based `IndexFactory` system that dynamically constructs diverse ANN index implementations and their components based on runtime parameters.

---

### System Architecture and Code Mapping

The core architecture connects high-level index interfaces with optimized search, quantization, and distance metric implementations. Key abstractions such as `zvec::core_interface::Index`, `zvec::core_interface::IndexFactory`, and `core::IndexMeta` orchestrate metric computations, vector transformations, and streaming search operations over various ANN algorithms.

Below is a diagram bridging natural language concepts to concrete code entities in `zvec_core`:

```mermaid
graph TD
    Title["System Architecture: Interface to Streamer Mapping"]
    subgraph "Interface Layer [src/include/zvec/core/interface/index.h]"
        IF["zvec::core_interface::IndexFactory"]
        IDX["zvec::core_interface::Index"]
    end

    subgraph "Algorithm Streamers [src/core/algorithm/]"
        HS["HnswStreamer"]
        IS["IVFStreamer"]
        FS["FlatStreamer"]
        VS["VamanaStreamer"]
        DAS["DiskAnnStreamer"]
        IRS["IvfRabitqStreamer"]
    end

    subgraph "Config & Metadata [src/include/zvec/core/interface/index_param.h]"
        IM["core::IndexMeta"]
        BP["zvec::core_interface::BaseIndexParam"]
    end

    subgraph "Math & Transformation [src/core/metric/]"
        MET["core::IndexMetric"]
        CONV["IndexConverter"]
        REF["IndexReformer"]
    end

    IDX -->|"acquire_context()"| HS
    IDX -->|"acquire_context()"| IS
    IDX -->|"acquire_context()"| FS
    IDX -->|"acquire_context()"| VS
    IDX -->|"acquire_context()"| DAS
    IDX -->|"acquire_context()"| IRS
    
    IF -->|"CreateAndInitIndex()"| IDX
    IDX -->|"uses"| IM
    IDX -->|"initializes"| MET
    IDX -->|"initializes"| CONV
    IDX -->|"initializes"| REF
```

This diagram illustrates how an `Index` instance corresponds to concrete streamer implementations, how `IndexFactory` creates these instances based on parameters, and how metrics, converters, and reformers are integrated for search operations.

Sources:
- [src/include/zvec/core/interface/index_param.h:35-37]()
- [src/include/zvec/core/interface/index_param.h:59-61]()
- [src/core/interface/index.cc:39-55]()
- [src/include/zvec/core/interface/index_param.h:66-77]()
- [tests/core/interface/index_interface_test.cc:27-55]()

---

### IndexFactory and Plugin System

At the heart of `zvec_core` lies the `IndexFactory`—a plugin registry that instantiates index types, metrics, converters, and reformers dynamically from `IndexMeta` and `BaseIndexParam` configurations.

- **Index Creation:**  
  Constructs concrete index implementations such as `HNSW`, `IVF`, `Flat`, `Vamana`, `DiskAnn`, and hybrid forms like `HNSWRabitq`. The supported index types are enumerated in `IndexType` ([src/include/zvec/core/interface/index_param.h:66-77]()) and are linked to builder/streamer classes. Configuration deserialization leverages JSON for runtime flexibility ([src/include/zvec/core/interface/index_param.h:110-130](), [tests/core/interface/index_interface_test.cc:136-155]()).

- **Metric Dispatch:**  
  Maps logical metric types (e.g., squared Euclidean, inner product, cosine) to specialized `IndexMetric` components that handle distance computations during search ([src/core/interface/index.cc:91-129]()).

- **Quantization Pipeline:**  
  Selects suitable converters and optional reformers to preprocess or compress vectors to optimize storage and performance. Supported quantizer types include FP16, Int8, Int4, RaBitQ, and uniform integer formats ([src/include/zvec/core/interface/index_param.h:89-108]()). Transformations are chosen based on metric and data type ([src/core/interface/index.cc:153-209]()).

For details on the factory registry, parameter building, and serialization formats, see [Index Framework and Factory](#4.0).

Sources:
- [src/include/zvec/core/interface/index_param.h:66-77]()
- [src/include/zvec/core/interface/index_param.h:89-108]()
- [src/include/zvec/core/interface/index_param.h:110-130]()
- [src/core/interface/index.cc:91-129]()
- [src/core/interface/index.cc:153-209]()
- [tests/core/interface/index_interface_test.cc:136-155]()

---

### Core Components Overview

- **IndexMeta:**  
  Encapsulates index metadata—for example, vector data type, dimension, metric type, and quantizer parameters. It serves as the main descriptor for initializing indexes ([src/include/zvec/core/interface/index_param.h:59-61]()).

- **Index Interface and Storage:**  
  `Index` is the abstract base class exposing lifecycle methods (`open`, `close`, `flush`), vector insertion/fetch, and the search API. Each `Index` uses an associated `IndexStreamer` encapsulating the underlying algorithm logic for ANN search. Various storage backends are supported, configured via `StorageOptions` ([src/include/zvec/core/interface/index_param.h:40-52]()).

- **External Vector Mode:**  
  Supports indexing modes where raw vectors aren't stored inside the index, but fetched live from an external vector provider source.

Sources:
- [src/include/zvec/core/interface/index_param.h:40-52]()
- [src/include/zvec/core/interface/index_param.h:59-61]()
- [src/include/zvec/core/interface/index.cc:83-89]()

---

### ANN Algorithm Families

`zvec_core` supports a broad spectrum of approximate nearest neighbor algorithms, letting users balance indexing time, memory, accuracy, and query speed:

| Algorithm Family | Type | Description | Child Page |
| :--------------- | :--- | :---------- | :---------- |
| **Flat** | Brute-force exact | Exact linear scan for small or ground-truth datasets | [Flat (Brute-Force) Index](#4.3) |
| **IVF** | Inverted-file clustering | Large-scale indexing with k-means centroids | [IVF and IVF-RaBitQ Indexes](#4.2) |
| **HNSW** | Graph-based proximity | High-accuracy ANN for dense and sparse vectors | [HNSW Index (Dense and Sparse)](#4.1) |
| **HNSW-RaBitQ** | Quantized hybrid graph | Combines RaBitQ quantization with HNSW search | [HNSW-RaBitQ Index](#4.4) |
| **IVF-RaBitQ** | Hybrid quantized IVF | IVF with integrated RaBitQ quantization | [IVF and IVF-RaBitQ Indexes](#4.2) |
| **Vamana (DiskANN)** | Disk-optimized graph ANN | Handles very large scale datasets with disk I/O | [Vamana (In-Memory DiskANN) Index](#4.5) |
| **DiskANN** | Disk-resident graph ANN | Optimized for disk-resident indexes with async I/O | [DiskANN Index and Async I/O](#4.6) |

Sources:
- [src/include/zvec/core/interface/index_param.h:66-77]()
- [tests/core/interface/index_interface_test.cc:130-134]()

---

### Search Execution and Thread Safety

Search queries are executed using an `IndexContext` which holds thread-local state and resources for query processing and result accumulation. The `Index` class manages these contexts via `acquire_context()`, caching them per thread for efficient reuse to minimize overhead and support safe concurrent queries ([src/core/interface/index.cc:37-58]()).

**Query Dispatch Workflow**

```mermaid
sequenceDiagram
    participant User as "User::Index::search()"
    participant IDX as "zvec::core_interface::Index"
    participant REF as "IndexReformer"
    participant STR as "core::IndexStreamer"
    participant MET as "core::IndexMetric"

    User->>IDX: search(query, params)
    IDX->>IDX: acquire_context()
    IDX->>REF: transform(query)
    IDX->>STR: search(transformed_query, context)
    STR->>MET: compute_distance()
    MET-->>STR: distance_scores
    STR-->>IDX: search results
    IDX-->>User: results
```

This interaction shows how queries are optionally transformed via reformers, dispatched to streamer layers which perform distance computations and neighbor retrieval, then results are returned.

Sources:
- [src/core/interface/index.cc:37-58]()

---

### Index Parameter Configuration

Index options and construction parameters use strongly-typed builder classes per algorithm family:

```mermaid
graph LR
    Title["Parameter Builders to Parameter Objects Mapping"]
    subgraph "Builders [src/include/zvec/core/interface/index_param_builders.h]"
        FPB["FlatIndexParamBuilder"]
        HPB["HNSWIndexParamBuilder"]
        IPB["IVFIndexParamBuilder"]
        VPB["VamanaIndexParamBuilder"]
        HRPB["HNSWRabitqIndexParamBuilder"]
        IRPB["IVFRabitqIndexParamBuilder"]
        DAPB["DiskAnnIndexParamBuilder"]
    end

    subgraph "Objects [src/include/zvec/core/interface/index_param.h]"
        FPO["FlatIndexParam"]
        HPO["HNSWIndexParam"]
        IPO["IVFIndexParam"]
        VPO["VamanaIndexParam"]
        HRPO["HNSWRabitqIndexParam"]
        IRPO["IVFRabitqIndexParam"]
        DAPO["DiskAnnIndexParam"]
    end

    FPB -->|"build()"| FPO
    HPB -->|"build()"| HPO
    IPB -->|"build()"| IPO
    VPB -->|"build()"| VPO
    HRPB -->|"build()"| HRPO
    IRPB -->|"build()"| IRPO
    DAPB -->|"build()"| DAPO

    FPO --|> BPO["BaseIndexParam"]
    HPO --|> BPO
    IPO --|> BPO
    VPO --|> BPO
    HRPO --|> BPO
    IRPO --|> BPO
    DAPO --|> BPO
```

These builders encapsulate configuration such as metric type, data type, dimension, quantization settings, and algorithm-specific options. For example, `IVFIndexParamBuilder` sets clustering iteration counts ([tests/core/interface/index_interface_test.cc:108-128]()), and `DiskAnnIndexParamBuilder` handles parameters like `max_degree` and `pq_chunk_num` ([tests/core/interface/index_interface_test.cc:136-155]()).

Sources:
- [src/include/zvec/core/interface/index_param_builders.h:32-189]()
- [src/include/zvec/core/interface/index_param.h:110-155]()
- [tests/core/interface/index_interface_test.cc:108-128]()
- [tests/core/interface/index_interface_test.cc:136-155]()

---

### Sub-Pages for Details

This overview page introduces key components and system design. For deep technical details on each algorithm and subsystem, consult the dedicated child pages:

- [Index Framework and Factory](#4.0) — IndexMeta serialization, builder/streamer/searcher abstractions, IndexFactory registry, param builders, storages, and index formats.
- [HNSW Index (Dense and Sparse)](#4.1) — HNSW graph construction and search specifics including sparse variants and pruning.
- [IVF and IVF-RaBitQ Indexes](#4.2) — Inverted-file index with centroid training, IVF-RaBitQ variant, and entity lifecycle.
- [Flat (Brute-Force) Index](#4.3) — Exact search implementations and buffer streaming.
- [HNSW-RaBitQ Index](#4.4) — Hybrid index with RaBitQ quantization and hardware dispatch.
- [Vamana (In-Memory DiskANN) Index](#4.5) — DiskANN-inspired graph ANN details, streaming entities and parameters.
- [DiskANN Index and Async I/O](#4.6) — Disk-resident DiskANN with PQ chunks and async IO backends.
- [Metrics and Quantization](#4.7) — Metric implementations and quantizer pipeline including converters and reformers.

Sources:
- [src/include/zvec/core/interface/index.h]()
- [src/include/zvec/core/interface/index_param.h]()
- [src/include/zvec/core/interface/index_param_builders.h]()

---

# Page: Index Framework and Factory

# Index Framework and Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/algorithm/hnsw/hnsw_entity.h](src/core/algorithm/hnsw/hnsw_entity.h)
- [src/core/algorithm/hnsw/hnsw_streamer_entity.cc](src/core/algorithm/hnsw/hnsw_streamer_entity.cc)
- [src/core/algorithm/hnsw/hnsw_streamer_entity.h](src/core/algorithm/hnsw/hnsw_streamer_entity.h)
- [src/core/framework/index_helper.cc](src/core/framework/index_helper.cc)
- [src/core/framework/index_mapping.cc](src/core/framework/index_mapping.cc)
- [src/core/interface/index.cc](src/core/interface/index.cc)
- [src/core/interface/index_param.cc](src/core/interface/index_param.cc)
- [src/core/utility/buffer_storage.cc](src/core/utility/buffer_storage.cc)
- [src/core/utility/file_dumper.cc](src/core/utility/file_dumper.cc)
- [src/core/utility/file_read_storage.cc](src/core/utility/file_read_storage.cc)
- [src/core/utility/memory_dumper.cc](src/core/utility/memory_dumper.cc)
- [src/core/utility/mmap_file_storage.cc](src/core/utility/mmap_file_storage.cc)
- [src/db/index/column/vector_column/engine_helper.hpp](src/db/index/column/vector_column/engine_helper.hpp)
- [src/include/zvec/core/framework/index_format.h](src/include/zvec/core/framework/index_format.h)
- [src/include/zvec/core/framework/index_mapping.h](src/include/zvec/core/framework/index_mapping.h)
- [src/include/zvec/core/framework/index_runner.h](src/include/zvec/core/framework/index_runner.h)
- [src/include/zvec/core/framework/index_storage.h](src/include/zvec/core/framework/index_storage.h)
- [src/include/zvec/core/framework/index_unpacker.h](src/include/zvec/core/framework/index_unpacker.h)
- [src/include/zvec/core/interface/index_param.h](src/include/zvec/core/interface/index_param.h)
- [src/include/zvec/core/interface/index_param_builders.h](src/include/zvec/core/interface/index_param_builders.h)
- [tests/core/interface/index_interface_test.cc](tests/core/interface/index_interface_test.cc)
- [tools/core/helper.h](tools/core/helper.h)
- [tools/core/recall.cc](tools/core/recall.cc)

</details>



This page provides an in-depth technical overview of the **Index Framework and Factory** in the zvec core search engine layer (`zvec_core`). It covers the key abstractions that enable flexible and extensible index building, streaming, searching, and lifecycle management. This includes detailed explanations of **IndexMeta serialization**, the **IndexBuilder/IndexStreamer/IndexSearcher/IndexFlow** abstractions, the **IndexFactory** registry mechanism, parameter builder patterns, storage/dumper interfaces, and index mapping and format handlers.

---

## Purpose and Scope

The zvec index framework serves as the foundational plugin architecture that enables the various vector and full-text search (FTS) algorithms to integrate seamlessly into the zvec database layer. It abstracts away common concerns in index lifecycle management such as metadata serialization, parameterization, storage access, and execution flow, enabling algorithm implementations to focus on their core logic.

This page describes the key components involved in the index system:
- **IndexMeta** and its serialization format that describe index properties and metadata.
- Abstract base classes for the key interfaces: **IndexBuilder**, **IndexStreamer**, **IndexSearcher**, and **IndexFlow**.
- Centralized **IndexFactory** registry pattern that manages index algorithm plugins and creation.
- The **parameter builder** classes for type-safe, fluent construction of index parameters (`[src/include/zvec/core/interface/index_param_builders.h:31-116]()`).
- Implementation of **storage** and **dumper** abstractions which decouple index storage from the filesystem or in-memory buffers (`[src/include/zvec/core/framework/index_storage.h:28-202]()`).
- General indexing format and mapping schemas employed by various index types (`[src/core/framework/index_mapping.cc:90-134]()`).

---

## 1. IndexMeta: Metadata Representation and Serialization

The `IndexMeta` class encapsulates all necessary metadata required to describe an index instance. This metadata spans:
- Vector meta info such as meta type (dense/sparse), data type (`DataType::DT_FP32`, etc.), dimension, and major order.
- Metric function details, including metric name (`SquaredEuclidean`, `Cosine`, etc.) and revision numbers (`[src/core/interface/index.cc:91-129]()`).
- Names and revision version numbers for associated algorithmic components like converter, reformer, quantizer, trainer, builder, reducer, searcher, and streamer.
- Configuration parameters for all these components, represented as structured `ailego::Params`.
- Arbitrary attribute key-value pairs for additional extensibility.

`IndexMeta` supports copy and move semantics and includes constructors for configuring the basic vector properties and metric. Serialization and deserialization of `IndexMeta` objects to/from storage are handled via helper functions (`[src/core/algorithm/hnsw/hnsw_streamer_entity.cc:148-156]()`) which ensure consistent persistence of index metadata inside persistent index files.

```mermaid
classDiagram
    class IndexMeta {
        +enum MetaType { MT_UNDEFINED, MT_DENSE, MT_SPARSE }
        +enum DataType { DT_UNDEFINED, DT_FP16, DT_FP32, ... }
        +enum MajorOrder { MO_UNDEFINED, MO_ROW, MO_COLUMN }
        +MetaType meta_type_
        +DataType data_type_
        +uint32_t dimension_
        +MajorOrder major_order_
        +string metric_name_
        +uint32_t metric_revision_
        +ailego::Params metric_params_
        +void set_meta(DataType, uint32_t)
        +void set_metric(string name, uint32_t revision, Params params)
    }
```
Sources: [src/include/zvec/core/framework/index_meta.h:23-181]()

---

## 2. Core Index Abstractions

zvec uses a modular interface-based approach to represent different stages in the lifecycle of index data and operation. The key interface classes in the framework are:

### 2.1. IndexBuilder
- Responsible for building an index from vector data (`[tests/core/interface/index_interface_test.cc:110-128]()`).
- Typically instantiated during offline index creation phases.
- Receives vectors via an `IndexProvider` interface and organizes internal data structures.
- Supports build lifecycle APIs such as `train()`, `build()`, and `flush()`.
- Emits persistent index files via `IndexDumper`.

### 2.2. IndexStreamer
- Responsible for loading index data from persistent storage for online querying.
- Supports initialization with optional quantizers and providers.
- Exposes lifecycle APIs like `init()`, `open()`, `flush()`, and `close()`.
- Maintains `IndexMeta` for the loaded index (`[src/core/algorithm/hnsw/hnsw_streamer_entity.h:148-156]()`).
- `HnswStreamerEntity` is a concrete implementation for HNSW, managing vector data, primary keys, and node neighbors under storage modes like `kMmap`, `kBufferPool`, `kContiguous`, and `kExternal` (`[src/core/algorithm/hnsw/hnsw_streamer_entity.h:39-44]()`).

### 2.3. IndexSearcher
- Implements the query/search interface on indices.
- Provides functions to execute approximate nearest neighbor or similarity searches given query vectors and query parameters (`[src/core/interface/index.cc:42-58]()`).
- Returns structured results with top-k nearest neighbors.

### 2.4. IndexFlow
- Higher-level orchestration class that manages the overall flow between builders, streamers, reducers, and searchers for end-to-end index lifecycle operations (`[src/include/zvec/core/framework/index_runner.h:52-239]()`).

```mermaid
classDiagram
    class IndexBuilder {
        +int train()
        +int build()
        +int flush()
    }
    class IndexStreamer {
        +int init(IndexMeta, Params)
        +int open(IndexStorage)
        +int flush(uint64_t)
        +int close()
        +IndexMeta meta()
    }
    class IndexSearcher {
        +int search(VectorData, BaseIndexQueryParam, SearchResult)
    }
    class IndexFlow {
        +manages builders, streamers, searchers
    }
    class HnswStreamerEntity {
        +HnswStorageMode storage_mode()
        +int init(size_t max_doc_cnt)
        +int open(IndexStorage, uint64_t, bool)
        +int set_index_meta(const IndexMeta&)
        +int get_index_meta(IndexMeta*)
    }

    IndexStreamer <|-- HnswStreamerEntity
    IndexStreamer --> IndexMeta
    IndexStreamer --> IndexStorage
    IndexBuilder --> IndexProvider
    IndexFlow --> IndexBuilder
    IndexFlow --> IndexStreamer
    IndexFlow --> IndexSearcher
```
Sources: [src/include/zvec/core/framework/index_streamer.h:29-70](), [src/include/zvec/core/interface/index.h:109-200](), [src/core/algorithm/hnsw/hnsw_streamer_entity.h:39-44]()

---

## 3. IndexFactory: Registry and Object Creation

The **IndexFactory** is a central registry responsible for managing the lifecycle of index algorithm plugins. Its key responsibilities include:
- Registering index implementations by string identifier names and corresponding factory functions.
- Providing factory functions to create instances of `IndexBuilder`, `IndexStreamer`, `IndexSearcher`, and other index interfaces by name.
- Enabling dynamic extensibility and plugin loading through a uniform interface.
- Concealing implementation details from higher-level database components (`[src/core/interface/index.cc:134-150]()`).

Sources: [src/core/framework/index_factory.cc](), [src/core/framework/index_factory.h]()

---

## 4. Parameter Builders: Fluent API for Index Parameters

The framework defines a system of **parameter builder classes** supporting type-safe, fluent construction of index parameters (`[src/include/zvec/core/interface/index_param_builders.h:31-116]()`). 

Concrete builder subclasses include:
- `FlatIndexParamBuilder` (`[src/include/zvec/core/interface/index_param_builders.h:118-133]()`)
- `IVFIndexParamBuilder` (`[src/include/zvec/core/interface/index_param_builders.h:135-163]()`)
- `HNSWIndexParamBuilder` (`[src/include/zvec/core/interface/index_param_builders.h:165-189]()`)

```cpp
auto param = HNSWIndexParamBuilder()
                 .with_dimension(128)
                 .with_metric_type(MetricType::kCosine)
                 .with_m(16)
                 .with_ef_construction(200)
                 .build();
```
Sources: [src/include/zvec/core/interface/index_param_builders.h:31-189](), [src/core/interface/index_param.cc]()

---

## 5. IndexStorage and Dumper Abstractions

### 5.1. IndexStorage
- Abstracts the backing storage for index data, supporting multiple segment management (`[src/include/zvec/core/framework/index_storage.h:28-42]()`).
- Supports memory blocks backed by memory-mapping (`MBT_MMAP`), buffer pools (`MBT_BUFFERPOOL`), or heap allocations (`MBT_HEAP_SCRATCH`), handling safe deep copies and reference counting (`[src/include/zvec/core/framework/index_storage.h:36-108]()`).
- `BufferStorage` implements a buffer pool where `WrappedSegment` manages lock-free reads of `data_size` and `padding_size` (`[src/core/utility/buffer_storage.cc:90-134]`).

### 5.2. IndexDumper
- Represents an output sink for index data when dumping index files (`[src/core/algorithm/hnsw/hnsw_streamer_entity.h:95-97]()`).
- Concrete implementations include `FileDumper` and `MemoryDumper`.

Sources: [src/include/zvec/core/framework/index_storage.h:28-202](), [src/core/utility/buffer_storage.cc:90-181]()

---

## 6. Index Mapping and Index Format

- `IndexMapping` classes manage how segments and fields are arranged in storage, handling opening existing index files or creating new ones (`[src/core/framework/index_mapping.cc:90-134]()`).
- `IndexFormat::MetaHeader` and `IndexFormat::MetaFooter` define the layout for metadata within the index file, including sizes, offsets, and CRC checks (`[src/core/framework/index_mapping.cc:61-88]()`).

Sources: [src/core/framework/index_mapping.cc](), [src/core/framework/index_format.h]()

---

## 7. Data Flow and Component Interaction

### Diagram: Natural Language to Code Entity Mapping
```mermaid
flowchart TB
    NLCollection["NaturalLanguageCollection"]
    NLIndex["NaturalLanguageIndex"]
    NLBuild["NaturalLanguageBuildTrain"]
    NLQuery["NaturalLanguageQuerySearch"]
    NLStorage["NaturalLanguageIndexStorage"]

    CE_IndexMeta["CodeEntityIndexMeta"]
    CE_IndexFactory["CodeEntityIndexFactory"]
    CE_IndexBuilder["CodeEntityIndexBuilder"]
    CE_IndexStreamer["CodeEntityIndexStreamer"]
    CE_IndexSearcher["CodeEntityIndexSearcher"]
    CE_IndexStorage["CodeEntityIndexStorage"]
    CE_IndexDumper["CodeEntityIndexDumper"]
    CE_ParamBuilder["CodeEntityParamBuilders"]

    NLCollection --> NLIndex
    NLIndex --> NLBuild
    NLIndex --> NLQuery
    NLIndex --> NLStorage

    NLBuild --> CE_IndexBuilder
    NLQuery --> CE_IndexSearcher
    NLStorage --> CE_IndexStorage
    NLBuild --> CE_IndexStreamer
    NLIndex --> CE_IndexMeta
    NLIndex --> CE_IndexFactory
    CE_IndexMeta --> CE_ParamBuilder
    CE_IndexFactory --> CE_IndexBuilder
    CE_IndexFactory --> CE_IndexStreamer
    CE_IndexFactory --> CE_IndexSearcher
    CE_IndexBuilder --> CE_IndexDumper
    CE_IndexStreamer --> CE_IndexStorage
```
Sources: [src/include/zvec/core/framework/index_meta.h:23-181](), [src/core/framework/index_factory.cc]()

### Diagram: Key Classes and File Locations in Codebase
```mermaid
classDiagram
    class IndexMeta {
        +meta_type_, data_type_, dimension_
    }
    class IndexFactory {
        +register_index(name, creator)
    }
    class IndexBuilder
    class IndexStreamer
    class IndexSearcher
    class IndexStorage
    class IndexDumper
    class HnswStreamerEntity {
        +HnswStorageMode storage_mode()
    }
    class BufferStorage {
        +size_t data_size()
    }
    class IndexMapping {
        +int open(const std::string&, bool, bool)
    }

    IndexFactory <|-- IndexBuilder
    IndexFactory <|-- IndexStreamer
    IndexBuilder --> IndexDumper
    IndexStreamer --> IndexStorage
    IndexStreamer <|-- HnswStreamerEntity
    IndexStorage <|-- BufferStorage
    IndexMapping ..> IndexStorage

    note for IndexMeta "src/include/zvec/core/framework/index_meta.h"
    note for IndexFactory "src/core/framework/index_factory.cc"
    note for IndexBuilder "src/include/zvec/core/framework/index_builder.h"
    note for IndexStreamer "src/include/zvec/core/framework/index_streamer.h"
    note for IndexStorage "src/include/zvec/core/framework/index_storage.h"
    note for HnswStreamerEntity "src/core/algorithm/hnsw/hnsw_streamer_entity.h"
    note for BufferStorage "src/core/utility/buffer_storage.cc"
    note for IndexMapping "src/core/framework/index_mapping.cc"
```
Sources: [src/include/zvec/core/framework/index_meta.h:23-181](), [src/include/zvec/core/framework/index_storage.h:28-202](), [src/core/utility/buffer_storage.cc:90-181]()

---

# Page: HNSW Index (Dense and Sparse)

# HNSW Index (Dense and Sparse)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ailego/math/norm2_matrix.h](src/ailego/math/norm2_matrix.h)
- [src/core/algorithm/cluster/multi_chunk_cluster.cc](src/core/algorithm/cluster/multi_chunk_cluster.cc)
- [src/core/algorithm/cluster/multi_chunk_cluster.h](src/core/algorithm/cluster/multi_chunk_cluster.h)
- [src/core/algorithm/diskann/diskann_builder.cc](src/core/algorithm/diskann/diskann_builder.cc)
- [src/core/algorithm/diskann/diskann_builder_entity.h](src/core/algorithm/diskann/diskann_builder_entity.h)
- [src/core/algorithm/diskann/diskann_dist_calculator.h](src/core/algorithm/diskann/diskann_dist_calculator.h)
- [src/core/algorithm/hnsw/hnsw_algorithm.cc](src/core/algorithm/hnsw/hnsw_algorithm.cc)
- [src/core/algorithm/hnsw/hnsw_chunk.cc](src/core/algorithm/hnsw/hnsw_chunk.cc)
- [src/core/algorithm/hnsw/hnsw_chunk.h](src/core/algorithm/hnsw/hnsw_chunk.h)
- [src/core/algorithm/hnsw/hnsw_context.cc](src/core/algorithm/hnsw/hnsw_context.cc)
- [src/core/algorithm/hnsw/hnsw_context.h](src/core/algorithm/hnsw/hnsw_context.h)
- [src/core/algorithm/hnsw/hnsw_dist_calculator.h](src/core/algorithm/hnsw/hnsw_dist_calculator.h)
- [src/core/algorithm/hnsw/hnsw_streamer.cc](src/core/algorithm/hnsw/hnsw_streamer.cc)
- [src/core/algorithm/hnsw/hnsw_streamer.h](src/core/algorithm/hnsw/hnsw_streamer.h)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer.h](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer.h)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_builder.cc](src/core/algorithm/hnsw_sparse/hnsw_sparse_builder.cc)
- [src/core/interface/indexes/hnsw_index.cc](src/core/interface/indexes/hnsw_index.cc)
- [src/include/zvec/core/framework/index_segment_storage.h](src/include/zvec/core/framework/index_segment_storage.h)
- [tests/ailego/math/mips_euclidean_distance_matrix_fp32_test.cc](tests/ailego/math/mips_euclidean_distance_matrix_fp32_test.cc)
- [tests/ailego/math/mips_euclidean_distance_matrix_int4_test.cc](tests/ailego/math/mips_euclidean_distance_matrix_int4_test.cc)
- [tests/ailego/math/mips_euclidean_distance_matrix_int8_test.cc](tests/ailego/math/mips_euclidean_distance_matrix_int8_test.cc)
- [tests/core/algorithm/diskann/diskann_builder_test.cc](tests/core/algorithm/diskann/diskann_builder_test.cc)
- [tests/core/algorithm/hnsw/hnsw_streamer_test.cc](tests/core/algorithm/hnsw/hnsw_streamer_test.cc)
- [tests/core/algorithm/hnsw_sparse/hnsw_sparse_streamer_test.cc](tests/core/algorithm/hnsw_sparse/hnsw_sparse_streamer_test.cc)

</details>



## Purpose and Scope
This wiki page provides a comprehensive technical reference for the Hierarchical Navigable Small World (HNSW) index implementations in `zvec`, covering both dense and sparse variants. The scope includes streamer and builder classes, core entity models, thread-safe search contexts, chunk management, distance calculation engines, graph construction parameters, and concurrency isolation patterns.

---

## 1. Overview and Architecture

HNSW implements a multi-layered proximity graph where each node is connected to a fixed number of neighbors on each layer. Nodes appear on level 0 and above, with higher layers containing fewer nodes. This layered layout yields logarithmic complexity for approximate nearest neighbor (ANN) search, starting at the highest layer entry point and descending toward layer 0.

The codebase implements two distinct HNSW variants:
- **Dense HNSW**: Designed for dense continuous vector representations [src/core/interface/indexes/hnsw_index.cc:103-131](). Core classes include `core::HnswStreamer` [src/core/algorithm/hnsw/hnsw_streamer.h:25-30](), `core::HnswBuilder`, `core::HnswEntity` [src/core/algorithm/hnsw/hnsw_context.h:39-40](), `core::HnswChunk`, and `core::HnswContext` [src/core/algorithm/hnsw/hnsw_context.h:26-36]().
- **Sparse HNSW**: Tailored for high-dimensional sparse vector spaces [src/core/interface/indexes/hnsw_index.cc:83-102]() with specialized distance metrics [tests/core/algorithm/hnsw_sparse/hnsw_sparse_streamer_test.cc:90-94](), managed via `core::HnswSparseStreamer` [tests/core/algorithm/hnsw_sparse/hnsw_sparse_streamer_test.cc:103-105]() and `core::HnswSparseEntity` [src/core/algorithm/hnsw_sparse/hnsw_sparse_builder.cc:35-36]().

### Component Architecture & Code Mapping

The following diagram bridges the high-level natural language concepts to the concrete C++ class hierarchy within `zvec_core`:

```mermaid
graph TD
  subgraph "User Interface / Index Surface"
  HNSWIndex["core_interface::HNSWIndex"]
  HnswStreamer["core::HnswStreamer"]
  HnswBuilder["core::HnswBuilder"]
  end
  subgraph "Algorithm & Context Space"
  HnswAlgorithm["core::HnswAlgorithm<EntityType>"]
  HnswContext["core::HnswContext"]
  HnswDistCalculator["core::HnswDistCalculator"]
  end
  subgraph "Graph Entity & Chunk Storage"
  HnswEntity["core::HnswEntity / HnswStreamerEntity"]
  HnswChunk["core::HnswChunk"]
  end

  HNSWIndex -->|"delegates to"| HnswStreamer
  HnswStreamer -->|"invokes"| HnswAlgorithm
  HnswStreamer -->|"creates"| HnswContext
  HnswContext -->|"contains"| HnswDistCalculator
  HnswAlgorithm -->|"operates on"| HnswContext
  HnswAlgorithm -->|"mutates/reads"| HnswEntity
  HnswEntity -->|"manages blocks via"| HnswChunk
```
_Sources:_  
[src/core/interface/indexes/hnsw_index.cc:26-143]()  
[src/core/algorithm/hnsw/hnsw_streamer.h:25-30]()  
[src/core/algorithm/hnsw/hnsw_context.h:26-40]()  
[src/core/algorithm/hnsw/hnsw_algorithm.cc:20-108]()

---

## 2. Graph Construction and Key Parameters

### Configuration Parameters

The HNSW implementation accepts a variety of configuration parameters during initialization (`init()`), which govern graph density, search accuracy, and memory utilization [src/core/algorithm/hnsw/hnsw_streamer.cc:36-76]():

| Parameter Key | Description | Default / Validated Range |
|---|---|---|
| `proxima.hnsw.streamer.ef_construction` | Size of the candidate list during graph construction. | Default set via `HnswEntity::kDefaultEfConstruction` [src/core/algorithm/hnsw/hnsw_streamer.cc:91-93]() |
| `proxima.hnsw.streamer.max_neighbor_count` | Maximum upper layer neighbor count ($M$). | Default 32, bounded by `kMaxNeighborCnt` [src/core/algorithm/hnsw/hnsw_streamer.cc:94-102]() |
| `proxima.hnsw.streamer.l0_max_neighbor_count_multiplier` | Multiplier for base layer ($L0$) neighbor capacity. | Multiplied with upper neighbor count [src/core/algorithm/hnsw/hnsw_streamer.cc:43-45]() |
| `proxima.hnsw.streamer.scaling_factor` | Controls probabilistic level assignment distribution. | Range [5, 1000] [src/core/algorithm/hnsw/hnsw_streamer.cc:128-132]() |
| `proxima.hnsw.streamer.ef` | Candidate list size during search queries. | Default `HnswEntity::kDefaultEf` [src/core/algorithm/hnsw/hnsw_streamer.cc:88-90]() |
| `proxima.hnsw.streamer.brute_force_threshold` | Document count threshold below which search falls back to linear scan. | Checked during query planning / execution [src/core/algorithm/hnsw/hnsw_streamer.cc:61]() |
| `proxima.hnsw.streamer.chunk_size` | Chunk allocation size for vector and graph blocks. | Bounded by `kMaxChunkSize` [src/core/algorithm/hnsw/hnsw_streamer.cc:66-158]() |

### Parameter Initialization and Validation

Parameters are parsed from `ailego::Params` inside `HnswStreamer::init()` [src/core/algorithm/hnsw/hnsw_streamer.cc:36-76](). Strict bounds checking is enforced:
- `ef_` and `ef_construction_` default to pre-defined constants if zero [src/core/algorithm/hnsw/hnsw_streamer.cc:88-93]().
- `upper_max_neighbor_cnt_` and `l0_max_neighbor_cnt_` are checked against hard limits [src/core/algorithm/hnsw/hnsw_streamer.cc:94-110]().
- Scaling factor and scan ratios are validated against valid numeric domains [src/core/algorithm/hnsw/hnsw_streamer.cc:119-138]().

_Sources:_  
[src/core/algorithm/hnsw/hnsw_streamer.cc:36-166]()  
[src/core/interface/indexes/hnsw_index.cc:76-143]()

---

## 3. Core Search Execution and Distance Calculators

### Search Data Flow

The search traversal executed by `HnswAlgorithm` coordinates distance calculations and heap management across layers:

```mermaid
sequenceDiagram
  participant Caller as core_interface::HNSWIndex
  participant Streamer as core::HnswStreamer
  participant Context as core::HnswContext
  participant Algorithm as core::HnswAlgorithm<EntityType>
  participant Calc as core::HnswDistCalculator

  Caller->>Streamer: search_impl(query, qmeta, context)
  Streamer->>Algorithm: search(context)
  Algorithm->>Context: dist_calculator()
  loop Upper Layers (maxLevel down to 1)
    Algorithm->>Calc: dist(entry_point)
    Calc-->>Algorithm: distance score
    Algorithm->>Algorithm: select_entry_point(...)
  end
  loop Layer 0 Search
    Algorithm->>Context: search_heap / dispatch_search_neighbors()
    Context->>Calc: batch_dist(neighbor_vectors)
    Calc-->>Context: evaluated batch distances
  end
  Algorithm->>Context: topk_to_result()
  Streamer-->>Caller: returns IndexDocumentList
```
_Sources:_  
[src/core/algorithm/hnsw/hnsw_algorithm.cc:73-108]()  
[src/core/algorithm/hnsw/hnsw_algorithm.cc:110-185]()

### Distance Calculators (`HnswDistCalculator`)
`HnswDistCalculator` encapsulates distance computation logic (`dc_` inside `HnswContext`) [src/core/algorithm/hnsw/hnsw_context.h:21-25](). It binds the query vector, index metadata, and metric instance [src/core/algorithm/hnsw/hnsw_context.cc:21-29]() to evaluate batch distances (`batch_dist`) against candidate node memory blocks or external vector providers [src/core/algorithm/hnsw/hnsw_algorithm.cc:130-167]().

_Sources:_  
[src/core/algorithm/hnsw/hnsw_context.h:21-29]()  
[src/core/algorithm/hnsw/hnsw_context.cc:21-30]()  
[src/core/algorithm/hnsw/hnsw_algorithm.cc:110-185]()

---

## 4. Thread-Safe Search via Context Cloning

To achieve lock-free concurrent search, `zvec` decouples execution state from the shared index entity:
- **`HnswContext`**: Each search thread acquires or creates an isolated `HnswContext` instance via `streamer->create_context()` [tests/core/algorithm/hnsw/hnsw_streamer_test.cc:103]().
- **State Isolation**: The context encapsulates the search heap (`TopkHeap`), visit filter (`VisitFilter`), distance calculator (`HnswDistCalculator`), and result buffers [src/core/algorithm/hnsw/hnsw_context.h:26-70]().
- **Entity Clones**: The underlying `HnswStreamerEntity` provides thread-safe pointer access and views, allowing multiple contexts to traverse the graph concurrently without mutex contention on read paths.

_Sources:_  
[src/core/algorithm/hnsw/hnsw_context.h:26-92]()  
[src/core/algorithm/hnsw/hnsw_context.cc:35-89]()  
[tests/core/algorithm/hnsw/hnsw_streamer_test.cc:103-117]()

---

## 5. Sparse HNSW Implementation

Sparse HNSW adapts the graph structure and search algorithms for high-dimensional sparse vectors [tests/core/algorithm/hnsw_sparse/hnsw_sparse_streamer_test.cc:90-95]():
- **Classes**: `HnswSparseStreamer`, `HnswSparseEntity`, `HnswSparseContext`, and `HnswSparseAlgorithm` [src/core/algorithm/hnsw_sparse/hnsw_sparse_builder.cc:35-136]().
- **Distance Metrics**: Integrates specialized sparse metrics (e.g., `InnerProductSparse`) [tests/core/algorithm/hnsw_sparse/hnsw_sparse_streamer_test.cc:93]() that operate efficiently on index-value pairs.
- **Builder Integration**: `HnswSparseBuilder` initializes sparse memory quotas, pruning multipliers, and thread counts [src/core/algorithm/hnsw_sparse/hnsw_sparse_builder.cc:38-124]().

_Sources:_  
[src/core/algorithm/hnsw_sparse/hnsw_sparse_builder.cc:27-149]()  
[tests/core/algorithm/hnsw_sparse/hnsw_sparse_streamer_test.cc:102-125]()

---

## 6. Storage, Memory Blocks, and Chunks

`HnswEntity` and its chunk-based manager handle vector and neighbor storage across multiple backend storage modes [src/core/interface/indexes/hnsw_index.cc:26-46]():
- **Storage Modes**:
  - `HnswStorageMode::kMmap`: Read-only memory-mapped file storage [src/core/interface/indexes/hnsw_index.cc:36-37]().
  - `HnswStorageMode::kBufferPool`: Managed buffer pool storage with reference counting [src/core/interface/indexes/hnsw_index.cc:38-39]().
  - `HnswStorageMode::kContiguous`: Single contiguous memory allocation [src/core/interface/indexes/hnsw_index.cc:40-41]().
  - `HnswStorageMode::kExternal`: External vector provider integration via `VectorSource` [src/core/interface/indexes/hnsw_index.cc:42-43]().
- **Chunk Management**: `HnswChunk` divides vector records and adjacency lists into fixed-size segments, optimizing memory locality and reducing fragmentation during dynamic insertions and traversal.

_Sources:_  
[src/core/interface/indexes/hnsw_index.cc:26-46]()  
[src/core/algorithm/hnsw/hnsw_streamer.h:81-89]()

---

# Page: IVF and IVF-RaBitQ Indexes

# IVF and IVF-RaBitQ Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ailego/algorithm/kmeans.h](src/ailego/algorithm/kmeans.h)
- [src/ailego/algorithm/lloyd_cluster.h](src/ailego/algorithm/lloyd_cluster.h)
- [src/ailego/math/distance.h](src/ailego/math/distance.h)
- [src/ailego/math/distance_matrix.h](src/ailego/math/distance_matrix.h)
- [src/ailego/math/mips_euclidean_distance_matrix.h](src/ailego/math/mips_euclidean_distance_matrix.h)
- [src/core/algorithm/cluster/opt_kmeans_cluster.cc](src/core/algorithm/cluster/opt_kmeans_cluster.cc)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_context.h](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_context.h)
- [src/core/algorithm/ivf/ivf_dumper.cc](src/core/algorithm/ivf/ivf_dumper.cc)
- [src/core/algorithm/ivf/ivf_entity.cc](src/core/algorithm/ivf/ivf_entity.cc)
- [src/core/algorithm/ivf/ivf_entity.h](src/core/algorithm/ivf/ivf_entity.h)
- [src/core/algorithm/ivf/ivf_index_provider.h](src/core/algorithm/ivf/ivf_index_provider.h)
- [src/core/algorithm/ivf/ivf_params.h](src/core/algorithm/ivf/ivf_params.h)
- [src/core/algorithm/ivf/ivf_searcher.cc](src/core/algorithm/ivf/ivf_searcher.cc)
- [src/core/algorithm/ivf/ivf_searcher_context.h](src/core/algorithm/ivf/ivf_searcher_context.h)
- [src/core/algorithm/ivf/ivf_streamer.cc](src/core/algorithm/ivf/ivf_streamer.cc)
- [src/core/interface/indexes/hnsw_rabitq_index.cc](src/core/interface/indexes/hnsw_rabitq_index.cc)
- [src/core/interface/indexes/ivf_index.cc](src/core/interface/indexes/ivf_index.cc)
- [src/core/metric/euclidean_metric.cc](src/core/metric/euclidean_metric.cc)
- [src/core/quantizer/binary_converter.cc](src/core/quantizer/binary_converter.cc)
- [tests/ailego/algorithm/kmeans_test.cc](tests/ailego/algorithm/kmeans_test.cc)
- [tests/ailego/io/file_test.cc](tests/ailego/io/file_test.cc)
- [tests/ailego/math/euclidean_distance_matrix_fp16_test.cc](tests/ailego/math/euclidean_distance_matrix_fp16_test.cc)
- [tests/core/algorithm/cluster/opt_kmeans_cluster_test.cc](tests/core/algorithm/cluster/opt_kmeans_cluster_test.cc)
- [tests/core/algorithm/flat/flat_builder_test.cc](tests/core/algorithm/flat/flat_builder_test.cc)
- [tests/core/algorithm/ivf/ivf_builder_test.cc](tests/core/algorithm/ivf/ivf_builder_test.cc)
- [tests/core/algorithm/ivf/ivf_searcher_test.cc](tests/core/algorithm/ivf/ivf_searcher_test.cc)
- [tests/db/index/utils/utils.cc](tests/db/index/utils/utils.cc)
- [tools/core/index_meta_helper.h](tools/core/index_meta_helper.h)

</details>



This page covers the implementation details of the Inverted File (IVF) index and its variant IVF-RaBitQ in the `zvec` core search engine (`zvec_core`). These indexes provide scalable Approximate Nearest Neighbor (ANN) search by partitioning vector space into multiple cells, enabling efficient search via coarse quantization and refined vector scanning.

---

## 1. Overview and Architecture

The IVF index implements a two-level quantization scheme:

1. **Coarse Quantizer (Centroids)** — The vector space is partitioned into `n_list` Voronoi cells, each represented by a centroid.
2. **Inverted Lists** — Each cell maintains a list of vectors assigned to that centroid, enabling selective search in a subset of lists.

During query execution, the nearest centroids to the query vector are identified (`n_probe` parameter controls how many), then the corresponding inverted lists of vectors are scanned for candidate neighbors.

The IVF-RaBitQ variant extends IVF by incorporating RaBitQ quantization on the residuals, combining efficient indexing with a lower memory footprint and faster search performance.

### IVF Architecture and Code Mapping

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["CentroidTrainingAndClustering"]
    B["OfflineIndexBuilding"]
    C["QueryTimeVectorSearch"]
    D["CoarseQuantization"]
  end

  subgraph "CodeEntitySpace"
    A --> E["OptKMeansCluster\n(src/core/algorithm/cluster/opt_kmeans_cluster.cc)"]
    B --> F["IVFBuilder\n(tests/core/algorithm/ivf/ivf_builder_test.cc)"]
    C --> G["IVFSearcher\n(src/core/algorithm/ivf/ivf_searcher_test.cc)"]
    D --> H["IVFCentroidIndex\n(src/core/algorithm/ivf/ivf_centroid_index.h)"]
  end
```
Sources: [src/core/algorithm/cluster/opt_kmeans_cluster.cc:20-132](), [tests/core/algorithm/ivf/ivf_searcher_test.cc:20-132](), [src/core/algorithm/ivf/ivf_centroid_index.h:10-40]()

---

## 2. Centroid Training via KMeans and Stratified Clustering

To create the coarse quantizer, `zvec` trains centroids on dataset vectors using optimized k-means variants:

- **LloydCluster**: Implements batch k-means clustering with Lloyd's algorithm, caching features and supporting spherical or regular k-means [src/ailego/algorithm/lloyd_cluster.h:73-211]().
- **Advanced Centroid Initialization**: `Kmc2CentroidsGenerator` seeds centroids using K-MC2 and assumption-free K-MC2 methods, improving centroid selection over naive uniform random seeding [src/ailego/algorithm/kmeans.h:35-210]().
- **OptKMeansCluster**: Wraps these components to handle chained clustering, enabling multi-stage hierarchical partitioning such as `"4*2"` centroid counts. This supports multiple numeric data types (FP32, FP16, INT8/INT4 k-means quantization) [src/core/algorithm/cluster/opt_kmeans_cluster.cc:20-100](), [tests/ailego/algorithm/kmeans_test.cc:26-200]().

### Configuring Number of Centroids

The parameter `PARAM_IVF_BUILDER_CENTROID_COUNT` supports expressions like `"4*2"` indicating a two-level clustering with 4 centroids at the first level and 2 at the second.

Sources: [src/ailego/algorithm/lloyd_cluster.h:76-211](), [src/ailego/algorithm/kmeans.h:35-210](), [src/core/algorithm/cluster/opt_kmeans_cluster.cc:20-100](), [tests/ailego/algorithm/kmeans_test.cc:26-200](), [tests/core/algorithm/ivf/ivf_searcher_test.cc:130-132]()

---

## 3. IVF Components and Lifecycle

### 3.1 IVFBuilder (Offline Construction)
- Reads vectors from an `IndexHolder` [tests/core/algorithm/ivf/ivf_searcher_test.cc:145-215]().
- Trains coarse quantizer centroids using `OptKMeansCluster`.
- Assigns vectors to nearest centroids, building inverted lists.
- Serializes the index using `IVFDumper`.

### 3.2 IVFStreamer (Runtime Loading and Query Interface)
- Initializes from `IndexMeta` and index parameters [src/core/algorithm/ivf/ivf_streamer.cc:24-33]().
- Loads the centroid quantizer index segment (`IVF_CENTROID_SEG_ID`) and reformer state from storage [src/core/algorithm/ivf/ivf_streamer.cc:62-95]().
- Loads the `IVFEntity` containing inverted lists and vectors [src/core/algorithm/ivf/ivf_streamer.cc:99-104]().
- Implements search entry points deciding between brute-force or IVF search path based on `bruteforce_threshold` [src/core/algorithm/ivf/ivf_streamer.cc:195-197]().

### 3.3 IVFEntity and IVFDumper (Index Persistence)
- Holds inverted list metadata and vector payloads in fixed-size blocks [src/core/algorithm/ivf/ivf_entity.h:108-132]().
- Provides key-to-local-ID mapping and vector retrieval by key [src/core/algorithm/ivf/ivf_entity.h:149-172]().
- Supports SOAR transformations via `IVFReformerWrapper` for query-time vector reforming [src/core/algorithm/ivf/ivf_entity.cc:21-72]().

### 3.4 IVFSearcher and IVFSearcherContext (Query Execution)
- Managed by `IVFSearcherContext`, tracking `topk`, `scan_ratio`, `nprobe`, and thresholds [src/core/algorithm/ivf/ivf_searcher_context.h:34-94]().
- Executes coarse search on centroids, probes inverted lists, maintains a result heap, and retrieves full vectors if requested [src/core/algorithm/ivf/ivf_searcher_context.h:192-216]().

Sources: [src/core/algorithm/ivf/ivf_streamer.cc:24-204](), [src/core/algorithm/ivf/ivf_entity.h:28-212](), [src/core/algorithm/ivf/ivf_entity.cc:20-196](), [src/core/algorithm/ivf/ivf_searcher_context.h:25-236]()

---

## 4. Search Execution Flow

The following diagram bridges the conceptual search pipeline steps to their corresponding C++ code symbols in `zvec_core`:

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["ReceiveQueryVector"]
    B["CoarseCentroidLookup"]
    C["InvertedListProbing"]
    D["HeapScoringAndRanking"]
  end

  subgraph "CodeEntitySpace"
    A --> E["IVFStreamer::search_impl\n(src/core/algorithm/ivf/ivf_streamer.cc)"]
    E --> F["IVFSearcherContext::update\n(src/core/algorithm/ivf/ivf_searcher_context.h)"]
    B --> G["IVFCentroidIndex::search\n(src/core/algorithm/ivf/ivf_centroid_index.h)"]
    C --> H["IVFEntity::search\n(src/core/algorithm/ivf/ivf_entity.h)"]
    D --> I["IndexDocumentHeap::sort\n(src/core/algorithm/ivf/ivf_streamer.cc)"]
  end
```
Sources: [src/core/algorithm/ivf/ivf_streamer.cc:188-204](), [src/core/algorithm/ivf/ivf_searcher_context.h:61-95](), [src/core/algorithm/ivf/ivf_entity.h:47-62]()

---

## 5. Key IVF Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `PARAM_IVF_BUILDER_CENTROID_COUNT` | String | Number and structure of centroids to train (e.g., `"4*2"`) [src/core/algorithm/ivf/ivf_params.h:25-26]() |
| `PARAM_IVF_BUILDER_CLUSTER_CLASS` | String | Cluster class used for training (e.g., `"KmeansCluster"`) [src/core/algorithm/ivf/ivf_params.h:27-28]() |
| `PARAM_IVF_SEARCHER_NPROBE` | UInt32 | Number of inverted lists to probe at query time [src/core/algorithm/ivf/ivf_params.h:73-74](), [src/core/algorithm/ivf/ivf_searcher_context.h:75-80]() |
| `PARAM_IVF_SEARCHER_SCAN_RATIO` | Float | Ratio of total dataset to scan if `nprobe` is unset [src/core/algorithm/ivf/ivf_params.h:63-64](), [src/core/algorithm/ivf/ivf_searcher_context.h:63-66]() |
| `PARAM_IVF_SEARCHER_BRUTE_FORCE_THRESHOLD` | UInt32 | Dataset size threshold below which to switch to brute-force scan [src/core/algorithm/ivf/ivf_params.h:65-66](), [src/core/algorithm/ivf/ivf_streamer.cc:27-30]() |

Sources: [src/core/algorithm/ivf/ivf_params.h:25-74](), [src/core/algorithm/ivf/ivf_searcher_context.h:61-98](), [src/core/algorithm/ivf/ivf_streamer.cc:25-30]()

---

## 6. IVF-RaBitQ Variant

`IVF-RaBitQ` enhances the standard IVF index by integrating RaBitQ quantization:
- Quantizes residuals to low-bit width representations to minimize memory footprint.
- Leverages SIMD-accelerated distance computations.
- Configurable via parameters such as `HnswRabitqIndexParams` [src/core/interface/indexes/hnsw_rabitq_index.cc:28-84]().

Sources: [src/core/interface/indexes/hnsw_rabitq_index.cc:28-84]()

---

## 7. Summary of Key Classes

| Class / Component | Responsibility | Source File(s) |
| :--- | :--- | :--- |
| `OptKMeansCluster` | Centroid training with optimized and stratified k-means | `src/core/algorithm/cluster/opt_kmeans_cluster.cc` |
| `IVFBuilder` | Offline IVF index builder, centroid training & inverted list construction | `tests/core/algorithm/ivf/ivf_builder_test.cc` |
| `IVFStreamer` | IVF index loader and query interface | `src/core/algorithm/ivf/ivf_streamer.cc` |
| `IVFSearcher` | Query executor performing inverted list search and ranking | `tests/core/algorithm/ivf/ivf_searcher_test.cc` |
| `IVFCentroidIndex` | Coarse centroid quantization and search | `src/core/algorithm/ivf/ivf_centroid_index.h` |
| `IVFEntity` | Manages inverted list storage, keys and vector access | `src/core/algorithm/ivf/ivf_entity.{h,cc}` |
| `IVFDumper` | Persistence and dumping of IVF index storage format | `src/core/algorithm/ivf/ivf_dumper.cc` |

Sources: [src/core/algorithm/ivf/ivf_entity.h](), [src/core/algorithm/ivf/ivf_streamer.cc]()

---

# Page: Flat (Brute-Force) Index

# Flat (Brute-Force) Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/test_refine_flat_storage.py](python/tests/test_refine_flat_storage.py)
- [src/core/algorithm/flat/flat_builder.cc](src/core/algorithm/flat/flat_builder.cc)
- [src/core/algorithm/flat/flat_index_format.h](src/core/algorithm/flat/flat_index_format.h)
- [src/core/algorithm/flat/flat_searcher.cc](src/core/algorithm/flat/flat_searcher.cc)
- [src/core/algorithm/flat/flat_searcher.h](src/core/algorithm/flat/flat_searcher.h)
- [src/core/algorithm/flat/flat_streamer.cc](src/core/algorithm/flat/flat_streamer.cc)
- [src/core/algorithm/flat/flat_streamer_context.h](src/core/algorithm/flat/flat_streamer_context.h)
- [src/core/algorithm/flat/flat_streamer_dumper.h](src/core/algorithm/flat/flat_streamer_dumper.h)
- [src/core/algorithm/flat/flat_streamer_entity.cc](src/core/algorithm/flat/flat_streamer_entity.cc)
- [src/core/algorithm/flat/flat_streamer_entity.h](src/core/algorithm/flat/flat_streamer_entity.h)
- [src/core/algorithm/flat/flat_utility.h](src/core/algorithm/flat/flat_utility.h)
- [src/core/interface/indexes/flat_index.cc](src/core/interface/indexes/flat_index.cc)
- [src/db/common/global_resource.cc](src/db/common/global_resource.cc)
- [src/db/index/storage/bufferpool_forward_store.cc](src/db/index/storage/bufferpool_forward_store.cc)
- [src/db/index/storage/bufferpool_forward_store.h](src/db/index/storage/bufferpool_forward_store.h)
- [src/db/index/storage/lazy_record_batch_reader.h](src/db/index/storage/lazy_record_batch_reader.h)
- [src/include/zvec/ailego/utility/string_helper.h](src/include/zvec/ailego/utility/string_helper.h)
- [src/include/zvec/core/interface/index.h](src/include/zvec/core/interface/index.h)
- [src/turbo/distance/avx512_vnni/fp16/squared_euclidean.cc](src/turbo/distance/avx512_vnni/fp16/squared_euclidean.cc)
- [tests/core/algorithm/flat/flat_streamer_buffer_test.cc](tests/core/algorithm/flat/flat_streamer_buffer_test.cc)
- [tests/core/algorithm/flat/flat_streamer_buffer_time_test.cc](tests/core/algorithm/flat/flat_streamer_buffer_time_test.cc)
- [tests/core/algorithm/flat/flat_streamer_test.cc](tests/core/algorithm/flat/flat_streamer_test.cc)
- [tests/core/algorithm/flat_sparse/flat_sparse_streamer_buffer_test.cc](tests/core/algorithm/flat_sparse/flat_sparse_streamer_buffer_test.cc)
- [tests/core/algorithm/flat_sparse/flat_sparse_streamer_test.cc](tests/core/algorithm/flat_sparse/flat_sparse_streamer_test.cc)
- [tests/core/algorithm/hnsw/hnsw_streamer_buffer_test.cc](tests/core/algorithm/hnsw/hnsw_streamer_buffer_test.cc)
- [tests/core/utility/buffer_storage_test.cpp](tests/core/utility/buffer_storage_test.cpp)
- [tests/core/utility/buffer_storage_write_test.cc](tests/core/utility/buffer_storage_write_test.cc)

</details>



The Flat (Brute-Force) Index in zvec implements exact nearest neighbor search by exhaustively scanning every vector stored in the dataset. Though linear in complexity, this exact approach is essential for small data usage, ground-truth validation, fallback mechanisms, and refiner pipelines where approximation precision is unacceptable. The flat index supports dense vectors via `FlatStreamer`, `FlatBuilder`, and `FlatSearcher` [src/core/algorithm/flat/flat_builder.cc:22-22](), [src/core/algorithm/flat/flat_streamer.cc:32-173](), [src/core/algorithm/flat/flat_searcher.h:26-180](), and handles sparse vectors exactly using `FlatSparseStreamer` [tests/core/algorithm/flat_sparse/flat_sparse_streamer_test.cc:111-140]().

Sources: [src/core/algorithm/flat/flat_builder.cc:22-22](), [src/core/algorithm/flat/flat_streamer.cc:32-173](), [src/core/algorithm/flat/flat_searcher.h:26-180](), [tests/core/algorithm/flat_sparse/flat_sparse_streamer_test.cc:111-140]()

---

## Architecture and Components

The Flat index architecture revolves around these main C++ classes and structures:

| Component              | Role                                                                                   | File Reference                                                        |
|-----------------------|----------------------------------------------------------------------------------------|----------------------------------------------------------------------|
| `FlatBuilder`         | Offline batch builder creating immutable index files                                  | [src/core/algorithm/flat/flat_builder.cc:22-22]()                    |
| `FlatStreamer`        | Real-time dense vector ingestion and search manager                                  | [src/core/algorithm/flat/flat_streamer.cc:32-173]()                  |
| `FlatStreamerEntity`  | Core data storage manager and linear brute-force search engine handling blocks, memory | [src/core/algorithm/flat/flat_streamer_entity.h:42-175]()            |
| `FlatContiguousStreamerEntity` | Optimized entity subclass providing contiguous memory block layouts for scans | [src/core/algorithm/flat/flat_streamer_entity.h:42-175]()            |
| `FlatSparseStreamer`  | Real-time sparse vector ingestion and exact linear sparse search                      | [tests/core/algorithm/flat_sparse/flat_sparse_streamer_test.cc:111-140]() |
| `FlatSearcher`        | Immutable index high-performance exact searcher with SIMD distance computations      | [src/core/algorithm/flat/flat_searcher.h:26-180]()                   |
| `FlatStreamerContext` | Per-query context managing heaps and scratch buffers for streaming searches          | [src/core/algorithm/flat/flat_streamer_context.h:24-229]()           |
| `FlatDistanceMatrix`  | Batched matrix-distance calculator used by `FlatSearcher`                            | [src/core/algorithm/flat/flat_searcher.h:149-151]()                  |

### Key Behavioral Notes

- `FlatStreamer` supports both *row-major* and *column-major* layouts (`IndexMeta::MO_COLUMN`); column-major mode enables SIMD-friendly searches [src/core/algorithm/flat/flat_streamer.cc:60-63]().
- Streaming is thread-safe, enabling concurrent vector ingestion and queries.
- Storage is abstracted via `IndexStorage`, commonly backed by `MMapFileStorage` or `BufferStorage` [src/core/algorithm/flat/flat_streamer.cc:124-156]().

Sources: [src/core/algorithm/flat/flat_builder.cc:22-22](), [src/core/algorithm/flat/flat_streamer.cc:32-173](), [src/core/algorithm/flat/flat_streamer_entity.h:42-175](), [tests/core/algorithm/flat_sparse/flat_sparse_streamer_test.cc:111-140](), [src/core/algorithm/flat/flat_searcher.h:26-180](), [src/core/algorithm/flat/flat_streamer_context.h:24-229]()

---

## Diagram 1: Domain-to-Code Mapping for Flat Search and Ingestion

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ExactSearchReq["Exact Nearest Neighbor / Ground Truth Validation"]
        RealtimeIngest["Real-Time Dense/Sparse Vector Ingestion"]
    end

    subgraph "CodeEntitySpace"
        FlatBuilderClass["FlatBuilder [flat_builder.cc]"]
        FlatStreamerClass["FlatStreamer [flat_streamer.cc]"]
        FlatSparseStreamerClass["FlatSparseStreamer [tests/core/algorithm/flat_sparse/flat_sparse_streamer_test.cc]"]
        FlatStreamerEntityClass["FlatStreamerEntity [flat_streamer_entity.h]"]
        FlatContiguousEntityClass["FlatContiguousStreamerEntity [flat_streamer_entity.h]"]
        FlatSearcherClass["FlatSearcher [flat_searcher.h]"]
        FlatStreamerContextClass["FlatStreamerContext [flat_streamer_context.h]"]
    end

    ExactSearchReq --> FlatBuilderClass
    ExactSearchReq --> FlatSearcherClass
    RealtimeIngest --> FlatStreamerClass
    RealtimeIngest --> FlatSparseStreamerClass

    FlatStreamerClass --> FlatStreamerEntityClass
    FlatStreamerClass --> FlatContiguousEntityClass
    FlatStreamerClass --> FlatStreamerContextClass
```

Sources: [src/core/algorithm/flat/flat_builder.cc:22-22](), [src/core/algorithm/flat/flat_streamer.cc:32-173](), [src/core/algorithm/flat/flat_streamer_entity.h:42-175](), [src/core/algorithm/flat/flat_searcher.h:26-180](), [src/core/algorithm/flat/flat_streamer_context.h:24-229]()

---

## Implementation Details

### 1. Initialization and Configuration

`FlatStreamer::init()` configures the index from given `IndexMeta` and parameters:

- Supports parameter `PARAM_FLAT_COLUMN_MAJOR_ORDER` to toggle row-major/column-major storage layout [src/core/algorithm/flat/flat_streamer.cc:60-63]().
- Configures read block size used during search scans with `PARAM_FLAT_READ_BLOCK_SIZE` [src/core/algorithm/flat/flat_streamer.cc:102-103]().
- Flags include `PARAM_FLAT_USE_ID_MAP` for key-to-index mapping and `PARAM_FLAT_USE_CONTIGUOUS_MEMORY` for contiguous vector memory layout optimizations [src/core/algorithm/flat/flat_streamer.cc:104-105]().
- Upon opening, chooses either `FlatStreamerEntity` or optimized `FlatContiguousStreamerEntity` based on storage capabilities [src/core/algorithm/flat/flat_streamer.cc:136-144]().

Sources: [src/core/algorithm/flat/flat_streamer.cc:43-110](), [src/core/interface/indexes/flat_index.cc:57-81]()

---

### 2. FlatStreamerEntity: Buffer-Based Storage and Search Backend

`FlatStreamerEntity` encapsulates in-memory and persistent storage management:

- Organizes vectors into fixed-size blocks (default 32 vectors per block) for efficient memory and I/O buffering [src/core/algorithm/flat/flat_streamer_entity.h:121-124]().
- Implements `search_bf()` and `search_by_p_keys()` providing filtered linear brute-force search over stored vectors [src/core/algorithm/flat/flat_streamer_entity.h:71-83,98-100]().
- `FlatSearchScratch` structures request-local buffers (`vector_ptrs`, `extra_values`, `vector_keys`, `distances`, `query_buffer`) to avoid allocation overhead during batch distance evaluations [src/core/algorithm/flat/flat_streamer_entity.h:35-42]().
- Specialized subclass `FlatContiguousStreamerEntity` provides optimized distance evaluation routines over contiguous memory storage [src/core/algorithm/flat/flat_streamer_entity.cc:23-128]().

```mermaid
classDiagram
    class FlatStreamerEntity {
        +open(IndexStorage::Pointer storage, const IndexMeta &mt)
        +close() int
        +flush(uint64_t checkpoint) int
        +add(uint64_t key, const void *vec, size_t size) int
        +search(...) int
        +search_by_p_keys(...) int
        #row_distance_: IndexMetric::MatrixDistance
        #batch_distance_: IndexMetric::MatrixBatchDistance
    }
    class FlatContiguousStreamerEntity {
        +build_contiguous_memory() int
        +evaluate_distances(...) int
    }
    FlatContiguousStreamerEntity --|> FlatStreamerEntity
```

Sources: [src/core/algorithm/flat/flat_streamer_entity.h:42-175](), [src/core/algorithm/flat/flat_streamer_entity.cc:23-128]()

---

### Diagram 2: Execution Flow from Code Entity to Storage Backend

```mermaid
sequenceDiagram
    participant User as UserCode
    participant Streamer as FlatStreamer
    participant Entity as FlatStreamerEntity
    participant Scratch as FlatSearchScratch
    participant Storage as IndexStorage

    User->>Streamer: search_impl(query, context)
    Streamer->>Entity: search(...)
    Entity->>Scratch: reserve batch scratch buffers
    loop batch evaluation
      Entity->>Storage: fetch vector pointers
      Entity->>Entity: evaluate_distances() via SIMD batch
      Entity->>Context: emplace candidates to IndexDocumentHeap
    end
    Entity-->>Streamer: return scan results
    Streamer-->>User: return SearchResult
```

Sources: [src/core/algorithm/flat/flat_streamer.cc:32-173](), [src/core/algorithm/flat/flat_streamer_entity.cc:23-128](), [src/core/algorithm/flat/flat_streamer_context.h:24-163]()

---

### 3. Real-Time Streaming Ingestion and Search Management

`FlatStreamer` serves as the primary gateway for streaming vector operations:

- Manages re-entrant read/write locks around state transitions [src/core/algorithm/flat/flat_streamer.cc:24-31]().
- Constructs `FlatStreamerContext` instances which own the `IndexDocumentHeap` and limit tracking (`set_topk`) [src/core/algorithm/flat/flat_streamer_context.h:36-39]().
- Supports `take_topk_result()` to efficiently transfer document heap buffers when vector fetching is disabled [src/core/algorithm/flat/flat_streamer_context.h:144-162]().

Sources: [src/core/algorithm/flat/flat_streamer.cc:32-207](), [src/core/algorithm/flat/flat_streamer_context.h:24-163]()

---

### 4. FlatSearcher: Immutable Index Exact Search with SIMD Acceleration

`FlatSearcher` performs exact linear scans over immutable flat index segments:

- Loads `IndexStorage` segments for keys and vector data (`features_segment_`) [src/core/algorithm/flat/flat_searcher.h:46-56,174]().
- Utilizes `FlatDistanceMatrix` for batched SIMD distance computations, parameterized by `BATCH_SIZE` [src/core/algorithm/flat/flat_searcher.h:149-151]().
- Supports both row-major and column-major memory layouts [src/core/algorithm/flat/flat_searcher.h:144-146]().

Sources: [src/core/algorithm/flat/flat_searcher.h:26-180]()

---

### 5. Sparse Flat Streamer and Buffer Storage

- `FlatSparseStreamer` handles exact linear search over sparse vector spaces using specialized sparse metrics [tests/core/algorithm/flat_sparse/flat_sparse_streamer_test.cc:111-140]().
- `BufferStorage` provides an in-memory storage backend backed by `MemoryLimitPool` for testing and zero-I/O benchmarking [tests/core/algorithm/flat/flat_streamer_buffer_test.cc:49-87]().

Sources: [tests/core/algorithm/flat/flat_streamer_buffer_test.cc:49-87](), [tests/core/algorithm/flat_sparse/flat_sparse_streamer_test.cc:111-140]()

---

## When Is Flat Search Used?

| Scenario                    | Explanation                                                                 |
|-----------------------------|-----------------------------------------------------------------------------|
| Small Datasets              | Exact and simple linear scan is optimal below 10K vectors or small scales. |
| Ground Truth Generation     | Computes exact neighbors to validate approximate algorithms.                |
| Refiner Pipelines           | Used by HNSW/Vamana index refiners (`is_using_refiner=True`) to re-score approximate candidates against native storage [python/tests/test_refine_flat_storage.py:124-182](). |
| Sparse Vector Search        | `FlatSparseStreamer` supports exact search in sparse vector spaces.        |
| Fallback & Recovery Search  | Used when approximate indices fail or are absent to ensure correctness.     |

Sources: [tests/core/algorithm/flat/flat_streamer_buffer_test.cc:48-134](), [python/tests/test_refine_flat_storage.py:50-182]()

---

## Parameter Highlights for Flat Index

| Parameter                        | Description                                         | Default / Notes                 |
|---------------------------------|-----------------------------------------------------|-------------------------------|
| `PARAM_FLAT_READ_BLOCK_SIZE`      | Number of bytes read per block during search        | 4MB (`FLAT_DEFAULT_READ_BLOCK_SIZE`) |
| `PARAM_FLAT_COLUMN_MAJOR_ORDER`   | Enable column-major data layout for SIMD            | `false` by default             |
| `PARAM_FLAT_USE_ID_MAP`            | Enable key-to-index ID mapping                       | `false` configurable           |
| `PARAM_FLAT_USE_CONTIGUOUS_MEMORY`| Use contiguous memory optimization for storage entity | `false` configurable           |

Sources: [src/core/algorithm/flat/flat_streamer.cc:102-105](), [src/core/algorithm/flat/flat_index_format.h:33-59]()

---

# Page: HNSW-RaBitQ Index

# HNSW-RaBitQ Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitmodules](.gitmodules)
- [src/core/algorithm/hnsw_rabitq/CMakeLists.txt](src/core/algorithm/hnsw_rabitq/CMakeLists.txt)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_chunk.cc](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_chunk.cc)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_chunk.h](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_chunk.h)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_context.cc](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_context.cc)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_dist_calculator.h](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_dist_calculator.h)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_entity.cc](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_entity.cc)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_query_algorithm.h](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_query_algorithm.h)
- [src/core/algorithm/hnsw_rabitq/rabitq_reformer.cc](src/core/algorithm/hnsw_rabitq/rabitq_reformer.cc)
- [src/core/algorithm/hnsw_rabitq/rabitq_reformer.h](src/core/algorithm/hnsw_rabitq/rabitq_reformer.h)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_chunk.cc](src/core/algorithm/hnsw_sparse/hnsw_sparse_chunk.cc)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_chunk.h](src/core/algorithm/hnsw_sparse/hnsw_sparse_chunk.h)
- [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc](tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc)
- [tests/core/algorithm/hnsw_rabitq/rabitq_dispatch_test.cc](tests/core/algorithm/hnsw_rabitq/rabitq_dispatch_test.cc)
- [thirdparty/RaBitQ-Library/CMakeLists.txt](thirdparty/RaBitQ-Library/CMakeLists.txt)
- [thirdparty/RaBitQ-Library/rabitq.defer_simd_errors.patch](thirdparty/RaBitQ-Library/rabitq.defer_simd_errors.patch)

</details>



The HNSW-RaBitQ index is a hybrid Approximate Nearest Neighbor (ANN) index that combines the HNSW (Hierarchical Navigable Small World) graph structure with RaBitQ (Rotated Bit-quantized) vector quantization. This design achieves memory-efficient, compressed vector representations alongside fast SIMD-accelerated distance computations for high-performance nearest neighbor search. The implementation dispatches across AVX2 and AVX512 instruction sets on modern CPUs, ensuring optimal compute throughput.

---

## 1. Overview and Hardware Requirements

### RaBitQ Quantization Integrated with HNSW

RaBitQ compresses floating-point vectors into compact bit-rotated encodings, drastically reducing memory footprint while maintaining query accuracy. The HNSW-RaBitQ index stores these bit-quantized vectors as nodes within an HNSW graph to facilitate scalable, fast graph traversal.

Queries and indexed vectors are quantized using the same RaBitQ model; similarity computations operate on low-bit compressed representations accelerated by SIMD instructions. This leads to both memory savings and speed gains.

### SIMD Hardware Support and Runtime Dispatch

Support for RaBitQ acceleration requires modern CPU instruction sets:

- **AVX2+FMA:** Enabled with compile flags `-mavx2 -mfma` [thirdparty/RaBitQ-Library/CMakeLists.txt:63]().
- **AVX512 (F/BW/DQ + FMA):** Enabled with `-mavx512f -mavx512bw -mavx512dq -mfma` [thirdparty/RaBitQ-Library/CMakeLists.txt:67]().

The RaBitQ library integration applies patches (such as `rabitq.defer_simd_errors.patch`) to defer SIMD feature check errors until invocation and reuse lookup tables optimally [thirdparty/RaBitQ-Library/CMakeLists.txt:8-23](). The dispatch logic selects AVX2 or AVX512 kernels at runtime based on CPU capabilities [thirdparty/RaBitQ-Library/CMakeLists.txt:8-76](). Unit tests guard usage to skip if neither AVX2 nor AVX512 is present [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:49-51]().

Sources:
- `thirdparty/RaBitQ-Library/CMakeLists.txt:8-76`
- `tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:49-51`
- `thirdparty/RaBitQ-Library/rabitq.defer_simd_errors.patch:1-201`

---

## 2. Index Parameters and Training

### HnswRabitqIndexParams Configuration

The index can be fine-tuned through parameters typically packed in `ailego::Params`. Key parameters include:

| Parameter | Description | Reference Source |
|-----------|-------------|------------------|
| `PARAM_RABITQ_TOTAL_BITS` | Total bits used for RaBitQ encoding, affecting compression granularity | Implied from quantization config in code |
| `PARAM_RABITQ_NUM_CLUSTERS` | Number of clusters for vector product quantization in RaBitQ | Implied from `rabitq_params` and `RabitqReformer` |
| `PARAM_HNSW_RABITQ_STREAMER_MAX_NEIGHBOR_COUNT` | Max neighbors ($M$) per HNSW node | [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:84]() |
| `PARAM_HNSW_RABITQ_STREAMER_UPPER_NEIGHBOR_COUNT` | Upper neighbor count for upper graph layers | [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:85]() |
| `PARAM_HNSW_RABITQ_STREAMER_SCALING_FACTOR` | Internal distance scaling factor | [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:86]() |

### Training Workflow Using RabitqConverter

The RaBitQ quantizer is trained prior to index creation:

1. **Initialization:** `RabitqConverter` is initialized with metadata and parameters describing input vectors [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:74-75]().
2. **Training:** It consumes raw FP32 vector data from an `IndexHolder` (such as `MultiPassIndexProvider`) to perform clustering, rotation, and model fitting [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:66-76]().
3. **Reformer Creation:** The trained model is converted into a `RabitqReformer` instance which encapsulates quantization rotations, centroids, and runtime parameters [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:77-79](), [src/core/algorithm/hnsw_rabitq/rabitq_reformer.cc:100-165]().
4. **Index Streaming and Compression:** `HnswRabitqStreamer` integrates the reformer and vector provider to quantize vectors on-the-fly for insertion into the HNSW graph [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:80-81]().

Sources:
- `tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:66-81`
- `src/core/algorithm/hnsw_rabitq/rabitq_reformer.cc:100-165`

---

## 3. Implementation and Data Flow

### RaBitQ Quantization and Index Build Pipeline

Title: "RaBitQ Training and Index Build Flow"
```mermaid
graph TD
  RAW_VECTORS["RawFP32Vectors"] --> HOLDER["MultiPassIndexProvider"]
  INDEX_PARAMS["HnswRabitqIndexParams"] --> CONVERTER["RabitqConverter"]
  HOLDER -->|TrainingData| CONVERTER
  CONVERTER -->|TrainedModel| REFORMER["RabitqReformer"]
  REFORMER --> STREAMER["HnswRabitqStreamer"]
  HOLDER --> STREAMER
  STREAMER --> ENTITY["HnswRabitqEntity"]
```
Sources:
- `tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:63-81`
- `src/core/algorithm/hnsw_rabitq/rabitq_reformer.cc:100-165`

### Search and Query Execution Architecture

Title: "HNSW-RaBitQ Query and Search Execution Flow"
```mermaid
graph LR
  QUERY_VEC["RawQueryVector"] --> REFORMER["RabitqReformer"]
  REFORMER -->|transform_to_entity| QUERY_ENTITY["HnswRabitqQueryEntity"]
  SEARCH_CTX["HnswRabitqContext"] --> QUERY_ALGO["HnswRabitqQueryAlgorithm"]
  QUERY_ENTITY --> QUERY_ALGO
  QUERY_ALGO -->|TraverseGraph| ENTITY["HnswRabitqEntity"]
  ENTITY --> STORAGE["IndexStorage"]
  QUERY_ALGO --> DIST_CALC["HnswRabitqDistCalculator"]
  STREAMER["HnswRabitqStreamer"] --> SEARCH_CTX
```
Sources:
- `src/core/algorithm/hnsw_rabitq/rabitq_reformer.h:50-62`
- `src/core/algorithm/hnsw_rabitq/hnsw_rabitq_context.h:21-34`

---

## 4. Key Classes and Responsibilities

| Class Name | Responsibilities | Location and Lines |
|------------|------------------|--------------------|
| `HnswRabitqStreamer` | Interface for indexing and searching; streams vectors with reformer | [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:80-81]() |
| `RabitqConverter` | Trains RaBitQ quantizer from raw vectors | [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:74-76]() |
| `RabitqReformer` | Holds trained quantization model; transforms vectors at runtime via pimpl | [src/core/algorithm/hnsw_rabitq/rabitq_reformer.h:34-70]() |
| `HnswRabitqEntity` | Stores compressed vectors and graph connectivity | `src/core/algorithm/hnsw_rabitq/hnsw_rabitq_entity.h` |
| `HnswRabitqContext` | Maintains search state, candidate queues, visited sets (`ByteMap`, `BloomFilter`) | [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_context.cc:40-90]() |
| `HnswRabitqChunkBroker` | Manages persistent storage segments and chunk-based serialization | [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_chunk.h:35-90]() |

Sources:
- `src/core/algorithm/hnsw_rabitq/rabitq_reformer.h:34-70`
- `src/core/algorithm/hnsw_rabitq/hnsw_rabitq_chunk.h:35-90`
- `src/core/algorithm/hnsw_rabitq/hnsw_rabitq_context.cc:40-90`

---

## 5. Integration of RaBitQ with HNSW and Persistence

The `RabitqReformer` implements the `IndexReformer` interface for vector transformation [src/core/algorithm/hnsw_rabitq/rabitq_reformer.h:34-35]():
- Loaded with trained centroids, rotation matrices, and quantization parameters [src/core/algorithm/hnsw_rabitq/rabitq_reformer.cc:127-190]().
- Implements `transform_to_entity()` to convert raw queries or base vectors into bit-rotated RaBitQ format for HNSW usage [src/core/algorithm/hnsw_rabitq/rabitq_reformer.h:60-61]().

### Chunk-Based Storage (`HnswRabitqChunkBroker`)

Persistence is handled via `HnswRabitqChunkBroker`, which organizes index data into typed chunks mapped to storage segments:
- `CHUNK_TYPE_HEADER`
- `CHUNK_TYPE_META`
- `CHUNK_TYPE_NODE`
- `CHUNK_TYPE_UPPER_NEIGHBOR`
- `CHUNK_TYPE_NEIGHBOR_INDEX`
- `CHUNK_TYPE_SPARSE_NODE` [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_chunk.h:39-47]()

The broker handles storage initialization, revision tracking, dirty marking, and flushing checkpoints to disk [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_chunk.cc:27-163]().

Sources:
- `src/core/algorithm/hnsw_rabitq/rabitq_reformer.h:34-70`
- `src/core/algorithm/hnsw_rabitq/rabitq_rabitq_chunk.h:35-137`
- `src/core/algorithm/hnsw_rabitq/hnsw_rabitq_chunk.cc:27-163`

---

## 6. Testing and Validation

The HNSW-RaBitQ index is covered by comprehensive unit tests:

- **Hardware Feature Validation:** Tests verify and skip if AVX2 or AVX512 extensions are absent [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:49-51]().
- **End-to-End Build and Search:** Tests train on synthetic data, construct indexes, and validate approximate nearest neighbors [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:62-125]().
- **Linear Scan and Search Variants:** Tests verify exact brute-force searches (`search_bf_impl`) integrated with RaBitQ quantizers as fallbacks [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:127-184]().
- **SIMD Dispatch Verification:** Dedicated tests check that the best available SIMD instruction set is dispatched properly by RaBitQ functions [tests/core/algorithm/hnsw_rabitq/rabitq_dispatch_test.cc:23-38]().

Sources:
- `tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc:49-184`
- `tests/core/algorithm/hnsw_rabitq/rabitq_dispatch_test.cc:23-38`

---

# Page: Vamana (In-Memory DiskANN) Index

# Vamana (In-Memory DiskANN) Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/test_hnsw_contiguous_memory.py](python/tests/test_hnsw_contiguous_memory.py)
- [python/tests/test_vamana.py](python/tests/test_vamana.py)
- [src/core/CMakeLists.txt](src/core/CMakeLists.txt)
- [src/core/algorithm/hnsw/hnsw_algorithm.h](src/core/algorithm/hnsw/hnsw_algorithm.h)
- [src/core/algorithm/vamana/vamana_algorithm.cc](src/core/algorithm/vamana/vamana_algorithm.cc)
- [src/core/algorithm/vamana/vamana_algorithm.h](src/core/algorithm/vamana/vamana_algorithm.h)
- [src/core/algorithm/vamana/vamana_context.cc](src/core/algorithm/vamana/vamana_context.cc)
- [src/core/algorithm/vamana/vamana_context.h](src/core/algorithm/vamana/vamana_context.h)
- [src/core/algorithm/vamana/vamana_entity.h](src/core/algorithm/vamana/vamana_entity.h)
- [src/core/algorithm/vamana/vamana_streamer.cc](src/core/algorithm/vamana/vamana_streamer.cc)
- [src/core/algorithm/vamana/vamana_streamer.h](src/core/algorithm/vamana/vamana_streamer.h)
- [src/core/algorithm/vamana/vamana_streamer_entity.cc](src/core/algorithm/vamana/vamana_streamer_entity.cc)
- [src/core/algorithm/vamana/vamana_streamer_entity.h](src/core/algorithm/vamana/vamana_streamer_entity.h)
- [src/core/interface/indexes/vamana_index.cc](src/core/interface/indexes/vamana_index.cc)
- [src/core/utility/CMakeLists.txt](src/core/utility/CMakeLists.txt)
- [src/core/utility/block_heap.h](src/core/utility/block_heap.h)
- [src/turbo/distance/avx512_vnni/uniform_uint4/squared_euclidean.cc](src/turbo/distance/avx512_vnni/uniform_uint4/squared_euclidean.cc)
- [tests/core/algorithm/vamana/vamana_fast_search_test.cc](tests/core/algorithm/vamana/vamana_fast_search_test.cc)
- [tests/core/algorithm/vamana/vamana_streamer_test.cc](tests/core/algorithm/vamana/vamana_streamer_test.cc)
- [tests/core/metric/uniform_uint4_metric_test.cc](tests/core/metric/uniform_uint4_metric_test.cc)
- [tests/core/utility/block_heap_test.cc](tests/core/utility/block_heap_test.cc)

</details>



The **Vamana** index implements a graph-based Approximate Nearest Neighbor (ANN) method inspired by the DiskANN publication. It provides an *in-memory disk-friendly* single-layer proximity graph that favors recall, build-time efficiency, and flexible storage backends. Unlike the hierarchical HNSW approach, Vamana creates a flat, robustly pruned graph which improves edge diversity and connectivity, and supports streaming insertion and querying.

This page details the full technical architecture and implementation of Vamana within zvec, covering its graph algorithms, entity storage backends, context management, streamer interface, and Python parameter bindings.

---

## Overview and Key Parameters

Vamana is realized through several central C++ classes and components:

- **`VamanaStreamer`**: The primary facade coordinating index build and search lifecycle [src/core/algorithm/vamana/vamana_streamer.h]() (implemented in [src/core/algorithm/vamana/vamana_streamer.cc:27-158]()).
- **`VamanaAlgorithm`**: Encapsulates core ANN graph algorithms — e.g., Greedy Search and RobustPruning [src/core/algorithm/vamana/vamana_algorithm.h]().
- **`VamanaEntity` / `VamanaStreamerEntity`**: Manage vector data, node layout, and neighbor lists [src/core/algorithm/vamana/vamana_entity.h]() [src/core/algorithm/vamana/vamana_streamer_entity.h]().
- **`VamanaContext`**: Stores per-query temporary state like heaps, buffers, and visit filters [src/core/algorithm/vamana/vamana_context.h]().
- **`BlockHeap`**: A block-insert optimized alternative to `LinearPool` for candidate management [src/core/utility/block_heap.h:40-60]().

Key tuning parameters influencing graph construction and search include:

| Parameter | Code Symbol | Description | Default | Notes |
|---|---|---|---|---|
| **Max Degree (R)** | `max_degree_` | Maximum neighbors per node (max out-degree). | `64` [src/core/algorithm/vamana/vamana_entity.h:118]() | Balances memory and fanout per node. |
| **Search List (L)** | `search_list_size_` | Candidate list size for construction search phase. | `100` [src/core/algorithm/vamana/vamana_entity.h:119]() | Larger improves build quality; increases build cost. |
| **Alpha** | `alpha_` | Diversity scaling factor for robust pruning of neighbors. | `1.2f` [src/core/algorithm/vamana/vamana_entity.h:121]() | Higher values encourage more diverse edges (graph robustness). |
| **EF Search (ef)** | `ef_` | Size of dynamic candidate list during query search. | `200` [src/core/algorithm/vamana/vamana_entity.h:123]() | Higher values yield better recall, with longer latency. |
| **Saturate Graph** | `saturate_graph_` | Whether to saturate node neighbors at max_degree ignoring diversity conditions. | `false` [src/core/algorithm/vamana/vamana_entity.h:122]() | Useful for fallback scenarios or dense graph building. |
| **Use Contiguous Memory** | `use_contiguous_memory_` | Enable contiguous-memory layout for faster search via better cache locality. | `false` [src/core/algorithm/vamana/vamana_streamer.cc:57-58]() | Enables contiguous node arena backend. |
| **Two Pass Build** | `two_pass_build_enabled_` | If true, performs an initial build with alpha=1.0, then refines with the configured alpha. | `false` [src/core/algorithm/vamana/vamana_streamer.cc:59-60]() | Improves graph quality by ensuring all nodes are connected before applying diversity. |

Sources:
[src/core/algorithm/vamana/vamana_entity.h:118-123](),
[src/core/algorithm/vamana/vamana_streamer.cc:34-121]()

---

## Architecture and Data Flow

Vamana is architected into layered components bridging natural language requirements to specific C++ code entities:

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A1["Index Build and Stream"]
        A2["Greedy Graph Traversal"]
        A3["Candidate Pruning"]
        A4["Query Context & Heaps"]
    end

    subgraph CodeEntitySpace
        VS["VamanaStreamer"] --> VA["VamanaAlgorithm"]
        VSE["VamanaStreamerEntity"] --> VE["VamanaEntity"]
        VA --> VC["VamanaContext"]
        VC --> BH["BlockHeap"]
        VSE --> CB["ChunkBroker"]
        CB --> IS["IndexStorage"]
    end

    A1 -.-> VS
    A2 -.-> VA
    A3 -.-> VA
    A4 -.-> VC
```

Sources:
[src/core/algorithm/vamana/vamana_streamer.cc:35-121](),
[src/core/algorithm/vamana/vamana_streamer_entity.h:43-87](),
[src/core/algorithm/vamana/vamana_context.h:27-44](),
[src/core/utility/block_heap.h:60-60]()

---

## Core Algorithms

### Greedy Search

The graph search procedure executed by `VamanaAlgorithm` [src/core/algorithm/vamana/vamana_algorithm.h]() starts from an entry point node (the medoid), maintains a candidate heap (`VamanaContext::candidates_`) [src/core/algorithm/vamana/vamana_context.h:153](), and filters visited nodes using `VisitFilter` [src/core/algorithm/vamana/vamana_context.h:150](). 

Search optimization paths include:
- **`fast_greedy_search`**: Utilizes memory-mapped or contiguous node arenas for SIMD distance batching [src/core/algorithm/vamana/vamana_context.h:180-194]().
- **`BlockHeap` integration**: Replaces linear sorting pools with a block-insert optimized distance prefix heap `BlockHeap::push_block` [src/core/utility/block_heap.h:40-60]().

Sources:
[src/core/algorithm/vamana/vamana_context.h:136-194](),
[src/core/utility/block_heap.h:40-60]()

### Robust Prune

Vamana applies **RobustPrune** during graph construction to enforce edge diversity. The pruning condition eliminates redundant neighbors:
$$dist(p, c) \times \alpha < dist(n, c)$$
where $p$ is the node being updated, $c$ is a candidate neighbor, $n$ are existing selected neighbors, and $\alpha$ is the diversity factor (`alpha_`) [src/core/algorithm/vamana/vamana_entity.h:45]().

Sources:
[src/core/algorithm/vamana/vamana_entity.h:32-47]()

---

## Implementation Details

### Storage Backends and Entity Layout

`VamanaStreamerEntity` lays out each graph node contiguously in memory chunks [src/core/algorithm/vamana/vamana_streamer_entity.h:35-43]():
```
[ vector_data (vector_size) | key (sizeof(key_t)) | NeighborsHeader + neighbors (neighbors_size) ]
```

Supported storage modes via `VamanaStorageMode` include:
- `kMmap`: File-backed memory-mapped storage [src/core/algorithm/vamana/vamana_streamer_entity.h:35]().
- `kBufferPool`: Cached node blocks with partial loading [src/core/algorithm/vamana/vamana_streamer_entity.h:35]().
- `kContiguous`: Single linear memory arena maximizing CPU cache locality [src/core/algorithm/vamana/vamana_streamer_entity.h:35]().

Sources:
[src/core/algorithm/vamana/vamana_streamer_entity.h:34-88]()

### Node Insertion and Search Flow

```mermaid
sequenceDiagram
    participant VS as "VamanaStreamer"
    participant VA as "VamanaAlgorithm"
    participant VSE as "VamanaStreamerEntity"
    participant VC as "VamanaContext"
    participant BH as "BlockHeap"

    VS->>VSE: add_vector(key, vec, &id)
    VS->>VA: add_node(id, VC)
    VA->>VC: reset_query(vector_ptr)
    VA->>VA: greedy_search(context)
    VA->>BH: push_block(distances, nodes, size)
    VA->>VSE: update_neighbors(id, pruned_neighbors)
    VA->>VSE: update_entry_point(id)
```

Sources:
[src/core/algorithm/vamana/vamana_streamer.cc:35-121](),
[src/core/algorithm/vamana/vamana_streamer_entity.cc:128-196](),
[src/core/utility/block_heap.h:91-128]()

---

## Python Bindings: VamanaIndexParam and VamanaQueryParam

Python bindings expose Vamana configuration through `VamanaIndexParam` and `VamanaQueryParam` classes:
- **`VamanaIndexParam`**: Configures `max_degree`, `search_list_size`, `alpha`, `saturate_graph`, `use_contiguous_memory`, `use_id_map`, and `two_pass_build` [python/tests/test_vamana.py:60-105]().
- **`VamanaQueryParam`**: Controls runtime parameters such as `ef_search`, `prefetch_offset`, `prefetch_lines`, and scan limits [python/tests/test_vamana.py:136-137](). Query prefetch values are automatically resolved via `VamanaContext::resolve_query_prefetch` [src/core/algorithm/vamana/vamana_context.cc:155-197]().

Sources:
[src/core/algorithm/vamana/vamana_context.cc:155-197](),
[python/tests/test_vamana.py:60-196]()

---

## Sources

- [src/core/algorithm/vamana/vamana_streamer.h]()
- [src/core/algorithm/vamana/vamana_streamer.cc:27-158]()
- [src/core/algorithm/vamana/vamana_algorithm.h]()
- [src/core/algorithm/vamana/vamana_entity.h:32-123]()
- [src/core/algorithm/vamana/vamana_streamer_entity.h:34-88]()
- [src/core/algorithm/vamana/vamana_streamer_entity.cc:128-196]()
- [src/core/algorithm/vamana/vamana_context.h:27-44]()
- [src/core/algorithm/vamana/vamana_context.cc:155-197]()
- [src/core/utility/block_heap.h:40-128]()
- [python/tests/test_vamana.py:60-196]()

---

# Page: DiskANN Index and Async I/O

# DiskANN Index and Async I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/c/diskann_example.c](examples/c/diskann_example.c)
- [src/ailego/io/iouring_def.h](src/ailego/io/iouring_def.h)
- [src/ailego/io/iouring_loader.cc](src/ailego/io/iouring_loader.cc)
- [src/ailego/io/iouring_loader.h](src/ailego/io/iouring_loader.h)
- [src/ailego/io/libaio_def.h](src/ailego/io/libaio_def.h)
- [src/ailego/io/libaio_loader.h](src/ailego/io/libaio_loader.h)
- [src/core/algorithm/diskann/CMakeLists.txt](src/core/algorithm/diskann/CMakeLists.txt)
- [src/core/algorithm/diskann/diskann_builder.h](src/core/algorithm/diskann/diskann_builder.h)
- [src/core/algorithm/diskann/diskann_context.cc](src/core/algorithm/diskann/diskann_context.cc)
- [src/core/algorithm/diskann/diskann_context.h](src/core/algorithm/diskann/diskann_context.h)
- [src/core/algorithm/diskann/diskann_entity.h](src/core/algorithm/diskann/diskann_entity.h)
- [src/core/algorithm/diskann/diskann_file_reader.cc](src/core/algorithm/diskann/diskann_file_reader.cc)
- [src/core/algorithm/diskann/diskann_file_reader.h](src/core/algorithm/diskann/diskann_file_reader.h)
- [src/core/algorithm/diskann/diskann_indexer.cc](src/core/algorithm/diskann/diskann_indexer.cc)
- [src/core/algorithm/diskann/diskann_indexer.h](src/core/algorithm/diskann/diskann_indexer.h)
- [src/core/algorithm/diskann/diskann_reducer.h](src/core/algorithm/diskann/diskann_reducer.h)
- [src/core/algorithm/diskann/diskann_searcher.cc](src/core/algorithm/diskann/diskann_searcher.cc)
- [src/core/algorithm/diskann/diskann_searcher.h](src/core/algorithm/diskann/diskann_searcher.h)
- [src/core/algorithm/diskann/diskann_searcher_entity.cc](src/core/algorithm/diskann/diskann_searcher_entity.cc)
- [src/core/algorithm/diskann/diskann_searcher_entity.h](src/core/algorithm/diskann/diskann_searcher_entity.h)
- [src/core/algorithm/diskann/diskann_streamer.cc](src/core/algorithm/diskann/diskann_streamer.cc)
- [src/core/algorithm/diskann/diskann_streamer.h](src/core/algorithm/diskann/diskann_streamer.h)
- [src/core/algorithm/diskann/diskann_util.h](src/core/algorithm/diskann/diskann_util.h)
- [src/core/algorithm/flat/flat_searcher_context.h](src/core/algorithm/flat/flat_searcher_context.h)
- [src/core/algorithm/flat_sparse/flat_sparse_search.h](src/core/algorithm/flat_sparse/flat_sparse_search.h)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_algorithm.cc](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_algorithm.cc)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_query_algorithm.cc](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_query_algorithm.cc)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer.cc](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer.cc)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_algorithm.cc](src/core/algorithm/hnsw_sparse/hnsw_sparse_algorithm.cc)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_context.cc](src/core/algorithm/hnsw_sparse/hnsw_sparse_context.cc)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_context.h](src/core/algorithm/hnsw_sparse/hnsw_sparse_context.h)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_entity.h](src/core/algorithm/hnsw_sparse/hnsw_sparse_entity.h)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_searcher.cc](src/core/algorithm/hnsw_sparse/hnsw_sparse_searcher.cc)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_searcher.h](src/core/algorithm/hnsw_sparse/hnsw_sparse_searcher.h)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_streamer.cc](src/core/algorithm/hnsw_sparse/hnsw_sparse_streamer.cc)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_streamer.h](src/core/algorithm/hnsw_sparse/hnsw_sparse_streamer.h)
- [src/core/interface/indexes/diskann_index.cc](src/core/interface/indexes/diskann_index.cc)
- [src/core/utility/visit_filter.h](src/core/utility/visit_filter.h)
- [src/include/zvec/ailego/io/mmap_file.h](src/include/zvec/ailego/io/mmap_file.h)
- [tests/ailego/io/io_backend_test.cc](tests/ailego/io/io_backend_test.cc)
- [tests/core/algorithm/diskann/CMakeLists.txt](tests/core/algorithm/diskann/CMakeLists.txt)
- [tests/core/algorithm/diskann/diskann_file_reader_aio_test.cc](tests/core/algorithm/diskann/diskann_file_reader_aio_test.cc)
- [tests/core/algorithm/diskann/diskann_searcher_test.cc](tests/core/algorithm/diskann/diskann_searcher_test.cc)
- [tests/core/interface/index_group_by_test.cc](tests/core/interface/index_group_by_test.cc)
- [tools/core/vecs_index_holder.h](tools/core/vecs_index_holder.h)

</details>



This page covers the design and implementation details of the DiskANN index and its asynchronous I/O mechanisms in zvec. The DiskANN implementation is production-ready and supports a disk-resident Approximate Nearest Neighbor (ANN) search engine using Product Quantization (PQ) chunks, batched asynchronous I/O with multiple backend types, and visit filters. The primary components include the builder, streamer, searcher, reducer, the searcher entity, `DiskAnnContext` for query state management, and a platform-abstracted aligned file reader supporting synchronous and asynchronous I/O backends.

---

## 1. Overview

DiskANN in zvec is a disk-resident ANN index that uses a specialized graph and PQ compression to store and search massive vectors efficiently on disk with high performance. It includes:

- A **builder** and **streamer** to construct and update the index on disk in a batched fashion [src/core/algorithm/diskann/diskann_streamer.h]().
- A **searcher entity** to execute search operations with an in-memory metadata and I/O layer [src/core/algorithm/diskann/diskann_searcher_entity.h]().
- A **reducer** component for distributed or multi-query result merging [src/core/algorithm/diskann/diskann_reducer.h]().
- The **`DiskAnnContext`** for managing query-specific state including top-$k$ heaps, buffers, I/O contexts, and visit filters [src/core/algorithm/diskann/diskann_context.h]().
- A **platform-aware file reader** supporting synchronous `pread()` and multiple asynchronous I/O backends (`io_uring`, `libaio`, and Windows IOCP) [src/core/algorithm/diskann/diskann_file_reader.h:67-151]().
- Utilization of **visit filters** (`VisitBloomFilter` and `VisitBitMap`) to track visited nodes during graph traversal efficiently [src/core/utility/visit_filter.h:41-224]().

Sources:
[src/core/algorithm/diskann/diskann_streamer.h]()
[src/core/algorithm/diskann/diskann_searcher_entity.h]()
[src/core/algorithm/diskann/diskann_reducer.h]()
[src/core/algorithm/diskann/diskann_context.h]()
[src/core/algorithm/diskann/diskann_file_reader.h:67-151]()
[src/core/utility/visit_filter.h:41-224]()

---

## 2. DiskANN Architecture and Components

### 2.1. Core DiskANN Components

- **`DiskAnnIndexer`**: The central orchestrator that depends on the `DiskAnnSearcherEntity` representing in-memory metadata and PQ tables [src/core/algorithm/diskann/diskann_indexer.cc:61-71](). It validates index parameters like `node_size`, `max_degree`, and `node_per_sector` [src/core/algorithm/diskann/diskann_indexer.cc:83-117]().
- **`DiskAnnContext`**: Holds per-query state, including query vectors, search result heaps, I/O contexts, and visited-node filters [src/core/algorithm/diskann/diskann_context.h]().
- **`DiskAnnEntity`**: Encapsulates loaded index files and is clonable for concurrent execution [src/core/algorithm/diskann/diskann_entity.h]().
- **PQ Chunks**: The index uses Product Quantization to compress vectors. Each chunk corresponds to a group of quantized vector components stored on disk and retrieved during search via batched I/O.
- **Visit Filters**: Track which graph nodes have been expanded during search to avoid revisits and enable pruning [src/core/utility/visit_filter.h:41-224]().

Sources:
[src/core/algorithm/diskann/diskann_indexer.cc:61-71]()
[src/core/algorithm/diskann/diskann_indexer.cc:83-117]()
[src/core/algorithm/diskann/diskann_context.h]()
[src/core/algorithm/diskann/diskann_entity.h]()
[src/core/utility/visit_filter.h:41-224]()

### 2.2. PQ Quantizer and Metadata Integration

DiskANN integrates with the `turbo` quantizer library to manage compressed vector codes. The utility class `DiskAnnUtil` resolves quantizer implementations from serialized metadata buffers using `DiskAnnUtil::quantizer_name_from_meta_buffer()` and initializes metrics using `DiskAnnUtil::quantizer_init_meta()` [src/core/algorithm/diskann/diskann_util.h:136-184]().

Sources:
[src/core/algorithm/diskann/diskann_util.h:136-184]()

### 2.3. Visit Filters

DiskANN uses visit filters to track graph nodes visited during search phases. These are implemented as:
- **`VisitBloomFilter`**: Space-efficient probabilistic membership filter [src/core/utility/visit_filter.h:41-161]().
- **`VisitBitMap`**: Explicit bitmap for visited nodes [src/core/utility/visit_filter.h:163-224]().

Filters can be reset, cleared, and resized dynamically based on maximum document counts and scan limits [src/core/utility/visit_filter.h:92-113](), [src/core/utility/visit_filter.h:198-218]().

Sources:
[src/core/utility/visit_filter.h:41-161]()
[src/core/utility/visit_filter.h:163-224]()
[src/core/utility/visit_filter.h:92-113]()
[src/core/utility/visit_filter.h:198-218]()

---

## 3. Asynchronous I/O Subsystem and File Readers

### 3.1. `AlignedFileReader` Interface

File reading is abstracted through the polymorphic interface `AlignedFileReader` (`src/core/algorithm/diskann/diskann_file_reader.h:130-151`). Its concrete platform subclasses implement aligned sector-level reading and batch submission:
- `LinuxAlignedFileReader`: Supports Linux async I/O backends `io_uring` and `libaio`, with synchronous fallback to `pread()` [src/core/algorithm/diskann/diskann_file_reader.h:156-183]().
- `WindowsAlignedFileReader`: Uses Windows native asynchronous overlapped I/O with I/O Completion Ports (IOCP) [src/core/algorithm/diskann/diskann_file_reader.h:185-197]().
- macOS relies on synchronous `pread()`.

Sources:
[src/core/algorithm/diskann/diskann_file_reader.h:130-151]()
[src/core/algorithm/diskann/diskann_file_reader.h:156-183]()
[src/core/algorithm/diskann/diskann_file_reader.h:185-197]()

### 3.2. I/O Backends and Priority

The backend selection priority on Linux is:
1. `io_uring` (raw kernel syscalls via `IoUringRing`) [src/ailego/io/iouring_loader.h:26-63]()
2. `libaio` (dynamically loaded via `dlopen`) [src/ailego/io/libaio_loader.h]()
3. `pread()` (synchronous fallback)

The active backend is logged exactly once per process startup to aid diagnostics via `log_diskann_io_backend()` [src/core/algorithm/diskann/diskann_file_reader.cc:49-86]().

Sources:
[src/ailego/io/iouring_loader.h:26-63]()
[src/ailego/io/libaio_loader.h]()
[src/core/algorithm/diskann/diskann_file_reader.cc:49-86]()

### 3.3. Batching and Pending Requests

The `PendingBatch` structure tracks submitted and completed requests across asynchronous batches [src/core/algorithm/diskann/diskann_file_reader.h:116-128](). Operations include:
- `read()`: Execute a vector of aligned read requests [src/core/algorithm/diskann/diskann_file_reader.h:137]().
- `submit()`: Submit an asynchronous batch [src/core/algorithm/diskann/diskann_file_reader.h:140]().
- `get_completed()`: Poll for completed I/O operations with a minimum completion count threshold [src/core/algorithm/diskann/diskann_file_reader.h:143]().
- `release_io_ctx()`: Release context resources (e.g., closing Windows handles) [src/core/algorithm/diskann/diskann_file_reader.h:147]().

Sources:
[src/core/algorithm/diskann/diskann_file_reader.h:116-128]()
[src/core/algorithm/diskann/diskann_file_reader.h:137]()
[src/core/algorithm/diskann/diskann_file_reader.h:140]()
[src/core/algorithm/diskann/diskann_file_reader.h:143]()
[src/core/algorithm/diskann/diskann_file_reader.h:147]()

---

## 4. Data Flow and Execution Pipeline

1. **Index Initialization:**
   - The index metadata and PQ compressed chunks are loaded into `DiskAnnSearcherEntity`.
   - `DiskAnnIndexer` instantiates the `PlatformAlignedFileReader` and sets up the corresponding platform backend [src/core/algorithm/diskann/diskann_indexer.cc:161-182]().
   - `IOContextReleaseGuard` manages RAII cleanup for file descriptors and context handles [src/core/algorithm/diskann/diskann_indexer.cc:38-57]().

2. **Query Setup:**
   - A `DiskAnnContext` is initialized for the query [src/core/algorithm/diskann/diskann_context.h]().
   - Query vectors are copied, transformed, and visit filters are set up.

3. **Graph Traversal and Batched I/O:**
   - During graph traversal, neighbor node identifiers are resolved to sector offsets.
   - `AlignedFileReader::submit()` or `read()` is called to fetch node data and PQ codes via `io_uring`, `libaio`, or `pread` [src/core/algorithm/diskann/diskann_file_reader.h:137-143]().
   - Completed I/O events are reaped, and distances are computed against query vectors.

4. **Result Aggregation:**
   - The top-$k$ heap (`topk_heap_`) dynamically tracks the closest neighbors while visit filters prevent redundant expansions.

Sources:
[src/core/algorithm/diskann/diskann_indexer.cc:38-57]()
[src/core/algorithm/diskann/diskann_indexer.cc:161-182]()
[src/core/algorithm/diskann/diskann_context.h]()
[src/core/algorithm/diskann/diskann_file_reader.h:137-143]()

---

## 5. Mermaid Diagrams

### 5.1 DiskANN System-to-Code Architecture Mapping

```mermaid
graph TD
  Index["DiskANN Index"] --> Indexer["DiskAnnIndexer\n(src/core/algorithm/diskann/diskann_indexer.cc)"]
  Index --> Entity["DiskAnnSearcherEntity\n(src/core/algorithm/diskann/diskann_searcher_entity.h)"]
  Index --> Context["DiskAnnContext\n(src/core/algorithm/diskann/diskann_context.h)"]
  Index --> Filter["Visit Filters\n(VisitBloomFilter / VisitBitMap\nsrc/core/utility/visit_filter.h)"]
  Index --> Reader["AlignedFileReader\n(src/core/algorithm/diskann/diskann_file_reader.h)"]

  Reader --> LinuxReader["LinuxAlignedFileReader"]
  Reader --> WinReader["WindowsAlignedFileReader"]

  LinuxReader --> IoUring["IoUringRing\n(src/ailego/io/iouring_loader.h)"]
  LinuxReader --> LibAio["libaio / pread"]

  Indexer -- "initializes" --> Entity
  Context -- "uses" --> Filter
  Context -- "issues batches" --> Reader
```

**Sources:**
[src/core/algorithm/diskann/diskann_indexer.cc]()
[src/core/algorithm/diskann/diskann_searcher_entity.h]()
[src/core/algorithm/diskann/diskann_context.h]()
[src/core/utility/visit_filter.h]()
[src/core/algorithm/diskann/diskann_file_reader.h]()
[src/ailego/io/iouring_loader.h]()

---

### 5.2 Asynchronous Read Flow and Backend Dispatch

```mermaid
sequenceDiagram
  participant Ctx as DiskAnnContext
  participant Idx as DiskAnnIndexer
  participant Reader as AlignedFileReader
  participant Ring as IoUringRing

  Ctx->>Idx: "Initialize search context"
  Idx->>Reader: "Open file via platform reader"
  Ctx->>Reader: "read(read_reqs, ctx, async=true)"
  Reader->>Ring: "execute(fd, read_reqs)"
  Ring-->>Reader: "Return completed SQEs via CQ ring"
  Reader-->>Ctx: "Buffers filled with node/PQ data"
  Ctx->>Ctx: "Compute distance & update topk_heap_"
```

**Sources:**
[src/core/algorithm/diskann/diskann_context.h]()
[src/core/algorithm/diskann/diskann_indexer.cc]()
[src/core/algorithm/diskann/diskann_file_reader.h]()
[src/ailego/io/iouring_loader.cc]()

---

## 6. Summary

The DiskANN subsystem in zvec integrates multi-platform asynchronous I/O backends (`io_uring`, `libaio`, Windows IOCP, and synchronous `pread`), product quantization, visit filter pruning, and structured execution contexts. This design enables scalable, high-throughput disk-resident vector search.

Sources:
[src/core/algorithm/diskann/diskann_file_reader.cc]()
[src/core/algorithm/diskann/diskann_file_reader.h]()
[src/core/algorithm/diskann/diskann_indexer.cc]()
[src/core/algorithm/diskann/diskann_context.h]()
[src/core/utility/visit_filter.h]()

---

# Page: Metrics and Quantization

# Metrics and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/metric/metric_params.h](src/core/metric/metric_params.h)
- [src/core/metric/quantized_integer_metric.cc](src/core/metric/quantized_integer_metric.cc)
- [src/core/metric/quantized_integer_metric_batch.h](src/core/metric/quantized_integer_metric_batch.h)
- [src/core/metric/quantized_integer_metric_matrix.h](src/core/metric/quantized_integer_metric_matrix.h)
- [src/core/metric/uniform_uint4_metric.cc](src/core/metric/uniform_uint4_metric.cc)
- [src/core/metric/uniform_uint8_metric.cc](src/core/metric/uniform_uint8_metric.cc)
- [src/core/quantizer/cosine_converter.cc](src/core/quantizer/cosine_converter.cc)
- [src/core/quantizer/cosine_reformer.cc](src/core/quantizer/cosine_reformer.cc)
- [src/core/quantizer/integer_quantizer_converter.cc](src/core/quantizer/integer_quantizer_converter.cc)
- [src/core/quantizer/integer_quantizer_reformer.cc](src/core/quantizer/integer_quantizer_reformer.cc)
- [src/core/quantizer/quantizer_params.h](src/core/quantizer/quantizer_params.h)
- [src/core/quantizer/record_quantizer.h](src/core/quantizer/record_quantizer.h)
- [src/core/quantizer/uniform_uint4_converter.cc](src/core/quantizer/uniform_uint4_converter.cc)
- [src/core/quantizer/uniform_uint4_reformer.cc](src/core/quantizer/uniform_uint4_reformer.cc)
- [src/core/quantizer/uniform_uint7_converter.cc](src/core/quantizer/uniform_uint7_converter.cc)
- [src/core/quantizer/uniform_uint7_reformer.cc](src/core/quantizer/uniform_uint7_reformer.cc)
- [src/include/zvec/turbo/turbo.h](src/include/zvec/turbo/turbo.h)
- [src/turbo/distance/avx512_vnni/uniform_uint4/quantize.cc](src/turbo/distance/avx512_vnni/uniform_uint4/quantize.cc)
- [src/turbo/distance/avx512_vnni/uniform_uint7/squared_euclidean.cc](src/turbo/distance/avx512_vnni/uniform_uint7/squared_euclidean.cc)
- [src/turbo/distance/avx512_vnni/uniform_uint8/squared_euclidean.cc](src/turbo/distance/avx512_vnni/uniform_uint8/squared_euclidean.cc)
- [src/turbo/distance/avx512_vnni/uniform_uint8/squared_euclidean.h](src/turbo/distance/avx512_vnni/uniform_uint8/squared_euclidean.h)
- [src/turbo/distance/neon/pq_quantizer_int8/pq_distance.cc](src/turbo/distance/neon/pq_quantizer_int8/pq_distance.cc)
- [src/turbo/quantizer/pq_int8_quantizer/pq_int8_quantizer.cc](src/turbo/quantizer/pq_int8_quantizer/pq_int8_quantizer.cc)
- [src/turbo/quantizer/pq_int8_quantizer/pq_int8_quantizer.h](src/turbo/quantizer/pq_int8_quantizer/pq_int8_quantizer.h)
- [src/turbo/quantizer/quantizer.h](src/turbo/quantizer/quantizer.h)
- [tests/core/metric/quantized_integer_metric_test.cc](tests/core/metric/quantized_integer_metric_test.cc)
- [tests/core/metric/uniform_uint7_metric_test.cc](tests/core/metric/uniform_uint7_metric_test.cc)
- [tests/core/metric/uniform_uint8_metric_test.cc](tests/core/metric/uniform_uint8_metric_test.cc)
- [tests/turbo/turbo_pq_int8_quantizer_test.cc](tests/turbo/turbo_pq_int8_quantizer_test.cc)

</details>



The purpose of this page is to detail the metric system (`SquaredEuclidean`, `InnerProduct`, `Cosine`, `MIPS`, `QuantizedInteger`, and uniform `uint4`/`uint7`/`uint8`) and the quantizer pipeline (`int8`/`int4` converters, cosine reformer, record quantizer, and Product Quantization INT8 / PQ-INT8) within the `zvec` core search engine.

---

## Metric System

The metric system defines how similarity or distance is computed between vectors. It uses the `IndexMetric` interface, with specific metric implementations created by the `IndexFactory`. The `IndexMeta` metadata directs which metric type to instantiate, supporting dense, sparse, and quantized vector scenarios.

### Supported Metrics

| Metric Name | Purpose / Description | Reference |
|---|---|---|
| `SquaredEuclidean` | Squared L2 distance $\|u-v\|^2$ suitable for dense, floating-point or quantized vectors. | [src/core/framework/index_factory.cc:48-108]() |
| `InnerProduct` | Dot product similarity or negative dot product distance. Works on floating-point vectors. | [src/core/framework/index_factory.cc:48-108]() |
| `Cosine` | Angular distance via normalized inner product, used for similarity where magnitude is not important. | [src/core/framework/index_factory.cc:48-108]() |
| `MipsSquaredEuclidean` | Maps Maximum Inner Product Search (MIPS) to an equivalent Euclidean distance metric for efficient retrieval on quantized data. | [src/core/framework/index_factory.cc:48-108]() |
| `QuantizedInteger` | Metric designed specifically for quantized (`INT8`/`INT4`) vectors with metadata tail, handling dequantization and efficient SIMD kernels. | [src/core/metric/quantized_integer_metric.cc:31-68]() |
| `UniformUint4` | Metric for uniformly quantized 4-bit unsigned integers, typically for Squared Euclidean distance. | [tests/core/metric/uniform_uint4_metric_test.cc:28-36]() |
| `UniformUint7` | Metric for uniformly quantized 7-bit unsigned integers, typically for Squared Euclidean distance. | [src/turbo/distance/avx512_vnni/uniform_uint7/squared_euclidean.cc:15-37]() |
| `UniformUint8` | Metric for uniformly quantized 8-bit unsigned integers, typically for Squared Euclidean distance. | [src/turbo/distance/avx512_vnni/uniform_uint8/squared_euclidean.h:21-33]() |

### Metric Dispatch and Implementation

Metric classes implement distance computations tailored for their data types. The factory method `IndexFactory::CreateMetric` dispatches the required metric by name as registered in metadata.

- Initialization validates the data types (`DT_FP32`, `DT_INT8`, etc.) and sets up method pointers for single and batch distance calculations.
- For quantized integer metrics (`QuantizedInteger`, `UniformUint4`, `UniformUint7`, `UniformUint8`), specialized accelerated kernels from `turbo` and `ailego` libraries are used where hardware permits. For example, `QuantizedIntegerMetric` leverages `turbo::get_distance_func` for AVX512VNNI optimized kernels for `SquaredEuclidean` and `Cosine` metrics on `DT_INT8` data [src/core/metric/quantized_integer_metric.cc:98-104](). `UniformUint7` and `UniformUint8` metrics also have AVX512-VNNI optimized implementations for squared Euclidean distance [src/turbo/distance/avx512_vnni/uniform_uint7/squared_euclidean.cc:15-37](), [src/turbo/distance/avx512_vnni/uniform_uint8/squared_euclidean.cc:15-34]().
- Support for batched SIMD distance calculation (`batch_distance()`) facilitates high throughput in graph/traversal-based queries.

#### Metric Interface Key Functions:

- `distance()`: Returns pointer to single distance function that computes distance between two vector pointers.
- `batch_distance()`: Returns batch distance function pointer optimized for SIMD.
- `is_matched()`: Checks compatibility between metric and index/query metadata.

### Diagram: Metric to Kernel Mapping (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        L1["SquaredEuclidean_L2"]
        L2["Cosine_Similarity"]
        L3["QuantizedInteger_Metric"]
        L4["UniformUint4_Metric"]
        L5["UniformUint7_Metric"]
        L6["UniformUint8_Metric"]
    end

    subgraph "CodeEntitySpace_zvec_core"
        M1["IndexMetric"]
        M2["IndexFactory::CreateMetric()"]
        M3["QuantizedIntegerMetric"]
        M4["QuantizedIntegerMetric::distance_matrix()"]
        M5["UniformUint4Metric"]
        M6["UniformUint7Metric"]
        M7["UniformUint8Metric"]
    end

    subgraph "MathKernels_ailego_turbo"
        K1["ailego::SquaredEuclideanDistanceMatrix"]
        K2["zvec::turbo::get_distance_func()"]
        K3["zvec::turbo::get_batch_distance_func()"]
        K4["turbo::avx512_vnni::uniform_squared_euclidean_uint4_distance"]
        K5["turbo::avx512_vnni::uniform_squared_euclidean_uint7_distance"]
        K6["turbo::avx512_vnni::uniform_squared_euclidean_uint8_distance"]
    end

    L1 -.-> M2
    L2 -.-> M2
    L3 -.-> M3
    L4 -.-> M5
    L5 -.-> M6
    L6 -.-> M7

    M2 -- "creates" --> M1
    M1 -- "distance() -> SIMD" --> K1
    M3 -- "calls" --> M4
    M4 -- "dispatches AVX512VNNI" --> K2
    M3 -- "batch_distance()" --> K3
    M5 -- "dispatches to" --> K4
    M6 -- "dispatches to" --> K5
    M7 -- "dispatches to" --> K6
```

Sources:
[src/core/framework/index_factory.cc:48-108](),
[src/core/metric/quantized_integer_metric.cc:31-68](),
[src/core/metric/quantized_integer_metric.cc:98-104](),
[src/turbo/distance/avx512_vnni/uniform_uint7/squared_euclidean.cc:15-37](),
[src/turbo/distance/avx512_vnni/uniform_uint8/squared_euclidean.h:21-33](),
[src/turbo/distance/avx512_vnni/uniform_uint8/squared_euclidean.cc:15-34](),
[tests/core/metric/uniform_uint4_metric_test.cc:28-36]()

---

## Quantization Pipeline

The quantization pipeline converts floating-point vectors into compact integer or half-float representations for efficient storage and search, while preserving vector semantics. It consists primarily of **Converters** (offline, training + transform) and **Reformers** (online, query transform).

### Converter (`IndexConverter`)

- Responsible for training (histograms, scales) and offline transformation of `FP32` data into `INT8`/`INT4` or `FP16` compressed formats [src/core/quantizer/uniform_uint7_converter.cc:107-150]().
- Common implementations:
  - `Int8StreamingConverter` and `Int4StreamingConverter`: Linear quantization with metadata tails via `RecordQuantizer` [src/core/quantizer/record_quantizer.h:24-88]().
  - `CosineConverterHolder`: Normalization + quantization with cosine-specific processing [src/core/quantizer/cosine_converter.cc:45-186]().
  - `UniformUint7Converter` and `UniformUint4Converter`: Convert `FP32` to uniformly quantized 7-bit or 4-bit unsigned integers using global scale and bias [src/core/quantizer/uniform_uint7_converter.cc:107-181](), [src/turbo/distance/avx512_vnni/uniform_uint4/quantize.cc:13-50]().
- They operate on `IndexHolder` interfaces wrapping vector data abstractions and produce new `IndexHolder` instances with compressed data.

### Metadata Tail and Dimension Augmentation

- Quantized vectors store appended metadata at the end of each vector's storage representing quantization parameters.
- Typical metadata tail elements (`INT8`/`INT4` via `RecordQuantizer`) include:
  - Scale (`extras[0]`): Reciprocal scale to revert quantization [src/core/quantizer/record_quantizer.h:73]().
  - Bias (`extras[1]`): Bias offset for quantization [src/core/quantizer/record_quantizer.h:74]().
  - Sum of quantized feature values (`extras[2]`): Used in squared norm calculations [src/core/quantizer/record_quantizer.h:75]().
  - Sum of squares of quantized feature values (`extras[3]`): For variance adjustments [src/core/quantizer/record_quantizer.h:78]().
- An extra integer sum is appended in `INT8` format for AVX512VNNI acceleration [src/core/quantizer/record_quantizer.h:79]().
- For cosine similarity, the tail includes an L2 norm float [src/core/quantizer/cosine_converter.cc:132-134](). Rotation (via the `Rotator`) is optionally applied for enhanced accuracy on cosine metrics [src/core/quantizer/cosine_converter.cc:153-155]().

### Reformer (`IndexReformer`)

- Converts incoming `FP32` queries at runtime into the quantized or transformed space compatible with the index [src/core/quantizer/uniform_uint7_reformer.cc:91-100]().
- Ensures that distance functions operate on homogeneous data types.
- Primary implementations:
  - `Int8StreamingReformer` and `Int4StreamingReformer`: Perform quantization of raw queries using the same parameters as converters.
  - `CosineReformer`: Applies vector normalization and optional rotation before quantization [src/core/quantizer/cosine_converter.cc:153-155]().
  - `UniformUint7Reformer`: Converts `FP32` queries to uniformly quantized int8 integers using calibrated scale and bias [src/core/quantizer/uniform_uint7_reformer.cc:43-72]().

### Product Quantization INT8 (PQ-INT8)

- Product Quantization (`PqInt8Quantizer`) decomposes high-dimensional vectors into multiple sub-vectors (`num_chunk`), quantizing each sub-vector independently via a codebook of 256 centroids (`uint8` codes) [tests/turbo/turbo_pq_int8_quantizer_test.cc:103-127]().
- Supports Asymmetric Distance Computation (ADC) where query lookup tables (`LUT`) are matched against compact code chunks using SIMD-accelerated kernels (`pq_adc_int8_distance_avx2`, `pq_adc_int8_distance_neon`, etc.) [tests/turbo/turbo_pq_int8_quantizer_test.cc:129-177](), [src/turbo/distance/neon/pq_quantizer_int8/pq_distance.cc:46-77]().

### Diagram: Vector Quantization Pipeline Data Flow

```mermaid
graph LR
    subgraph "Ingestion_Offline"
        V_FP32["Raw_FP32_Vectors"]
        C["IndexConverter::train()"]
        QR["RecordQuantizer::quantize_record()"]
        V_INT8["INT8_INT4_Uint7_Vectors + MetadataTail"]
        S["Segment_Storage"]
        
        V_FP32 --> C
        C --> QR
        QR --> V_INT8
        V_INT8 --> S
    end

    subgraph "Query_Online"
        Q_FP32["FP32_Query_Vector"]
        RF["IndexFactory::CreateReformer()"]
        R["IndexReformer::transform()"]
        Q_COMP["Quantized_Query_Vector"]
        M["IndexMetric::distance()"]
        Out["TopK_Results"]
        
        Q_FP32 --> RF
        RF --> R
        R --> Q_COMP
        Q_COMP --> M
        S --> M
        M --> Out
    end
```

Sources:
[src/core/quantizer/uniform_uint7_converter.cc:107-181](),
[src/core/quantizer/uniform_uint7_reformer.cc:43-127](),
[src/core/quantizer/record_quantizer.h:24-88](),
[src/core/quantizer/cosine_converter.cc:132-155](),
[tests/turbo/turbo_pq_int8_quantizer_test.cc:103-177](),
[src/turbo/distance/neon/pq_quantizer_int8/pq_distance.cc:46-77]()

---

## Key Classes and Functions

| Component | Description | Key Classes/Functions | File References |
|---|---|---|---|
| Metric Factory | Creates `IndexMetric` by name and metadata | `IndexFactory::CreateMetric()`, `IndexMetric` | [src/core/framework/index_factory.cc:48-108]() |
| QuantizedIntegerMetric | Metric implementation for INT8/INT4 vectors, batch SIMD distance interface | `QuantizedIntegerMetric::distance_matrix()`, etc. | [src/core/metric/quantized_integer_metric.cc:31-180]() |
| RecordQuantizer | Quantizes FP32 vectors into INT4/INT8 with metadata tails | `RecordQuantizer::quantize_record()`, `unquantize_record()` | [src/core/quantizer/record_quantizer.h:21-136]() |
| UniformUint7Converter | Computes global scale/bias for uniform 7-bit quantization | `UniformUint7Converter::train()`, `init()` | [src/core/quantizer/uniform_uint7_converter.cc:36-112]() |
| UniformUint7Reformer | Reformer for uniform 7-bit quantized int8 vectors | `UniformUint7Reformer::transform()`, `revert()` | [src/core/quantizer/uniform_uint7_reformer.cc:32-170]() |
| PqInt8Quantizer | Product quantization with int8 codebooks for ADC/SDC search | `PqInt8Quantizer`, `pq_adc_int8_distance` | [tests/turbo/turbo_pq_int8_quantizer_test.cc:53-177]() |

Sources:
[src/core/framework/index_factory.cc:48-108](),
[src/core/metric/quantized_integer_metric.cc:31-180](),
[src/core/quantizer/record_quantizer.h:21-136](),
[src/core/quantizer/uniform_uint7_converter.cc:36-112](),
[src/core/quantizer/uniform_uint7_reformer.cc:32-170](),
[tests/turbo/turbo_pq_int8_quantizer_test.cc:53-177]()

---

# Page: ailego Utility Library and Turbo Kernels

# ailego Utility Library and Turbo Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/include/zvec/ailego/internal/platform.h](src/include/zvec/ailego/internal/platform.h)
- [src/turbo/CMakeLists.txt](src/turbo/CMakeLists.txt)
- [src/turbo/turbo.cc](src/turbo/turbo.cc)
- [tests/core/metric/euclidean_metric_test.cc](tests/core/metric/euclidean_metric_test.cc)
- [tests/turbo/turbo_fp16_quantizer_test.cc](tests/turbo/turbo_fp16_quantizer_test.cc)

</details>



The `ailego` utility library forms the foundational internal utility and acceleration layer of the `zvec` codebase. It provides a broad suite of platform abstractions, SIMD-optimized math kernels, turbo-accelerated distance and quantization routines, as well as essential concurrency, buffer, and I/O utilities. Together, these components enable efficient and portable execution of vector computations and system-level operations that are critical for high-throughput approximate nearest neighbor (ANN) search and vector database workloads.

This page gives a concise high-level overview of the main `ailego` subsystems and their roles within `zvec`. For detailed technical descriptions and implementations, please refer to the child pages linked below.

---

## Platform Abstractions

The `ailego` platform layer encapsulates cross-architecture and cross-OS differences, exposing consistent APIs that simplify hardware feature detection, memory alignment, threading, and file operations.

- **CPU Feature Detection:**
  The class `CpuFeatures` performs runtime and compile-time detection of CPU capabilities including SSE, AVX, AVX2, AVX512 variants (VNNI, FP16), and ARM NEON support. It uses the CPUID instruction on x86 and auxiliary vector queries on ARM Linux to establish available SIMD instruction sets for dynamic dispatch [src/ailego/internal/cpu_features.cc:1-78]().

- **Bit Manipulation Macros:**
  Compiler intrinsics for operations such as count-leading-zeros (`clz`), count-trailing-zeros (`ctz`), population count, and byte-swapping are defined portably across MSVC and GCC/Clang to maximize performance on 32/64-bit values [src/include/zvec/ailego/internal/platform.h:170-247]().

- **Memory Alignment:**
  Functions for aligned allocation and deallocation (`ailego_aligned_malloc`, `ailego_aligned_free`) abstract platform differences ensuring SIMD-friendly memory layouts on Windows and POSIX systems [src/include/zvec/ailego/internal/platform.h:230-266]().

- **Thread Yielding and Concurrency Primitives:**
  Low-level thread primitives like `ailego_yield()` provide efficient thread yielding by using CPU instructions or schedulers appropriate for the target architecture [src/include/zvec/ailego/internal/platform.h:207-219]().

- **File and OS Helpers:**
  The library offers cross-platform file handling utilities, directory operations, process locking (e.g., PID files, file locks), and executable path retrieval, foundational for concurrency-safe I/O and daemonization [src/ailego/utility/file_helper.cc:229-267]().

### Platform Abstraction and Code Entities
```mermaid
graph TD
    subgraph "Platform_Abstraction"
        CpuFeatures["CpuFeatures"] --> CPUFlags["CPU_Flags"]
        MemoryAlign["Memory_Alignment"] --> AlignedMalloc["ailego_aligned_malloc"]
        BitOps["Bit_Manipulation"] --> BitIntrinsics["ailego_ctz32"]
        ThreadYield["Thread_Yielding"] --> YieldCall["ailego_yield"]
        FileHelpers["File_Helpers"] --> FileAPIs["File_APIs"]
    end

    subgraph "Runtime_Hardware_Detection"
        CPUFlags -- "runtime flags" --> SimdDispatch["SimdDispatch"]
    end
```

Sources:
- [src/include/zvec/ailego/internal/platform.h:1-576]()
- [src/ailego/internal/cpu_features.cc:1-78]()
- [src/ailego/utility/file_helper.cc:229-267]()

---

## SIMD Math Kernels

The math kernel layer implements core routines for vector and distance computations, carefully optimized across SIMD instruction sets and data types.

- **Distance Computations:**
  Multiple distance metric implementations support numeric formats including `float32`, `float16`, `int8`, and `int4`. These kernels exploit vector instructions on SSE, AVX2, AVX512 (including FP16 extensions), and ARM NEON to achieve high throughput for batched and single distance computations [src/ailego/math_batch/inner_product_distance_batch.h:24-90](), [src/ailego/math/fht_dispatch.cc:14-151](), [src/ailego/math/fht_avx512.cc:15-132]().

- **Fast Hadamard Transform (FHT):**
  FHT kernels perform fast orthonormal rotations for dimensionality reduction or distance transform computations. These are implemented with specialized SIMD paths including NEON for ARM64 (`fht_rotate_neon`), SSE, AVX2, AVX512 and scalar fallbacks [src/turbo/distance/neon/rotate/fht/fht.cc:15-169](), [src/ailego/math/fht_avx512.cc:15-132]().

- **Batch & Matrix Interfaces:**
  Batch distance matrices and inner product computations employ prefetching and aligned loads/stores to maximize data throughput and cache locality for ANN algorithms.

For comprehensive kernel details, see **[SIMD Math Kernels](#5.1)**.

### SIMD Math Kernels and Dispatch
```mermaid
graph TD
    subgraph "Math_Kernels"
        Euclidean["EuclideanDistanceMatrix"] --> SIMD["SimdIntrinsics"]
        InnerProduct["InnerProductMatrix"] --> SIMD
        MIPS["MipsEuclideanDistanceMatrix"] --> SIMD
        FHT["FastHadamardTransform"] --> SIMD
    end

    subgraph "SIMD_Backends"
        SIMD --> SSE["SseKernels"]
        SIMD --> AVX2["Avx2Kernels"]
        SIMD --> AVX512["Avx512Kernels"]
        SIMD --> NEON["ArmNeonKernels"]
    end

    subgraph "Supported_Data_Types"
        FP32["Float32"] --> SIMD
        FP16["Float16"] --> SIMD
        INT8["Int8"] --> SIMD
        INT4["Int4"] --> SIMD
    end
```

Sources:
- [src/ailego/math_batch/inner_product_distance_batch.h:24-90]()
- [src/ailego/math/fht_dispatch.cc:14-151]()
- [src/ailego/math/fht_avx512.cc:15-132]()
- [src/turbo/distance/neon/rotate/fht/fht.cc:15-169]()

---

## Turbo Acceleration Layer

On top of SIMD math kernels, the turbo layer (`zvec_turbo`) specializes in ultra-fast distance and quantization routines finely tuned for current generation CPU instruction sets:

- **ISA-Specific Turbo Kernels:**
  Implements highly optimized distance kernels for SSE2, AVX2, AVX512 (including VNNI and FP16), and NEON targeting various input types: `fp32`, `fp16`, `int8`, `int4`, and product quantization (PQ). The `zvec::turbo::DistanceFunc` and `zvec::turbo::BatchDistanceFunc` types define the interfaces for these kernels [src/include/zvec/turbo/turbo.h:46-50]().

- **Quantizer Implementations:**
  Supports quantization schemes including `kUint7`, `kUint4`, `kPQ`, and `kPQFast`. Preprocessing and reformer routines convert data and queries for accelerated approximate search [src/include/zvec/turbo/turbo.h:120-156](). The `zvec::turbo::UniformQuantizeFunc` and `zvec::turbo::UniformUint4QuantizeFunc` define the function pointers for these operations [src/include/zvec/turbo/turbo.h:56-64]().

- **Metadata Tail Layout:**
  Stores per-vector metadata such as scale factors and correction terms in tail sections enabling precise post-processing of quantized distances [src/core/quantizer/quantizer_params.h:123-126]().

- **Runtime Kernel Dispatch:**
  A flexible dispatch system selects optimal turbo kernels based on detected CPU features, query characteristics, and index configuration via functions like `turbo::get_distance_func` [src/core/metric/uniform_uint4_metric.cc:91-104]().

See **[Turbo Acceleration Layer](#5.2)** for an in-depth treatment.

Sources:
- [src/include/zvec/turbo/turbo.h:1-157]()
- [src/core/quantizer/quantizer_params.h:1-157]()
- [src/core/quantizer/uniform_uint7_reformer.cc:26-192]()
- [src/core/quantizer/uniform_uint7_converter.cc:1-180]()
- [src/core/quantizer/uniform_uint4_reformer.cc:53-178]()
- [src/core/quantizer/uniform_uint4_converter.cc:1-195]()
- [src/turbo/distance/avx512_vnni/uniform_uint4/quantize.cc:1-50]()
- [src/core/metric/uniform_uint4_metric.cc:91-104]()
- [src/core/metric/metric_params.h:1-50]()

---

## Concurrency, Buffers and I/O Utilities

`ailego` also provides robust infrastructure for concurrency control, memory management, and platform I/O abstraction:

- **Concurrency Primitives:**
  Includes `ThreadQueue` with priority scheduling, `ThreadPool` for thread management, and utilities like `ElapsedTime` for precise timing measurements [src/ailego/algorithm/lloyd_cluster.h:50-210]().

- **Buffer Management:**
  A sophisticated `BufferPool` manages memory with block eviction policies and vector page tables, backed by `BufferStorage` and `ConcurrentQueue` containers.

- **I/O and Logging:**
  Abstractions over file operations unify file/mmap support across platforms, including modern Linux `io_uring` backends and generic I/O dispatch. Facilities like `PidFile`, `FileLock`, and logging utilities ensure concurrency-safe process management and diagnostics [src/ailego/io/file.cc:130-196]().

Refer to **[Concurrency, Buffers and I/O Utilities](#5.3)** for details.

### Concurrency and Buffer Components
```mermaid
graph TD
    ThreadPool["ThreadPool"]
    ThreadQueue["ThreadQueue"]
    ElapsedTime["ElapsedTime"]
    BufferPool["BufferPool"]
    BufferStorage["BufferStorage"]
    ConcurrentQueue["ConcurrentQueue"]
    PidFile["PidFile"]
    FileLock["FileLock"]
    
    ThreadPool --> ThreadQueue
    BufferPool --> BufferStorage --> ConcurrentQueue
    PidFile --> FileLock
```

Sources:
- [src/ailego/algorithm/lloyd_cluster.h:50-210]()
- [src/ailego/io/file.cc:130-196]()

---

# Summary

The `ailego` utility library within `zvec` is a foundational subsystem combining:

- Portable **platform abstractions** for CPU architecture detection, aligned memory, threading, and systems interfaces.
- Highly optimized **SIMD math kernels** implementing fast vector distance and transform routines with broad instruction set support for FP32/FP16/INT8/INT4 data.
- A cutting-edge **turbo acceleration layer** (`zvec_turbo`) specializing in ISA-accelerated integer distance kernels and quantization.
- Core **concurrency and buffer management utilities** that handle multithreaded task scheduling, memory pooling, and safe I/O operations.

These layers work synergistically to enable efficient and scalable ANN search in `zvec`. For comprehensive technical details, please consult the respective child pages:

- **[SIMD Math Kernels](#5.1)**
- **[Turbo Acceleration Layer](#5.2)**
- **[Concurrency, Buffers and I/O Utilities](#5.3)**

---

**Sources:**

- [src/include/zvec/ailego/internal/platform.h:1-576]()
- [src/ailego/internal/cpu_features.cc:1-78]()
- [src/ailego/math_batch/inner_product_distance_batch.h:24-90]()
- [src/ailego/math/fht_dispatch.cc:14-151]()
- [src/ailego/math/fht_avx512.cc:15-132]()
- [src/turbo/distance/neon/rotate/fht/fht.cc:15-169]()
- [src/include/zvec/turbo/turbo.h:1-157]()
- [src/core/quantizer/quantizer_params.h:1-157]()
- [src/core/quantizer/uniform_uint7_reformer.cc:26-192]()
- [src/core/quantizer/uniform_uint7_converter.cc:1-180]()
- [src/core/quantizer/uniform_uint4_reformer.cc:53-178]()
- [src/core/quantizer/uniform_uint4_converter.cc:1-195]()
- [src/turbo/distance/avx512_vnni/uniform_uint4/quantize.cc:1-50]()
- [src/core/metric/uniform_uint4_metric.cc:91-104]()
- [src/core/metric/metric_params.h:1-50]()
- [src/ailego/algorithm/lloyd_cluster.h:50-210]()
- [src/ailego/io/file.cc:130-196]()

---

# Page: SIMD Math Kernels

# SIMD Math Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ailego/math/distance_matrix_fp16.i](src/ailego/math/distance_matrix_fp16.i)
- [src/ailego/math/euclidean_distance_matrix.h](src/ailego/math/euclidean_distance_matrix.h)
- [src/ailego/math/euclidean_distance_matrix_fp32_dispatch.cc](src/ailego/math/euclidean_distance_matrix_fp32_dispatch.cc)
- [src/ailego/math/euclidean_distance_matrix_fp32_neon.cc](src/ailego/math/euclidean_distance_matrix_fp32_neon.cc)
- [src/ailego/math/inner_product_matrix.h](src/ailego/math/inner_product_matrix.h)
- [src/ailego/math/inner_product_matrix_fp16.cc](src/ailego/math/inner_product_matrix_fp16.cc)
- [src/ailego/math/inner_product_matrix_fp32.cc](src/ailego/math/inner_product_matrix_fp32.cc)
- [src/ailego/math/inner_product_matrix_fp32_dispatch.cc](src/ailego/math/inner_product_matrix_fp32_dispatch.cc)
- [src/ailego/math/inner_product_matrix_fp32_neon.cc](src/ailego/math/inner_product_matrix_fp32_neon.cc)
- [src/ailego/math/matrix_utility.i](src/ailego/math/matrix_utility.i)
- [src/ailego/math/mips_euclidean_distance_matrix_fp16_neon.cc](src/ailego/math/mips_euclidean_distance_matrix_fp16_neon.cc)
- [src/ailego/math/mips_euclidean_distance_matrix_fp32_dispatch.cc](src/ailego/math/mips_euclidean_distance_matrix_fp32_dispatch.cc)
- [src/ailego/math/mips_euclidean_distance_matrix_fp32_neon.cc](src/ailego/math/mips_euclidean_distance_matrix_fp32_neon.cc)
- [src/ailego/math/norm1_matrix_fp16.cc](src/ailego/math/norm1_matrix_fp16.cc)
- [src/ailego/math/norm1_matrix_fp32.cc](src/ailego/math/norm1_matrix_fp32.cc)
- [src/ailego/math/norm2_matrix_fp16.cc](src/ailego/math/norm2_matrix_fp16.cc)
- [src/ailego/math_batch/cosine_distance_batch.h](src/ailego/math_batch/cosine_distance_batch.h)
- [src/ailego/math_batch/distance_batch.h](src/ailego/math_batch/distance_batch.h)
- [src/ailego/math_batch/distance_batch_math.h](src/ailego/math_batch/distance_batch_math.h)
- [src/ailego/math_batch/euclidean_distance_batch.h](src/ailego/math_batch/euclidean_distance_batch.h)
- [src/ailego/math_batch/euclidean_distance_batch_dispatch.cc](src/ailego/math_batch/euclidean_distance_batch_dispatch.cc)
- [src/ailego/math_batch/euclidean_distance_batch_impl_fp16_avx2.cc](src/ailego/math_batch/euclidean_distance_batch_impl_fp16_avx2.cc)
- [src/ailego/math_batch/euclidean_distance_batch_impl_fp16_avx512.cc](src/ailego/math_batch/euclidean_distance_batch_impl_fp16_avx512.cc)
- [src/ailego/math_batch/euclidean_distance_batch_impl_fp16_avx512fp16.cc](src/ailego/math_batch/euclidean_distance_batch_impl_fp16_avx512fp16.cc)
- [src/ailego/math_batch/euclidean_distance_batch_impl_fp32_avx2.cc](src/ailego/math_batch/euclidean_distance_batch_impl_fp32_avx2.cc)
- [src/ailego/math_batch/euclidean_distance_batch_impl_fp32_avx512.cc](src/ailego/math_batch/euclidean_distance_batch_impl_fp32_avx512.cc)
- [src/ailego/math_batch/inner_product_distance_batch.h](src/ailego/math_batch/inner_product_distance_batch.h)
- [src/ailego/math_batch/inner_product_distance_batch_impl_fp16_avx2.cc](src/ailego/math_batch/inner_product_distance_batch_impl_fp16_avx2.cc)
- [src/ailego/math_batch/inner_product_distance_batch_impl_fp16_avx512.cc](src/ailego/math_batch/inner_product_distance_batch_impl_fp16_avx512.cc)
- [src/ailego/math_batch/inner_product_distance_batch_impl_fp32_avx2.cc](src/ailego/math_batch/inner_product_distance_batch_impl_fp32_avx2.cc)
- [src/ailego/math_batch/inner_product_distance_batch_impl_int8_avx2.cc](src/ailego/math_batch/inner_product_distance_batch_impl_int8_avx2.cc)
- [src/ailego/math_batch/inner_product_distance_batch_impl_int8_avx512fp16.cc](src/ailego/math_batch/inner_product_distance_batch_impl_int8_avx512fp16.cc)

</details>



The SIMD Math Kernels form the foundational acceleration layer of the `zvec` search engine. This internal library, primarily under `src/ailego/math` and `src/ailego/math_batch`, delivers hardware-optimized, high-throughput implementations of distance and vector operations critical for ANN (Approximate Nearest Neighbor) search indexing and querying. It targets diverse CPU architectures including x86_64 and ARM64 and supports multiple numeric types such as FP32, FP16, INT8, and INT4.

The kernels cover core distance matrix calculations (Euclidean, Inner Product, MIPS-based), matrix norm computations, Fast Hadamard Transform (FHT) rotation kernels, and batch-level dispatch with software prefetching and wide parallelism. The runtime dispatch mechanism dynamically selects the best available SIMD instruction set (SSE, AVX, AVX512, AVX512FP16, VNNI, or NEON) to maximize throughput.

---

## Architecture and Dispatch Overview

The SIMD math layer is composed of a set of templated matrix classes that implement concrete distance computations and transformations:

- `EuclideanDistanceMatrix<T,M,N>` — Squared Euclidean distance kernels.
- `InnerProductMatrix<T,M,N>` — Inner product (dot product) kernels.
- `MipsSquaredEuclideanDistanceMatrix<T,M,N>` — MIPS-related spherical/quadratic injection distance kernels.
- `Norm1Matrix<T,M>` and `Norm2Matrix<T,M>` — Vector norm (L1, L2) computations.
- Specialized batch kernels in `DistanceBatch` namespace for efficient one-to-many computations with prefetch.

These classes specialize for data types (`float`, `ailego::Float16`, `int8_t`) and vary vectorization batch width (`M`, `N` template parameters). They internally encapsulate SIMD intrinsics and manual loop unrolling for maximum instruction-level parallelism.

At runtime, the kernel dispatch reads CPU features from `CpuFeatures` (e.g., SSE, AVX512F, AVX512FP16, NEON) and selects the most optimized version, falling back to scalar if needed. This enables a single codebase to deploy seamlessly on diverse hardware with adaptive performance.

```mermaid
graph TD
  subgraph "DistanceKernels"
    EDM["SquaredEuclideanDistanceMatrix"]
    IPM["InnerProductMatrix"]
    MIPS["MipsSquaredEuclideanDistanceMatrix"]
    NORM1["Norm1Matrix"]
    NORM2["Norm2Matrix"]
  end

  subgraph "BatchDistanceDispatch"
    DB_INNER["InnerProductDistanceBatch"]
    DB_EUCLIDEAN["EuclideanDistanceBatch"]
    DB_SQEUCLIDEAN["SquaredEuclideanDistanceBatch"]
  end

  subgraph "InstructionSets"
    SSE["SSE"]
    AVX["AVX"]
    AVX512["AVX512"]
    NEON["NEON"]
    SCALAR["ScalarFallback"]
  end

  subgraph "ImplementationFiles"
    EDM_F["euclidean_distance_matrix.h"]
    IPM_F["inner_product_matrix.h"]
    NORM1_F["norm1_matrix_fp32.cc"]
    NORM2_F["norm2_matrix_fp16.cc"]
    DB_IP_F["inner_product_distance_batch.h"]
  end

  EDM --> EDM_F
  IPM --> IPM_F
  NORM1 --> NORM1_F
  NORM2 --> NORM2_F
  DB_INNER --> DB_IP_F

  EDM_F --> SSE
  EDM_F --> AVX
  EDM_F --> AVX512
  EDM_F --> NEON
  EDM_F --> SCALAR

  IPM_F --> SSE
  IPM_F --> AVX
  IPM_F --> AVX512
  IPM_F --> NEON
  IPM_F --> SCALAR
```

Sources:
[src/ailego/math_batch/distance_batch.h:28-64](),
[src/ailego/math_batch/inner_product_distance_batch.h:30-89](),
[src/ailego/math/norm1_matrix_fp32.cc:60-80](),
[src/ailego/math/norm2_matrix_fp16.cc:58-88]()

---

## Distance Metric Kernels

### Euclidean Distance Matrix

`SquaredEuclideanDistanceMatrix<T,M,N>` computes squared L2 distances between vectors:

- Implements SIMD optimized versions per platform:
  - SSE kernels with `_mm_fmadd_ps` intrinsics and aligned loads [src/ailego/math/euclidean_distance_matrix.h:150-173]().
  - AVX and AVX512 versions using wider vector registers.
  - ARM NEON versions that utilize NEON intrinsics loading vector registers concurrently.
- Provides specialized packing tricks for INT8 to accelerate dimension-wise subtraction, square, and sum [src/ailego/math/euclidean_distance_matrix.h:175-224]().
- Dispatches to the best kernel at runtime via CPU feature detection.

### Inner Product Matrix

`InnerProductMatrix<T,M,N>` implements dot product computations:

- The FP32 SSE version accumulates register blocks with `_mm_fmadd_ps` handling vector data per loop iteration [src/ailego/math/inner_product_matrix.h:43-60]().
- FP16 versions use conversion between FP16 storage and FP32 FMA instructions (AVX2 with F16C) or native FP16 compute instructions on AVX512FP16 [src/ailego/math/inner_product_matrix.h:104-111]().
- INT8 dot products correctly handle signed 8-bit values and rely partially on VNNI for AVX512 [src/ailego/math/inner_product_matrix.h:94-101]().

### Norm Computations

Norm classes compute vector norms useful for normalization or other distance metrics:

- `Norm1Matrix` calculates L1 norm (sum of absolute values) using SIMD absolute instructions with SSE, AVX, AVX512, and NEON kernels [src/ailego/math/norm1_matrix_fp32.cc:41-80](), [src/ailego/math/norm1_matrix_fp16.cc:62-88]().
- `Norm2Matrix` and `SquaredNorm2Matrix` compute L2 norm and squared L2 norm with fused multiply-add SIMD instructions [src/ailego/math/norm2_matrix_fp16.cc:23-88]().

Sources:
[src/ailego/math/euclidean_distance_matrix.h:35-62,150-224](),
[src/ailego/math/inner_product_matrix.h:43-121](),
[src/ailego/math/norm1_matrix_fp32.cc:41-80](),
[src/ailego/math/norm1_matrix_fp16.cc:62-88](),
[src/ailego/math/norm2_matrix_fp16.cc:23-88]()

---

## Batch Distance Interface

To support efficient batch distance computations (one query vector against many candidates), the library provides batch interface wrappers in the `DistanceBatch` namespace.

### Design and Flow

- The `BaseDistance` template dispatches at compile-time to metric-specific batch compute classes such as `InnerProductDistanceBatch`, `EuclideanDistanceBatch`, or `SquaredEuclideanDistanceBatch` [src/ailego/math_batch/distance_batch.h:25-64]().
- Each batch class processes vectors in fixed-size groups to balance CPU pipeline utilization and memory bandwidth.
- Uses software prefetching via `ailego_prefetch` to load memory for future batches ahead of time [src/ailego/math_batch/inner_product_distance_batch.h:30-38]().

### Batch Compute Example: Inner Product

- Each batch kernel loads the query vector into SIMD registers and accumulates dot products against multiple candidate vectors.
- For FP16, `compute_one_to_many_inner_product_avx512f_fp16` and `compute_one_to_many_inner_product_avx2_fp16` use AVX2 or AVX512F intrinsics to convert FP16 to FP32 and perform FMA operations [src/ailego/math_batch/inner_product_distance_batch_impl_fp16_avx512.cc:26-117](), [src/ailego/math_batch/inner_product_distance_batch_impl_fp16_avx2.cc:25-97]().
- For INT8, `compute_one_to_many_inner_product_avx2_int8` leverages AVX2 `_mm256_madd_epi16` for multiplication and accumulation [src/ailego/math_batch/inner_product_distance_batch_impl_int8_avx2.cc:25-93](), and AVX512 VNNI `_mm512_dpbusd_epi32` for efficient dot products [src/ailego/math_batch/inner_product_distance_batch_impl_int8_avx512fp16.cc:50-92]().
- A query preprocessing function `compute_one_to_many_inner_product_avx512_vnni_int8_query_preprocess` is provided for INT8 AVX512 VNNI to adjust query values for optimal VNNI instruction usage [src/ailego/math_batch/inner_product_distance_batch_impl_int8_avx512fp16.cc:24-47]().

### Batch Execution Dataflow

```mermaid
sequenceDiagram
    participant Search as "IndexSearcher"
    participant Base as "BaseDistance::ComputeBatch"
    participant Batch as "InnerProductDistanceBatch"
    participant Impl as "InnerProductDistanceBatchImpl"
    participant Memory as "ValueType Storage"

    Search->>Base: "_ComputeBatch(m, q, num, dim, out)"
    Base->>Batch: "ComputeBatch(vecs, query, num_vecs, dim, results)"
    loop For each batch slice
        Batch->>Impl: "compute_one_to_many(query, ptrs, prefetch_ptrs, dim, sums)"
        Impl->>Memory: Load candidate vectors & prefetch
        Impl->>Impl: Compute dot products via FMA / VNNI
        Impl->>Impl: Horizontal add / reduction
    end
    Impl->>Search: Return computed distances array
```

Sources:
[src/ailego/math_batch/distance_batch.h:25-64](),
[src/ailego/math_batch/inner_product_distance_batch.h:30-89](),
[src/ailego/math_batch/inner_product_distance_batch_impl_fp16_avx512.cc:26-117](),
[src/ailego/math_batch/inner_product_distance_batch_impl_int8_avx512fp16.cc:24-92](),
[src/ailego/math_batch/inner_product_distance_batch_impl_fp16_avx2.cc:25-97](),
[src/ailego/math_batch/inner_product_distance_batch_impl_int8_avx2.cc:25-93]()

---

## Supported Data Types & SIMD Backend Support Matrix

| Data Type | SSE Support | AVX/AVX2 Support | AVX512 Support | NEON Support |
|-----------|-------------|------------------|----------------|--------------|
| FP32      | Yes         | Yes              | AVX512F        | Yes          |
| FP16      | Fallback    | AVX2 (conversion)| AVX512F + AVX512FP16 | Yes    |
| INT8      | Yes         | Yes              | AVX512 VNNI    | Yes          |
| INT4      | Limited     | Limited          | Planned        | Limited      |

Sources:
[src/ailego/math_batch/inner_product_distance_batch.h:91-142](),
[src/ailego/math/norm1_matrix_fp16.cc:73-89]()

---

## Vector Math Utilities

Several helper functions encapsulate frequently used SIMD operations:

- **Horizontal addition and maximum functions** (e.g., `HorizontalAdd_FP32_V256`, `HorizontalAdd_INT32_V128`) in `matrix_utility.i` to reduce vector registers down to scalar values [src/ailego/math/matrix_utility.i:38-66]().
- **Bitwise absolute value of FP32** via masking sign bit with `0x7fffffffu` using SIMD `and` instructions [src/ailego/math/matrix_utility.i:22-27]().
- **Vertical population count functions** (`VerticalPopCount_INT8_V128`, etc.) supporting bit-level operations [src/ailego/math/matrix_utility.i:82-122]().

Sources:
[src/ailego/math/matrix_utility.i:20-152]()

---

# Page: Turbo Acceleration Layer

# Turbo Acceleration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ailego/internal/cpu_features.cc](src/ailego/internal/cpu_features.cc)
- [src/ailego/internal/cpu_features.h](src/ailego/internal/cpu_features.h)
- [src/turbo/CMakeLists.txt](src/turbo/CMakeLists.txt)
- [src/turbo/distance/avx512_fp16/fp16/common.h](src/turbo/distance/avx512_fp16/fp16/common.h)
- [src/turbo/distance/avx512_fp16/fp16/cosine.cc](src/turbo/distance/avx512_fp16/fp16/cosine.cc)
- [src/turbo/distance/avx512_fp16/fp16/cosine.h](src/turbo/distance/avx512_fp16/fp16/cosine.h)
- [src/turbo/distance/avx512_fp16/fp16/inner_product.cc](src/turbo/distance/avx512_fp16/fp16/inner_product.cc)
- [src/turbo/distance/avx512_fp16/fp16/inner_product.h](src/turbo/distance/avx512_fp16/fp16/inner_product.h)
- [src/turbo/distance/avx512_fp16/fp16/squared_euclidean.cc](src/turbo/distance/avx512_fp16/fp16/squared_euclidean.cc)
- [src/turbo/distance/avx512_fp16/fp16/squared_euclidean.h](src/turbo/distance/avx512_fp16/fp16/squared_euclidean.h)
- [src/turbo/distance/common/fht_common.h](src/turbo/distance/common/fht_common.h)
- [src/turbo/distance/neon_fp16/fp16/cosine.cc](src/turbo/distance/neon_fp16/fp16/cosine.cc)
- [src/turbo/distance/neon_fp16/fp16/cosine.h](src/turbo/distance/neon_fp16/fp16/cosine.h)
- [src/turbo/distance/neon_fp16/fp16/fp32_batch.h](src/turbo/distance/neon_fp16/fp16/fp32_batch.h)
- [src/turbo/distance/neon_fp16/fp16/inner_product.cc](src/turbo/distance/neon_fp16/fp16/inner_product.cc)
- [src/turbo/distance/neon_fp16/fp16/inner_product.h](src/turbo/distance/neon_fp16/fp16/inner_product.h)
- [src/turbo/distance/neon_fp16/fp16/squared_euclidean.cc](src/turbo/distance/neon_fp16/fp16/squared_euclidean.cc)
- [src/turbo/distance/neon_fp16/fp16/squared_euclidean.h](src/turbo/distance/neon_fp16/fp16/squared_euclidean.h)
- [src/turbo/turbo.cc](src/turbo/turbo.cc)
- [tests/core/metric/euclidean_metric_test.cc](tests/core/metric/euclidean_metric_test.cc)
- [tests/turbo/turbo_fp16_quantizer_test.cc](tests/turbo/turbo_fp16_quantizer_test.cc)
- [tests/turbo/turbo_fp32_quantizer_test.cc](tests/turbo/turbo_fp32_quantizer_test.cc)
- [tests/turbo/turbo_int4_quantizer_test.cc](tests/turbo/turbo_int4_quantizer_test.cc)
- [tests/turbo/turbo_int8_quantizer_test.cc](tests/turbo/turbo_int8_quantizer_test.cc)
- [tests/turbo/turbo_neon_distance_test.cc](tests/turbo/turbo_neon_distance_test.cc)

</details>



The **Turbo Acceleration Layer** (`zvec_turbo`) provides high-performance distance and quantization kernels specialized per-ISA (Instruction Set Architecture) for vector similarity search in the zvec library. It includes runtime-dispatchable implementations for various hardware capabilities such as SSE2, AVX2, AVX512, AVX512_VNNI, AVX512_FP16, and ARM NEON, covering multiple data and quantization types including FP32, FP16, INT8, INT4, and Product Quantization (PQ). Additionally, it offers quantizers, query preprocessors, and metadata tail layouts supporting efficient vector encoding and decoding.

---

## Purpose and Scope

This module accelerates distance computations critical for ANN (Approximate Nearest Neighbor) search by selecting and executing the best available SIMD kernel for the executing CPU's architecture dynamically at runtime. It supports diverse numeric data formats and quantization schemes with consistent APIs and provides:

- Distance kernels for various metrics (e.g., squared Euclidean, cosine, inner product) specialized by data type and quantization.
- Quantizers including `Int8Quantizer`, `Int4Quantizer`, `Fp16Quantizer`, and `PqInt8Quantizer` that compress and encode vectors efficiently.
- Metadata tail layouts appended to quantized vectors storing auxiliary data (scales, biases, sums) enabling fast exact distance computation.
- Query preprocessors for runtime transformations (e.g., INT8 to UINT8 shift for `dpbusd` instructions).
- A runtime dispatcher that selects kernels based on metric, data format, quantization, and CPU features.

This layer is a core low-level acceleration foundation for zvec's ANN indexes, bridging hardware-aware vector computations with the higher-level core and database layers.

Sources: 
[src/turbo/turbo.cc:105-138](), [src/turbo/CMakeLists.txt:24-44]()

---

## 1. Implementation Architecture and Runtime Dispatch

The turbo layer is organized as a unified facade over multiple ISA-specific implementations (`src/turbo/turbo.cc`). Each kernel implementation resides in a dedicated source directory, e.g.:

- `distance/sse2/`
- `distance/avx2/`
- `distance/avx512/`
- `distance/avx512_vnni/`
- `distance/avx512_fp16/`
- `distance/neon/`
- `distance/neon_fp16/`
- `distance/scalar/`

These implementations compile separately with appropriate compiler flags detected and set by the build system (`src/turbo/CMakeLists.txt`). This enables optimal vector instructions per source file without inflating the baseline binary:

```cmake
if(NOT ANDROID AND AUTO_DETECT_ARCH AND _TURBO_TARGET_ARCH MATCHES "^(x86|x64)$")
  setup_compiler_march_for_x86(
    TURBO_MARCH_FLAG_SSE2
    TURBO_MARCH_FLAG_AVX2
    TURBO_MARCH_FLAG_AVX512
    TURBO_MARCH_FLAG_AVX512FP16)
endif()
```
[src/turbo/CMakeLists.txt:24-30]()

The dynamic dispatching mechanism (`CpuSupports()`, `get_distance_kernels()`) queries static compile-time and runtime feature flags via `zvec::ailego::internal::CpuFeatures` [src/turbo/turbo.cc:113-138]() to select the optimal kernel function pointers keyed by:

- Metric type (SquaredEuclidean, Cosine, InnerProduct, etc.)
- DataType (FP32, INT8, FP16, INT4, etc.)
- Quantization type (Record quantized INT8/INT4, PQ INT8, FP16)
- CPU architecture/ISA capabilities (SSE2, AVX2, AVX512, AVX512_VNNI, AVX512_FP16, NEON)

This layering allows:
- Writing core algorithms against consistent `DistanceFunc`/`BatchDistanceFunc` APIs.
- Selecting maximal performance implementations on machines supporting advanced vector extensions such as AVX512-VNNI or ARM NEON FP16 (`ZVEC_TURBO_ARM_FP16_SUPPORTED`).
- Providing fallback scalar or older SIMD implementations otherwise.

```mermaid
graph TD
  CoreSearchEngine["IndexSearcher / Metric"]
  TurboDispatcher["zvec::turbo::get_distance_kernels()"]
  ISA_SSE2["sse2::distance"]
  ISA_AVX2["avx2::distance"]
  ISA_AVX512["avx512::distance"]
  ISA_AVX512_VNNI["avx512_vnni::distance"]
  ISA_AVX512_FP16["avx512_fp16::distance"]
  ISA_NEON["neon::distance / neon_fp16::distance"]
  
  CoreSearchEngine --> TurboDispatcher
  TurboDispatcher --> |CpuSupports| ISA_SSE2
  TurboDispatcher --> ISA_AVX2
  TurboDispatcher --> ISA_AVX512
  TurboDispatcher --> ISA_AVX512_VNNI
  TurboDispatcher --> ISA_AVX512_FP16
  TurboDispatcher --> ISA_NEON
```
*Figure 1: ISA-specific kernel dispatch flow linking core search components to hardware-accelerated functions.*

Sources:  
[src/turbo/turbo.cc:105-138](), [src/turbo/CMakeLists.txt:24-84]()

---

## 2. Key Functions and Data Flow

### Distance Functions and Batch Variants

A typical turbo kernel exports:
- `DistanceFunc`: Computes distance between two encoded vectors:  
  `std::function<void(const void *m, const void *q, size_t dim, float *out)>`
- `BatchDistanceFunc`: Computes distances from many candidates against one query vector:  
  `std::function<void(const void **m, const void *q, size_t num, size_t dim, float *out, const void **extra_values)>`
- Optional `QueryPreprocessFunc` to transform queries before distance calculation.

These are aggregated in the struct `DistanceKernels`:

```cpp
struct DistanceKernels {
  DistanceFunc dist;
  BatchDistanceFunc batch;
  QueryPreprocessFunc preprocess; // nullable
};
```

### Query Preprocessing

Some kernels require queries to be transformed prior to distance calculation:
- INT8 quantized vectors with AVX512_VNNI use the `dpbusd` instruction that requires *unsigned* bytes. Queries originally stored as INT8 have their elements shifted by +128 (INT8 → UINT8 shift).
- This shift also enables the kernel to optimize with vectorized unsigned integer dot products.

The query preprocessing function reads signed INT8 query data from `q_in`, shifts by +128, and writes to `q_out`. The preprocessed query buffer is then used by batch distance kernels.

### Distance Computation Flow

1. Input query vector in original quantized format arrives.
2. If the kernel requires, the query is preprocessed (e.g., INT8→UINT8 shift).
3. The dispatcher selects the appropriate kernel for metric, quantization, and CPU arch via `CpuSupports()`.
4. Distance kernel is invoked with the query and datapoint encodings (packed INT8, INT4, FP16, PQ codes).
5. Distance is computed efficiently using ISA-vectorized instructions (e.g., `vfmaq_f32`, `vcvt_f32_f16`).
6. Post-processing applies corrections from metadata tails to produce accurate distances.

```mermaid
sequenceDiagram
    participant Q as QueryVector
    participant Pre as QueryPreprocessor
    participant K as TurboDistanceKernel
    participant D as DatapointEncoding + Metadata
    participant R as DistanceOutput
    
    Q->>Pre: Transform query (e.g. shift INT8 -> UINT8)
    Pre->>K: Preprocessed query
    D->>K: Encoded datapoint + tail bytes
    K->>K: Vectorized SIMD FMA / dpbusd / LUT
    K->>R: Final float distance
```
*Figure 2: Data flow during distance query evaluation via query preprocessing and vectorized kernels.*

Sources:  
[src/turbo/turbo.cc:108-138](), [src/turbo/distance/neon_fp16/fp16/inner_product.cc:71-107]()

---

## 3. Metadata Tail Layout and Quantization Details

Accelerated quantized vectors store additional metadata appended as a "tail" to support exact distance computation from lossy compressed codes.

### INT8 Record Quantization Tail Layout

| Offset | Field       | Type   | Description                               |
|--------|-------------|--------|-------------------------------------------|
| 0      | `scale`     | float  | Scale factor for dequantization           |
| 4      | `bias`      | float  | Quantization bias offset                   |
| 8      | `sum`       | float  | Sum of vector elements                     |
| 12     | `square_sum`| float  | Sum of squared elements (norm)             |
| 16     | `int8_sum`  | int32  | Sum of raw INT8 codes (for offset correction)|

These 20 bytes (4 floats + 1 int32) enable precise compensation when shifting code values and allow corrections after the raw dot-product sum.

### INT4 Record Quantization Tail

Similar to INT8 but omits the `int8_sum` field; total tail size is 16 bytes (4 floats: scale, bias, sum, square_sum).

### PQ INT8 Quantization Tail

PQ codes typically omit the tail; however, when cosine distance or normalization compensation is required, an optional float norm is appended.

Sources:  
[src/turbo/turbo.cc:24-42]()

---

## 4. Per-ISA Turbo Kernel Highlights

### AVX512_VNNI Turbo Kernels (INT8)
- Use the `vpdpbusd` instruction to sum dot products of UINT8×INT8 packed elements producing 32-bit sums.
- Require query preprocessing to shift INT8 → UINT8 (+128).
- Include batch distance variants for vectorized evaluation.
- Store per-vector metadata tails to apply offset and scale corrections exactly.

### AVX512_FP16 & NEON FP16 Kernels (FP16)
- Provide optimized FP16 arithmetic using AVX-512 FP16 (`_mm512_fmadd_ph`) and ARM NEON FP16 vector instructions (`neon_fp16`).
- Widen values to FP32 during accumulation for inner product and squared Euclidean to prevent overflow and accumulation loss, while maintaining native FP16 dot products for normalized cosine distance where appropriate [src/turbo/distance/neon_fp16/fp16/cosine.cc:28-57]().
- Utilize batch accumulators (`Fp32DistanceAccumulator`) sharing query loads across 4 candidate rows [src/turbo/distance/neon_fp16/fp16/fp32_batch.h:25-70]().

### AVX2, SSE2, and Scalar Fallbacks
- Provide fallback and efficient SIMD implementations mapped to respective ISA features.
- Support all major data and quantization types when advanced extensions are absent.

Sources:  
[src/turbo/turbo.cc:34-103](), [src/turbo/distance/neon_fp16/fp16/inner_product.cc:33-66](), [src/turbo/distance/neon_fp16/fp16/fp32_batch.h:25-70]()

---

## 5. Quantizers in the Turbo Layer

The turbo layer ships with multiple quantizer implementations that use these accelerated kernels internally:
- **Int8Quantizer:** 8-bit record quantized vectors with metadata tails and AVX512_VNNI support.
- **Int4Quantizer:** 4-bit record quantization with nibble-packing; SIMD kernels accelerate distance calculation.
- **Fp16Quantizer:** Converts FP32 vectors to FP16 for reduced memory and computation; utilizes AVX512_FP16 and NEON FP16 SIMD kernels.
- **PqInt8Quantizer:** Implements Product Quantization with 8-bit codebooks; uses LUT-based distance kernels.

```mermaid
graph TD
  QuantizerBase["Quantizer Base Interface"]
  Int8Q["Int8Quantizer"]
  Int4Q["Int4Quantizer"]
  Fp16Q["Fp16Quantizer"]
  PqInt8Q["PqInt8Quantizer"]
  TurboRegistry["turbo::get_distance_kernels()"]

  QuantizerBase --> Int8Q
  QuantizerBase --> Int4Q
  QuantizerBase --> Fp16Q
  QuantizerBase --> PqInt8Q
  Int8Q --> TurboRegistry
  Int4Q --> TurboRegistry
  Fp16Q --> TurboRegistry
  PqInt8Q --> TurboRegistry
```
*Figure 3: Quantizer implementation hierarchy mapping to the turbo distance registry.*

Sources:  
[tests/turbo/turbo_fp16_quantizer_test.cc:25-30]()

---

## 6. Turbo Dispatcher Interface

The `turbo` namespace exposes functions that lookup and return distance function pointers for the appropriate kernel:
- `get_distance_func(metric_type, data_type, quant_type, cpu_arch_type)`: Returns a `DistanceFunc` pointer for a single distance calculation.
- `get_batch_distance_func(...)`: Returns a `BatchDistanceFunc` pointer for batch scoring.
- `get_distance_kernels(...)`: Returns a full `DistanceKernels` struct bundling single, batch, and query preprocessing functions.

Sources:  
[src/turbo/turbo.cc:105-138]()

---

## 7. Summary of Supported Data Types, Quantizers, and Metadata Tail Sizes

| Data / Quantization Type  | Supported CPU ISAs             | Tail Size (bytes) | Query Preprocessing         | Notes                           |
|--------------------------|-------------------------------|-------------------|-----------------------------|---------------------------------|
| FP32                     | SSE2, AVX2, AVX512, NEON       | 0                 | None                        | Raw float vectors               |
| FP16                     | AVX512_FP16, AVX2, SSE2, NEON, NEON_FP16 | 0         | None                        | Compressed float16 representations |
| INT8 (Record Quantized)  | AVX512_VNNI, AVX2, SSE2, NEON  | 20 (4 floats + 1 int32) | INT8 → UINT8 +128 shift for queries | Uses `dpbusd` for acceleration |
| INT4 (Record Quantized)  | AVX512, AVX2, SSE2, NEON       | 16 (4 floats)     | None                        | Nibble-packed codes            |
| PQ INT8                  | Various (scalar fallback and SIMD LUT kernels) | 0-4 (optional norm float) | None                        | LUT-based asymmetric distances |

Sources:  
[src/turbo/turbo.cc:18-103]()

---

## 8. Diagrams Bridging Conceptual Components to Code Entities

### Diagram: From Metric + DataType to Turbo Kernel Functions

```mermaid
graph TD
  Metric["turbo::MetricType::kCosine / kSquaredEuclidean"]
  DType["turbo::DataType::kFp16 / kInt8"]
  QType["turbo::QuantizeType::kRaw / kRecord"]
  Arch["turbo::CpuArchType::kAVX512FP16 / kNEON"]
  Dispatcher["zvec::turbo::get_distance_kernels()"]
  Kernels["zvec::turbo::DistanceKernels {dist, batch, preprocess}"]

  Metric --> Dispatcher
  DType --> Dispatcher
  QType --> Dispatcher
  Arch --> Dispatcher
  Dispatcher --> Kernels
```
*Figure 4: Code entities associated with metric-to-kernel resolution.*

Sources:  
[src/turbo/turbo.cc:105-138]()

### Diagram: NEON FP16 Batch Processing Flow

```mermaid
graph TD
  BatchInput["Vectors array + Query Vector"]
  BatchLoop["neon_fp16::detail::fp32_distance_batch4()"]
  Accumulator["neon_fp16::detail::Fp32DistanceAccumulator"]
  SingleFallback["Single distance arithmetic for tail rows"]
  Output["Distances Array"]

  BatchInput --> BatchLoop
  BatchLoop --> Accumulator
  BatchLoop --> SingleFallback
  Accumulator --> Output
  SingleFallback --> Output
```
*Figure 5: Code entities for NEON FP16 batched distance evaluation.*

Sources:  
[src/turbo/distance/neon_fp16/fp16/fp32_batch.h:25-127]()

---

## References

| Aspect                          | Files & Lines                                             |
|--------------------------------|-----------------------------------------------------------|
| Turbo Dispatcher & Table       | `src/turbo/turbo.cc:15-138`                               |
| Build Configuration & ISA flags| `src/turbo/CMakeLists.txt:1-84`                           |
| CPU Features Detection         | `src/ailego/internal/cpu_features.h:24-190`, `src/ailego/internal/cpu_features.cc:83-211` |
| NEON FP16 Inner Product        | `src/turbo/distance/neon_fp16/fp16/inner_product.cc:24-107` |
| NEON FP16 Batch Accumulator    | `src/turbo/distance/neon_fp16/fp16/fp32_batch.h:25-127`     |
| FP16 Quantizer Tests           | `tests/turbo/turbo_fp16_quantizer_test.cc:137-169`        |
| Euclidean Metric Tests         | `tests/core/metric/euclidean_metric_test.cc:124-158`      |

---

# End of Section 5.2: Turbo Acceleration Layer

---

# Page: Concurrency, Buffers and I/O Utilities

# Concurrency, Buffers and I/O Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ailego/buffer/block_eviction_queue.cc](src/ailego/buffer/block_eviction_queue.cc)
- [src/ailego/buffer/vector_page_table.cc](src/ailego/buffer/vector_page_table.cc)
- [src/ailego/hash/crc32c.cc](src/ailego/hash/crc32c.cc)
- [src/ailego/utility/float_helper.cc](src/ailego/utility/float_helper.cc)
- [src/include/zvec/ailego/buffer/block_eviction_queue.h](src/include/zvec/ailego/buffer/block_eviction_queue.h)
- [src/include/zvec/ailego/buffer/external_cache.h](src/include/zvec/ailego/buffer/external_cache.h)
- [src/include/zvec/ailego/buffer/vector_page_table.h](src/include/zvec/ailego/buffer/vector_page_table.h)
- [tests/ailego/CMakeLists.txt](tests/ailego/CMakeLists.txt)
- [tests/ailego/buffer/cross_dso_buffer_pool_test.cc](tests/ailego/buffer/cross_dso_buffer_pool_test.cc)
- [tests/ailego/io/iouring_loader_test.cc](tests/ailego/io/iouring_loader_test.cc)
- [tests/ailego/parallel/thread_queue_test.cc](tests/ailego/parallel/thread_queue_test.cc)

</details>



This page documents the concurrency mechanisms, buffer management with eviction, hashing, CPU feature detection, file and mmap I/O integration, `io_uring`/I/O backend abstraction, and logging utilities implemented primarily within the `ailego` utility library and integrated into the `zvec` system. The components covered here provide the foundation for efficient multi-threading, buffer reuse, segment/page memory management, cross-platform I/O, and system introspection.

---

## 1. Concurrency Primitives and Thread Scheduling

Concurrency support in `zvec` is delivered by utilities such as `ThreadQueue` and `ThreadPool` that facilitate prioritized task execution and thread management.

### 1.1 ThreadQueue: Priority-Based Task Scheduling

`ailego::ThreadQueue` is a highly concurrent task queue supporting priority levels to manage and dispatch functions for execution.

- Multiple priority queues internally hold tasks sorted by priority.
- Worker threads pick tasks from the highest priority queue first.
- Tasks are scheduled via `execute(priority, callable)`.
- Supports explicit wake, stop, and wait operations.

The main features and tested behaviors include:
- Serialization correctness ensuring ordered execution in single-threaded workloads.
- Throughput and correctness under heavy concurrent multi-threaded execution.
- Priority enforcement where high-priority tasks preempt normal ones, verified by completion timing in tests.

An excerpt from test coverage for sanity and priority correctness is in [tests/ailego/parallel/thread_queue_test.cc:27-164]().

### 1.2 ThreadPool: Worker Thread Lifecycle Management

The `ailego::ThreadPool` abstraction manages a collection of worker threads for concurrent execution of tasks. It allows dynamic growth/shrink and clean shutdown.
- Underlying implementation uses synchronized queues or condition variables to assign work.
- Integrated into indexing and query parallel executor components in `zvec`.
- Usage example in [src/db/common/global_resource.cc:24-29]() wherein a thread pool handles various background async tasks.

### 1.3 ElapsedTime: Profiling and Timing Utility

`ailego::ElapsedTime` provides microsecond and millisecond timers for performance measurement.
- Used extensively in multithreaded test cases to verify task completion latency.
- Lightweight and monotonic clock-based implementation, demonstrated in [tests/ailego/parallel/thread_queue_test.cc:123]().

Sources:
- [tests/ailego/parallel/thread_queue_test.cc:27-164]()
- [src/db/common/global_resource.cc:24-29]()

---

## 2. Buffer Management, Pools, and Segment Abstractions

Efficient memory management through buffer pools and segment views is central to data storage and retrieval in `zvec`.

### 2.1 BufferPool (`VecBufferPoolHandle`)

The `VecBufferPool` is a core component for managing a pool of fixed-size memory blocks, typically system pages.
- **Fixed-size blocks**: Allocates and manages memory in `kVectorPageSize` chunks, matching the system page size [src/ailego/buffer/vector_page_table.cc:79]().
- **Block Eviction**: Integrates with `BlockEvictionQueue` to manage the lifecycle of pages, allowing for eviction of less-used blocks under memory pressure [src/include/zvec/ailego/buffer/vector_page_table.h:149]().
- **Dirty Page Writeback**: Supports asynchronous writeback of dirty pages to disk via a dedicated writeback thread, utilizing `io_uring` on Linux [src/ailego/buffer/vector_page_table.cc:88-105]().
- **Concurrency**: Uses atomic operations and mutexes (`block_mutexes_`) to ensure thread-safe access to page metadata and buffers [src/ailego/buffer/vector_page_table.cc:95]().
- **Memory Limits**: Interacts with `MemoryLimitPool` to respect global memory limits [src/ailego/buffer/vector_page_table.cc:106]().

The `VecBufferPool` destructor ensures all queued writes are finished and dirty pages are flushed before releasing resources [src/ailego/buffer/vector_page_table.cc:88-118]().

### 2.2 BufferStorage and WrappedSegment

`BufferStorage` is an implementation of the `IndexStorage` interface, managing logical segments mapped to memory buffers from the buffer pool.
- Uses lock-free atomic helpers (`bs_load_acquire`, `bs_store_release`) for `data_size` and `padding_size` fields to guarantee safe concurrent access without locks.
- `WrappedSegment` encapsulates a segment with its metadata, size, capacity, and safe atomic accessors for data reading.
- Ensures concurrency safety with pointer stability guaranteed by the buffer pool handle [src/core/utility/buffer_storage.cc:47-171]().

### 2.3 ConcurrentQueue

- A lock-free thread-safe FIFO queue for inter-thread communication.
- Widely used in task queuing and event handling.
- The `BlockEvictionQueue` uses `moodycamel::ConcurrentQueue` for its internal priority queues [src/include/zvec/ailego/buffer/block_eviction_queue.h:78]().

### 2.4 VectorPageTable: Segmented Memory Page Management

`ailego::VectorPageTable` partitions managed memory into fixed-size pages:
- **Entry Structure**: Each page is represented by an `Entry` struct containing an atomic buffer pointer, reference count, eviction queue status, reference flag, eviction priority, and ghost state [src/include/zvec/ailego/buffer/vector_page_table.h:52-59]().
- **MetadataEntry**: Additional metadata including `file_offset`, `admission_state`, `is_dirty`, and `writeback_pending` [src/include/zvec/ailego/buffer/vector_page_table.h:63-74]().
- **Block Lifecycle**: Provides methods like `acquire_block`, `release_block`, `try_claim_block_load`, `publish_claimed_block`, and `cancel_block_load` [src/include/zvec/ailego/buffer/vector_page_table.h:131-145]().
- **Eviction Integration**: Implements `EvictableBlockOwner` to interact with `BlockEvictionQueue` [src/include/zvec/ailego/buffer/vector_page_table.h:48](). Defines priorities (`kLowPriority`, `kNormalPriority`, `kHighPriority`) [src/include/zvec/ailego/buffer/vector_page_table.h:81-86]().
- **Admission Control**: Implements `should_admit_miss` to decide whether to load a block based on state, reference count, and ghost state [src/ailego/buffer/vector_page_table.cc:160-180]().

### 2.5 BlockEvictionQueue: Global Eviction Policy

The `BlockEvictionQueue` implements a global eviction policy for `EvictableBlockOwner` instances.
- **Priority Queues**: Maintains multiple concurrent queues (`kQueueCount`, typically 3): `kProbationPriority`, `kProtectedPriority`, `kExplicitHotPriority` [src/include/zvec/ailego/buffer/block_eviction_queue.h:68-70]().
- **Eviction Logic**: Reclaims memory by dequeuing blocks and calling `evict_block` [src/ailego/buffer/block_eviction_queue.cc:179-180]().
- **Version Control**: Uses `version_sequence_` to prevent ABA problems when an owner's address is reused [src/include/zvec/ailego/buffer/block_eviction_queue.h:109-116]().

### 2.6 MemoryLimitPool: Global Memory Accounting

The `MemoryLimitPool` enforces a global memory limit for the entire `zvec` process as a singleton [src/include/zvec/ailego/buffer/block_eviction_queue.h:177-194]().
- Manages memory in aligned slabs, supporting committing and discarding pages back to the OS [src/ailego/buffer/block_eviction_queue.cc:38-132]().

### 2.7 ExternalCache: Generic Evictable Cache

`ExternalCache` provides a generic, evictable cache for arbitrary key-value pairs loaded on demand, inheriting from `EvictableBlockOwner` [src/include/zvec/ailego/buffer/external_cache.h:36]().

Sources:
- [src/core/utility/buffer_storage.cc:47-171]()
- [src/ailego/buffer/vector_page_table.cc:71-169]()
- [src/include/zvec/ailego/buffer/vector_page_table.h:48-74]()
- [src/include/zvec/ailego/buffer/block_eviction_queue.h:68-194]()
- [src/ailego/buffer/block_eviction_queue.cc:38-197]()
- [src/include/zvec/ailego/buffer/external_cache.h:36-163]()

---

## 3. Hashing, CPU Features, and Utilities

### 3.1 Hashing: CRC32C

- The `crc32c` implementation provides fast, hardware-accelerated CRC32C checksums for data integrity checks and indexing, supporting SIMD acceleration (e.g., SSE4.2) [src/ailego/hash/crc32c.cc]().

### 3.2 CPU Feature Detection

`ailego::internal::CpuFeatures` queries CPUID registers and system features (e.g., via `getauxval` on ARM64 Linux) to detect instruction set extensions (SSE, AVX, AVX2, AVX-512, NEON, F16C, etc.) [src/ailego/internal/cpu_features.h:27-102](). This guides runtime dispatch in the `turbo` acceleration layer.

### 3.3 Float Helper Utilities

`ailego::utility::FloatHelper` provides scalar and platform-specific conversions between FP16 and FP32 [src/ailego/utility/float_helper.cc:27-130]().

Sources:
- [src/ailego/hash/crc32c.cc]()
- [src/ailego/internal/cpu_features.h:27-102]()
- [src/ailego/utility/float_helper.cc:27-130]()

---

## 4. File, mmap I/O and Backend Abstraction

### 4.1 File Helper Utilities

`ailego::FileHelper` abstracts file system operations with UTF-8/wide character compatibility across Windows and POSIX [src/ailego/utility/file_helper.cc:66-265]().

### 4.2 io_uring and io Backend Abstraction

- **I/O Backend Interface**: `ailego::io::IoBackend` defines a generic interface for `pread` and `pwrite` operations [src/include/zvec/ailego/io/io_backend.h]().
- **io_uring Backend**: On Linux, `ailego::io::IoUringRing` provides asynchronous batched I/O operations for high-throughput indexes like DiskANN [tests/ailego/io/iouring_loader_test.cc:63-120]().
- **POSIX/Windows Fallback**: Standard `pread`/`pwrite` or `ReadFile`/`WriteFile` are used otherwise [src/ailego/buffer/vector_page_table.cc:39-74]().

Sources:
- [src/ailego/utility/file_helper.cc:66-265]()
- [src/include/zvec/ailego/io/io_backend.h]()
- [tests/ailego/io/iouring_loader_test.cc:63-120]()
- [src/ailego/buffer/vector_page_table.cc:39-74]()

---

## 5. Logger and Diagnostic Utilities

A lightweight, thread-safe logging utility supporting DEBUG, INFO, WARN, and ERROR levels with timestamp and thread ID injection is used across all modules [src/ailego/logger/logger.h]().

Sources:
- [src/ailego/logger/logger.h]()

---

## 6. Code Entity to Concept Mapping

### Concurrency and Task Scheduling Flow

```mermaid
graph TD
  A["UserCode"] -->|Submits task| B["ailego::ThreadQueue"]
  B --> C["PriorityQueues"]
  C --> D["Dispatcher"]
  D --> E["WorkerThreads"]
  E --> F["ExecuteCallables"]

  B -.->|Manages| G["ailego::ThreadPool"]
```
Sources:
- [tests/ailego/parallel/thread_queue_test.cc]()
- [src/db/common/global_resource.cc]()

### Buffer and Storage Architecture

```mermaid
graph TD
  subgraph "MemoryManagement"
    MLP["ailego::MemoryLimitPool"]
    BEQ["ailego::BlockEvictionQueue"]
  end

  subgraph "BufferPool"
    VBP["ailego::VecBufferPool"]
    VPT["ailego::VectorPageTable"]
    VPT_Entry["VectorPageTable::Entry"]
    VPT_MetaEntry["VectorPageTable::MetadataEntry"]
  end

  subgraph "StorageAbstractions"
    BS["BufferStorage"]
    WS["WrappedSegment"]
  end

  subgraph "IOBackends"
    IOB["ailego::io::IoBackend"]
    IOU["ailego::io::IoUringRing"]
  end

  VBP -- "Manages pages via" --> VPT
  VPT -- "Contains" --> VPT_Entry
  VPT -- "Contains" --> VPT_MetaEntry
  VBP -- "Requests memory from" --> MLP
  VPT -- "Registers as owner with" --> BEQ
  BEQ -- "Evicts blocks from" --> VPT
  BS -- "Uses buffers from" --> VBP
  WS -- "Wraps buffers from" --> VBP
  VBP -- "Performs I/O via" --> IOB
  IOB <|-- IOU
```
Sources:
- [src/include/zvec/ailego/buffer/vector_page_table.h]()
- [src/ailego/buffer/vector_page_table.cc]()
- [src/include/zvec/ailego/buffer/block_eviction_queue.h]()
- [src/ailego/buffer/block_eviction_queue.cc]()

---

## 7. Summary of Key Classes and Functions

| Name | Description | Location |
|---|---|---|
| `ThreadQueue` | Priority-aware concurrent task queue with high/normal priority support. | [tests/ailego/parallel/thread_queue_test.cc:27-164]() |
| `ThreadPool` | Thread management for concurrent task execution. | [src/db/common/global_resource.cc:24-29]() |
| `VecBufferPool` | Buffer pool managing fixed size memory blocks with ref-counting and eviction. | [src/ailego/buffer/vector_page_table.cc:88-118]() |
| `BufferStorage` | Logical index storage backed by memory buffers with atomic metadata. | [src/core/utility/buffer_storage.cc:47-171]() |
| `WrappedSegment` | Represents logical segment data with concurrent-safe metadata access. | [src/core/utility/buffer_storage.cc:47-171]() |
| `VectorPageTable` | Segmented page table with atomic reference counting and block tracking. | [src/ailego/buffer/vector_page_table.cc:71-169](), [src/include/zvec/ailego/buffer/vector_page_table.h:48-59]() |
| `BlockEvictionQueue` | Global eviction policy for `EvictableBlockOwner` instances. | [src/include/zvec/ailego/buffer/block_eviction_queue.h:65-174]() |
| `MemoryLimitPool` | Global memory accounting and slab management. | [src/include/zvec/ailego/buffer/block_eviction_queue.h:176-201]() |
| `ExternalCache` | Generic evictable cache for arbitrary key-value pairs. | [src/include/zvec/ailego/buffer/external_cache.h:36-501]() |
| `CpuFeatures` | Detects available CPU instruction set extensions. | [src/ailego/internal/cpu_features.h:27-190]() |
| `crc32c` | Hardware-accelerated CRC32C checksum calculation. | [src/ailego/hash/crc32c.cc]() |
| `FileHelper` | Platform-independent file/path/process helpers with Unicode support. | [src/ailego/utility/file_helper.cc:66-265]() |
| `IoBackend` | Abstract interface for I/O operations. | [src/include/zvec/ailego/io/io_backend.h]() |
| `IoUringRing` | `io_uring` asynchronous I/O backend implementation on Linux. | [tests/ailego/io/iouring_loader_test.cc:63-120]() |

Sources:
- [tests/ailego/parallel/thread_queue_test.cc:27-164]()
- [src/db/common/global_resource.cc:24-29]()
- [src/ailego/buffer/vector_page_table.cc:71-118]()
- [src/include/zvec/ailego/buffer/vector_page_table.h:48-59]()
- [src/core/utility/buffer_storage.cc:47-171]()
- [src/include/zvec/ailego/buffer/block_eviction_queue.h:65-201]()
- [src/include/zvec/ailego/buffer/external_cache.h:36-501]()
- [src/ailego/internal/cpu_features.h:27-190]()
- [src/ailego/hash/crc32c.cc]()
- [src/ailego/utility/file_helper.cc:66-265]()
- [src/include/zvec/ailego/io/io_backend.h]()
- [tests/ailego/io/iouring_loader_test.cc:63-120]()

---

# Page: CLI Tools and Benchmarking

# CLI Tools and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/framework/CMakeLists.txt](src/core/framework/CMakeLists.txt)
- [src/core/framework/index_flow.cc](src/core/framework/index_flow.cc)
- [src/core/framework/index_meta.cc](src/core/framework/index_meta.cc)
- [src/core/utility/mmap_file_read_storage.cc](src/core/utility/mmap_file_read_storage.cc)
- [src/include/zvec/core/framework/index_builder.h](src/include/zvec/core/framework/index_builder.h)
- [src/include/zvec/core/framework/index_flow.h](src/include/zvec/core/framework/index_flow.h)
- [src/include/zvec/core/framework/index_meta.h](src/include/zvec/core/framework/index_meta.h)
- [src/include/zvec/core/framework/index_searcher.h](src/include/zvec/core/framework/index_searcher.h)
- [src/include/zvec/core/framework/index_streamer.h](src/include/zvec/core/framework/index_streamer.h)
- [tools/core/local_builder.cc](tools/core/local_builder.cc)
- [tools/core/local_builder_original.cc](tools/core/local_builder_original.cc)

</details>



This section provides a high-level overview of the command-line utilities in the `zvec` project that facilitate offline workflows for vector index construction, recall accuracy evaluation, and performance benchmarking. These CLI tools are designed to operate directly on the core C++ components, enabling developers and researchers to build, evaluate, and benchmark ANN indices outside the database or Python layers.

---

### Toolset Overview

The key CLI tools live under the `tools/core/` directory and implement specialized roles:

| Tool | Purpose | Key Code Entities |
| :-- | :-- | :-- |
| `local_builder` | Offline construction of vector indices from vector files and YAML configurations | `VecsIndexHolder`, `VecsIndexSparseHolder`, `IndexBuilder`, `IndexStreamer`, `IndexDumper` [tools/core/local_builder.cc:15-100]() |
| `recall` | Recall accuracy evaluation, comparing ANN results to ground truth linear search using multi-threading | `Index`, `ThreadPool`, ground-truth generation and caching |
| `bench` | Performance benchmarking tool measuring QPS, latency, and statistical metrics under concurrency | `BenchResult`, concurrent query dispatch, `IndexSearcher` |
| `txt2vecs` (utility) | Utility to convert text vector files (.txt) to binary `.vecs` format | `TxtInputReader`, `IndexMeta` [src/include/zvec/core/framework/index_meta.h:21-27]() |

These tools provide granular control over index lifecycle stages (building, testing, benchmarking) and allow reproducible, offline experimentation.

Sources: [tools/core/local_builder.cc:15-100](), [src/include/zvec/core/framework/index_meta.h:21-27](), [src/core/framework/index_meta.cc:21-35]()

---

### System Architecture: CLI Utilities to Core Code Mapping

Below is a system-level data flow diagram linking user inputs and CLI tools to their corresponding core entities in the `zvec` codebase. It demonstrates how vector input files and configuration are processed through the tools to invoke core index factory, builder, streamer, and searcher components.

Title: CLI Utilities to Core Entities Data Flow
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        YAML["YAML Config Files"]
        TXT["Text Vector Files (.txt)"]
        VECS["Binary Vector Files (.vecs)"]
    end

    subgraph "CLI Tools (tools/core/)"
        TXT2VECS["txt2vecs.cc"]
        LOCAL_BUILDER["local_builder.cc"]
        RECALL_TOOL["recall_original"]
        BENCH_TOOL["bench_original"]
    end

    subgraph "Code Entity Space"
        INDEX_FACTORY["IndexFactory"]
        INDEX_BUILDER["IndexBuilder"]
        INDEX_STREAMER["IndexStreamer"]
        INDEX_DUMPER["IndexDumper"]
        INDEX_META["IndexMeta"]
        INDEX_UNPACKER["IndexUnpacker"]
        THREAD_POOL["ailego::ThreadPool"]
    end

    TXT --> TXT2VECS
    TXT2VECS --> VECS
    YAML --> LOCAL_BUILDER
    YAML --> RECALL_TOOL
    YAML --> BENCH_TOOL
    VECS --> LOCAL_BUILDER

    LOCAL_BUILDER --> INDEX_FACTORY
    INDEX_FACTORY --> INDEX_BUILDER
    INDEX_BUILDER --> INDEX_STREAMER
    INDEX_STREAMER --> INDEX_DUMPER
    INDEX_DUMPER --> INDEX_META

    RECALL_TOOL --> THREAD_POOL
    RECALL_TOOL --> INDEX_STREAMER

    BENCH_TOOL --> THREAD_POOL
    BENCH_TOOL --> INDEX_STREAMER

    INDEX_META --> INDEX_UNPACKER
```

This structure enforces modularity: each CLI tool focuses on a distinct capability while sharing core index handling classes for consistency and reusability.

Sources: [tools/core/local_builder.cc:15-100](), [tools/core/local_builder_original.cc:15-100](), [src/include/zvec/core/framework/index_meta.h:21-27](), [src/core/framework/index_meta.cc:21-35]()

---

### 6.1 local_builder: Offline Index Construction

The `local_builder` tool is the cornerstone utility for batch offline building of vector indices. It accepts raw vector data in `.vecs` binary format and a YAML configuration file specifying index types, parameters, and pipeline options. The `local_builder` executable is found at `tools/core/local_builder.cc` and `tools/core/local_builder_original.cc`.

**Key Features:**

-   **Pipeline Stages:**
    -   **Data Loading:** Using `VecsIndexHolder` (dense data) or `VecsIndexSparseHolder` (sparse data) to ingest vector files [tools/core/local_builder.cc:69-70]().
    -   **Parameter Parsing:** YAML config parsed recursively into `ailego::Params` for flexible settings [tools/core/local_builder.cc:89-122]().
    -   **Index Conversion:** Optional `IndexConverter` wrappers prepare vectors for index tooling.
    -   **Training:** For certain index types like IVF, RaBitQ, etc., training algorithms build cluster centroids or quantizers.
    -   **Building and Streaming:** Employ `IndexBuilder` to train and build followed by `IndexStreamer` for streaming index construction in memory [src/include/zvec/core/framework/index_builder.h:51-70](), [src/include/zvec/core/framework/index_streamer.h:31-70]().
    -   **Dumping:** Persist the built index to disk via `IndexDumper` with a `FileDumper` backend.

-   **Cosine Metric Handling:**
    Normalizes vectors in memory to enable cosine similarity search preserving angular distances.

-   **RaBitQ Support:**
    When enabled, `RabitqConverter` is initialized from configuration, trained on the vectors, and its reformer applied to the index streaming phase for compressed representation [tools/core/local_builder.cc:125-169]().

-   **Signal Handling:**
    Supports graceful interrupt handling to safely stop building on user signal (Ctrl+C) [tools/core/local_builder.cc:72-83]().

This tool enables comprehensive offline construction of dense and sparse vector indices configured by flexible YAML files.

For deep dives on YAML schema and pipeline internals, see [local_builder: Offline Index Construction](#6.1).

Sources: [tools/core/local_builder.cc:20-180](), [tools/core/local_builder_original.cc:60-170](), [src/include/zvec/core/framework/index_builder.h:51-70](), [src/include/zvec/core/framework/index_streamer.h:31-70]()

---

### 6.2 recall and bench: Evaluation Tools

The suite of evaluation tools includes two complementary programs—`recall` and `bench`—to assess ANN index quality and performance. These tools are typically invoked via `recall_original` and `bench_original` executables.

#### Recall Accuracy Tool (`recall`)

-   **Functionality:**
    Measures recall accuracy of ANN queries against exact linear-scan ground-truth neighbors.

-   **Ground Truth Handling:**
    -   Can generate ground truth internally via linear search.
    -   Supports loading external ground truth files with CRC-validated caching for performance.

-   **Multi-threaded Execution:**
    Uses `ailego::ThreadPool` to execute queries concurrently, improving throughput on large query batches.

-   **Comparison Modes:**
    Supports result comparison by neighbor IDs (`g_compare_by_id`) rather than ordering to avoid bias.

-   **Query Input:**
    Parses queries and optional tags/filters from text files using `TxtInputReader`, supporting dense and sparse query formats.

#### Performance Benchmarking Tool (`bench`)

-   **Functionality:**
    Measures QPS (queries per second) and latency statistics of ANN indices under configurable concurrency and batching.

-   **Statistics and Reporting:**
    Aggregates benchmark results into `BenchResult` structures including timing and throughput metrics.

-   **Filtering Support:**
    Can benchmark search latencies with attribute filters applied using `IndexFilter` and cache results with `FilterResultCache` for consistency.

-   **Query Input:**
    Like `recall`, loads queries from files with `TxtInputReader`.

See [recall and bench: Evaluation Tools](#6.2) for detailed usage, algorithmic considerations, and implementation.

Sources: [tools/core/local_builder.cc:15-100]()

---

### Summary Diagram: Bridging Natural Language Concepts to Code Entities for local_builder and recall/bench

This diagram illustrates the translation from user-facing concepts (input files, CLI tools) to the core C++ code entities managing vector data and ANN processing.

Title: Natural Language to Code Entity Mapping
```mermaid
flowchart LR
subgraph "Natural Language Space"
        UserConfig["YAML Configuration Files"]
        UserVectors["Vector Data Files (.vecs, .txt)"]
        QueryVectors["Query Vector Files"]
    end

    subgraph "CLI Executables"
        LB["local_builder"]
        RC["recall_original"]
        BN["bench_original"]
    end

    subgraph "Code Entity Space"
        VecsHolder["VecsIndexHolder / VecsIndexSparseHolder"]
        IndexFactory["IndexFactory"]
        Builder["IndexBuilder"]
        Streamer["IndexStreamer"]
        Dumper["IndexDumper"]
        ThreadPool["ailego::ThreadPool"]
        IndexSearcher["IndexSearcher"]
    end

    UserConfig --> LB
    UserVectors --> LB
    LB --> VecsHolder
    LB --> IndexFactory
    IndexFactory --> Builder
    Builder --> Streamer
    Streamer --> Dumper

    QueryVectors --> RC
    QueryVectors --> BN
    RC --> ThreadPool
    BN --> ThreadPool

    RC --> IndexSearcher
    BN --> IndexSearcher
```

This mapping exposes how vector data and YAML configurations flow through CLI layers and are handled by shared core components to achieve indexing, querying, recall evaluation, and benchmarking.

Sources: [tools/core/local_builder.cc:15-100](), [src/include/zvec/core/framework/index_builder.h:51-70](), [src/include/zvec/core/framework/index_searcher.h:34-67]()

---

### Conclusion

The CLI command-line tools in the `zvec` project constitute a low-level but powerful toolbox for managing offline index workflows and accuracy/performance evaluation. They bridge user input formats and high-level configurations with the core vector indexing engine, supporting dense and sparse vectors, advanced quantization (RaBitQ), and parallel recall/benchmarking workloads.

For in-depth details, examples, and full configurations, users should consult the dedicated child pages:

-   [local_builder: Offline Index Construction](#6.1)
-   [recall and bench: Evaluation Tools](#6.2)

Sources: [tools/core/local_builder.cc:1-200](), [tools/core/local_builder_original.cc:10-170]()

---

# Page: local_builder: Offline Index Construction

# local_builder: Offline Index Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/framework/CMakeLists.txt](src/core/framework/CMakeLists.txt)
- [src/core/framework/index_flow.cc](src/core/framework/index_flow.cc)
- [src/core/framework/index_mapping.cc](src/core/framework/index_mapping.cc)
- [src/core/framework/index_meta.cc](src/core/framework/index_meta.cc)
- [src/core/utility/file_dumper.cc](src/core/utility/file_dumper.cc)
- [src/core/utility/file_read_storage.cc](src/core/utility/file_read_storage.cc)
- [src/core/utility/memory_dumper.cc](src/core/utility/memory_dumper.cc)
- [src/core/utility/mmap_file_read_storage.cc](src/core/utility/mmap_file_read_storage.cc)
- [src/include/zvec/core/framework/index_builder.h](src/include/zvec/core/framework/index_builder.h)
- [src/include/zvec/core/framework/index_flow.h](src/include/zvec/core/framework/index_flow.h)
- [src/include/zvec/core/framework/index_format.h](src/include/zvec/core/framework/index_format.h)
- [src/include/zvec/core/framework/index_mapping.h](src/include/zvec/core/framework/index_mapping.h)
- [src/include/zvec/core/framework/index_meta.h](src/include/zvec/core/framework/index_meta.h)
- [src/include/zvec/core/framework/index_searcher.h](src/include/zvec/core/framework/index_searcher.h)
- [src/include/zvec/core/framework/index_streamer.h](src/include/zvec/core/framework/index_streamer.h)
- [src/include/zvec/core/framework/index_unpacker.h](src/include/zvec/core/framework/index_unpacker.h)
- [tools/core/helper.h](tools/core/helper.h)
- [tools/core/local_builder.cc](tools/core/local_builder.cc)
- [tools/core/local_builder_original.cc](tools/core/local_builder_original.cc)
- [tools/core/recall.cc](tools/core/recall.cc)

</details>



`local_builder` is a command-line utility within the zvec project designed for efficient offline construction of vector indices [tools/core/local_builder.cc:1-87](). It orchestrates a full pipeline from raw vector data ingestion, preprocessing, optional training/quantization, index building, and finally dumping the built index to disk for downstream query serving [tools/core/local_builder.cc:40-188](). This page covers its YAML configuration schema, the data flow and pipeline, and key implementation details.

---

## Overview and Purpose

The purpose of `local_builder` is to provide a flexible, configurable offline index construction tool supporting dense and sparse vectors, various ANN algorithms, and quantization schemes like RaBitQ [tools/core/local_builder.cc:65-179](). It supports:

- Loading raw vector data efficiently from `.vecs` files using specialized holders [tools/core/local_builder.cc:69-70]().
- Parameter-driven vector transformation and quantization training [tools/core/local_builder.cc:89-147]().
- Building indices using either streaming incremental techniques (`IndexStreamer`) or two-pass batch building (`IndexBuilder`) [tools/core/local_builder.cc:125-178](), [src/include/zvec/core/framework/index_builder.h:50-70]().
- Dumping the generated indices for use in live search [tools/core/local_builder.cc:33]().

As a leaf CLI tool within the zvec system, it serves batch indexing needs, complementing runtime query components.

Sources: `tools/core/local_builder.cc:1-87()`

---

## System Architecture and Pipeline

The core `local_builder` pipeline orchestrates these major stages:

### 1. YAML Configuration Parsing

The entire process is configured by an external YAML file [tools/core/local_builder.cc:86](). The parsed YAML nodes are recursively converted into `ailego::Params` maps to flexibly hold typed parameters (ints, floats, bools, strings, nested maps) [tools/core/local_builder.cc:89-123](). This is done by the `prepare_params()` helper function [tools/core/local_builder.cc:89]().

### 2. Vector Data Loading via VecsIndexHolder

Depending on the use case:
- Dense vectors are loaded using `VecsIndexHolder` [tools/core/local_builder.cc:69]().
- Sparse vectors use `VecsIndexSparseHolder` [tools/core/local_builder.cc:70]().

These holders encapsulate the raw vectors in memory and expose interfaces for downstream training and building steps [tools/core/local_builder.cc:144-156]().

### 3. Training / Conversion Phase (Optional)

If configured, training stages involve:
- Global quantization or cluster training via trainers [tools/core/local_builder.cc:137]().
- Vector converters such as `RabitqConverter` that learn quantization codebooks and create low-bit vector transformations for compressed indexing [tools/core/local_builder.cc:125-147]().

The converter may transform raw vectors into compact representations [tools/core/local_builder.cc:140-149]().

### 4. Index Building

Two primary building patterns exist:
- **Streaming Build:** Using an `IndexStreamer` (e.g., `HnswRabitqStreamer`) that incrementally accepts vector additions and constructs graph-based ANN indices on-the-fly [tools/core/local_builder.cc:125-169]().
- **Batch Build:** Using an `IndexBuilder` (`IndexBuilder::TrainAndBuild`) for multi-pass procedures (train -> build) with explicit control [src/include/zvec/core/framework/index_builder.h:51-59]().

### 5. Dumping the Built Index

Upon build completion, the resulting index is serialized using an `IndexDumper` interface (usually implemented by `FileDumper`), producing artifact files usable by the zvec runtime search engine [tools/core/local_builder.cc:33](), [src/include/zvec/core/framework/index_builder.h:61-70]().

---

### Pipeline Data Flow

```mermaid
graph TD
    YAML["YAML Configuration File"]
    RawData["Raw Vector Data (.vecs)"]
    VecHolder["VecsIndexHolder / VecsIndexSparseHolder"]
    Converter["RabitqConverter"]
    Streamer["HnswRabitqStreamer / IndexStreamer"]
    Builder["IndexBuilder::TrainAndBuild"]
    Dumper["FileDumper / IndexDumper"]
    IndexFile["Output Index File"]

    YAML --> VecHolder
    RawData --> VecHolder
    VecHolder --> Converter
    Converter --> Streamer
    VecHolder --> Streamer
    VecHolder --> Builder
    Builder --> Dumper
    Streamer --> Dumper
    Dumper --> IndexFile
```

Sources: `tools/core/local_builder.cc:40-220`(), `tools/core/local_builder_original.cc:50-170`(), `src/include/zvec/core/framework/index_builder.h:50-70`()

---

## YAML Configuration Schema

The configuration file passed to `local_builder` is expressed in YAML and parsed into nested `ailego::Params` [tools/core/local_builder.cc:89-123](). Key configuration fields include:

| YAML Section            | Key                      | Description                                                      |
|------------------------|--------------------------|------------------------------------------------------------------|
| Root                   | `BuilderClass`            | Name of the index build class / streamer (e.g. `HnswStreamer`)  |
|                        | `BuildFile`               | Input vector file path (`.vecs`)                                |
|                        | `DumpPath`                | Destination path for the built index                            |
|                        | `NeedTrain`               | Boolean to trigger training phase                               |
| `BuilderParams`        | Algorithm specific params | Parameters passed to the builder (e.g., HNSW graph settings)   |
| `RabitqConverterParams`| Quantizer options         | Parameters for RaBitQ quantizer initialization/training        |

The `prepare_params()` method parses YAML nodes recursively, distinguishing integer, float, bool, and string scalars, and nested map structures, storing them in `ailego::Params` objects [tools/core/local_builder.cc:89-123]().

### Parameter Parsing Logic Snippet

```cpp
bool prepare_params(YAML::Node &&config_params, ailego::Params &params) {
  for (auto it = config_params.begin(); it != config_params.end(); ++it) {
    string tag = it->second.Tag();
    if (tag == "tag:yaml.org,2002:int") {
      int64_t val = it->second.as<int64_t>();
      params.set(it->first.as<string>(), val);
    } else if (tag == "tag:yaml.org,2002:float") {
      float val = it->second.as<float>();
      params.set(it->first.as<string>(), val);
    } else if (tag == "tag:yaml.org,2002:bool") {
      bool val = it->second.as<bool>();
      params.set(it->first.as<string>(), val);
    } else {
      if (it->second.IsScalar()) {
        string val = it->second.as<string>();
        params.set(it->first.as<string>(), val);
      } else if (it->second.IsMap()) {
        ailego::Params sub_params;
        auto sub_node = it->second;
        if (!prepare_params(std::move(sub_node), sub_params)) {
          return false;
        }
        params.set(it->first.as<string>(), sub_params);
      }
    }
  }
  return true;
}
```

Sources: `tools/core/local_builder.cc:89-123`(), `tools/core/local_builder_original.cc:84-118`()

---

## Implementation Details

### VecsIndexHolder and VecsIndexSparseHolder

- `VecsIndexHolder` loads dense vector files in `.vecs` binary format and holds them in memory [tools/core/local_builder.cc:69](). It supports interruption via `stop()` [tools/core/local_builder.cc:80-82]().
- `VecsIndexSparseHolder` similarly loads sparse vector streams [tools/core/local_builder.cc:70]().
- These holders supply inputs to `IndexBuilder::TrainAndBuild` and `RabitqConverter` [tools/core/local_builder.cc:144](), [src/include/zvec/core/framework/index_builder.h:51-54]().

Sources: `tools/core/local_builder.cc:69-83`()

### RaBitQ Quantizer Integration

If RaBitQ support is enabled (`RABITQ_SUPPORTED`), the workflow involves [tools/core/local_builder.cc:27-30]():
- Initializing `RabitqConverter` with `RabitqConverterParams` [tools/core/local_builder.cc:125-139]().
- Training the converter on the builder holder via `rabitq_converter.train(*build_holder)` [tools/core/local_builder.cc:144]().
- Extracting an `IndexReformer` (`rabitq_converter.to_reformer()`) and attaching it to `HnswRabitqStreamer` [tools/core/local_builder.cc:148-152]().

Sources: `tools/core/local_builder.cc:125-179`(), `tools/core/local_builder_original.cc:120-172`()

### Hybrid Build Model: Streaming and Batch Build

- `IndexBuilder::TrainAndBuild` executes a two-pass holder setup, running `train()` followed by `build()` [src/include/zvec/core/framework/index_builder.h:51-58]().
- `IndexBuilder::TrainBuildAndDump` combines training, building, and dumping [src/include/zvec/core/framework/index_builder.h:61-70]().
- `IndexStreamer` implementations stream vectors into index structures incrementally [tools/core/local_builder.cc:125-169]().

Sources: `tools/core/local_builder.cc:125-169](), `src/include/zvec/core/framework/index_builder.h:50-70`()

### Metric and Data Type Handling

- Index metadata is managed via `IndexMeta`, specifying `DataType` (e.g., `DT_FP32`, `DT_INT8`), dimensions, and metrics (`SquaredEuclidean`, `Cosine`, etc.) [src/include/zvec/core/framework/index_meta.h:31-66]().
- `IndexMeta::serialize()` and `IndexMeta::deserialize()` handle persistence of metadata schemas into index binary headers [src/core/framework/index_meta.cc:40-134]().

Sources: `src/include/zvec/core/framework/index_meta.h:23-75](), `src/core/framework/index_meta.cc:40-134`()

### Storage Backend Configuration

- `local_builder` supports storage containers such as `MMapFileReadStorage` and `FileReadStorage` for reading and mounting built index payloads [src/core/utility/mmap_file_read_storage.cc:26-164](), [src/core/utility/file_read_storage.cc:27-188]().

Sources: `src/core/utility/mmap_file_read_storage.cc:150-164](), `src/core/utility/file_read_storage.cc:27-51`()

### Signal Handling and Interruption Support

- A SIGINT handler (`stop()`) sets `stop_now` and invokes `holder->stop()` to gracefully abort long-running data loads or training steps on the first interrupt [tools/core/local_builder.cc:72-83](). A second interrupt terminates immediately [tools/core/local_builder.cc:73-76]().

Sources: `tools/core/local_builder.cc:73-83`()

---

## Code Entity Mapping Diagrams

### Figure 1: Major Components and Interactions in local_builder

```mermaid
classDiagram
    class LocalBuilder {
        +main()
        +prepare_params()
        +setup_hnsw_rabitq_streamer()
    }
    class VecsIndexHolder {
        +load()
        +stop()
    }
    class IndexStreamer {
        <<interface>>
        +init()
        +open()
        +flush()
        +close()
    }
    class HnswRabitqStreamer {
        +set_reformer()
        +set_provider()
    }
    class IndexBuilder {
        +TrainAndBuild()
        +TrainBuildAndDump()
    }
    class RabitqConverter {
        +init()
        +train()
        +to_reformer()
    }

    LocalBuilder --> VecsIndexHolder : "loads raw data"
    LocalBuilder --> IndexStreamer : "orchestrates streaming"
    LocalBuilder --> RabitqConverter : "trains codebook"
    IndexStreamer <|-- HnswRabitqStreamer : "implements"
    LocalBuilder --> IndexBuilder : "invokes static build methods"
    HnswRabitqStreamer --> RabitqConverter : "uses reformer"
```

Sources: `tools/core/local_builder.cc:40-188](), `src/include/zvec/core/framework/index_builder.h:50-70`()

### Figure 2: Detailed Data Flow During Build

```mermaid
graph LR
    subgraph "Input Data Space"
        VEC["VecsIndexHolder"]
    end
    subgraph "Control Space"
        LB["local_builder::main()"]
        SHRS["setup_hnsw_rabitq_streamer()"]
    end
    subgraph "Core Algorithmic Space"
        RC["RabitqConverter"]
        HRS["HnswRabitqStreamer"]
        IB["IndexBuilder::TrainAndBuild"]
    end

    VEC --> LB
    LB --> SHRS
    SHRS --> RC
    RC -->|train| VEC
    RC -->|to_reformer| HRS
    LB --> IB
    IB -->|builds| HRS
```

Sources: `tools/core/local_builder.cc:60-179`(), `src/include/zvec/core/framework/index_builder.h:50-70`()

---

## Summary

`local_builder` is a robust offline indexing utility in zvec that provides:
- YAML-driven configuration parsing via `prepare_params()` [tools/core/local_builder.cc:89-123]().
- Ingestion of dense and sparse vectors through specialized holders [tools/core/local_builder.cc:69-70]().
- Quantization training and codebook generation via `RabitqConverter` [tools/core/local_builder.cc:125-147]().
- Streamed and batch index construction using `IndexStreamer` and `IndexBuilder` [tools/core/local_builder.cc:125-169](), [src/include/zvec/core/framework/index_builder.h:50-70]().
- Safe signal interruption handling [tools/core/local_builder.cc:73-83]().

Sources: `tools/core/local_builder.cc:40-220`()

---

# Page: recall and bench: Evaluation Tools

# recall and bench: Evaluation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/continuous_bench.yml](.github/workflows/continuous_bench.yml)
- [.github/workflows/scripts/run_vdb.sh](.github/workflows/scripts/run_vdb.sh)
- [python/tests/detail/test_db_config.py](python/tests/detail/test_db_config.py)
- [src/ailego/parallel/thread_pool.cc](src/ailego/parallel/thread_pool.cc)
- [src/binding/python/model/common/python_config.cc](src/binding/python/model/common/python_config.cc)
- [src/core/framework/index_mapping.cc](src/core/framework/index_mapping.cc)
- [src/core/utility/file_dumper.cc](src/core/utility/file_dumper.cc)
- [src/core/utility/file_read_storage.cc](src/core/utility/file_read_storage.cc)
- [src/core/utility/memory_dumper.cc](src/core/utility/memory_dumper.cc)
- [src/db/common/cgroup_util.cc](src/db/common/cgroup_util.cc)
- [src/db/common/cgroup_util.h](src/db/common/cgroup_util.h)
- [src/db/common/config.cc](src/db/common/config.cc)
- [src/include/zvec/core/framework/index_format.h](src/include/zvec/core/framework/index_format.h)
- [src/include/zvec/core/framework/index_mapping.h](src/include/zvec/core/framework/index_mapping.h)
- [src/include/zvec/core/framework/index_unpacker.h](src/include/zvec/core/framework/index_unpacker.h)
- [src/include/zvec/db/config.h](src/include/zvec/db/config.h)
- [tests/db/common/config_test.cc](tests/db/common/config_test.cc)
- [tests/db/common/global_resource_test.cc](tests/db/common/global_resource_test.cc)
- [tools/core/bench.cc](tools/core/bench.cc)
- [tools/core/helper.h](tools/core/helper.h)
- [tools/core/recall.cc](tools/core/recall.cc)

</details>



Evaluation tools in `zvec` provide critical capabilities for assessing the accuracy and performance of vector search indices. The primary tools covered here are the **recall accuracy** tool and the **bench performance** tool. Both tools interact intimately with the underlying core interface of indexes, invoking vector queries and analyzing results to provide quantitative metrics.

This page dives into the implementation details, data flow, and principal classes and functions powering these evaluation tools.

---

## 1. Recall: Accuracy Evaluation Tool

The **recall** tool evaluates the search accuracy by comparing query results from an index against a ground truth dataset, generally generated via brute-force linear search for exact nearest neighbors.

### Purpose & Scope

- Generate or load ground truth results via exact linear scan of the dataset.
- Support caching of ground truth results validated by CRC checksums for file integrity.
- Support multi-threaded execution to parallelize recall computation on multiple queries.
- Provide **compare-by-id mode**, verifying recall by exact document ID matches.
- Calculate recall metrics such as Recall@K for configurable top-K values.

### Implementation Details

The main implementation lies in the template class `Recall<T>`, which manages loading queries, generating or loading ground truth, recall calculation, and aggregation of results.

**Key features:**

- **Thread pool usage:** Uses an `ailego::ThreadPool` to parallelize recall computations. If thread count is zero, defaults to the CPU core count. The pool is managed internally [tools/core/recall.cc:30-54]().
- **Batching:** Supports query batching controlled by `batch_count_`. If batch count is less than one, batch API is disabled; otherwise, queries are aggregated [tools/core/recall.cc:48-53]().
- **Ground truth handling:** Attempts to load external ground truth files if provided; otherwise, generates internal ground truth via linear brute-force search on the index [tools/core/recall.cc:78-88]().
- **Compare-by-id mode:** Controlled by the global flag `g_compare_by_id`, alters recall comparison to exact ID match instead of score-based similarity [tools/core/recall.cc:18-19]().
- **Query input parsing:** Uses `TxtInputReader<T>` utility to read queries, sparse features, and optional metadata from text files with multi-level delimiters [tools/core/recall.cc:149-176]().
- **Logging output:** Optionally writes per-thread KNN and linear search outputs for offline validation, organized by thread files in an output directory [tools/core/recall.cc:100-115]().

### Core Functions and Classes

| Symbol | Description |
| --- | --- |
| `template <typename T> class Recall` | Orchestrates recall evaluation lifecycle including query loading, ground truth computation, multi-thread recall and metrics aggregation [tools/core/recall.cc:30-147](). |
| `Recall::run_dense()` | Runs recall evaluation for dense vector queries. Accepts the index interface, query parameters, configured recall top-K thresholds, and the ground truth count [tools/core/recall.cc:65-147](). |
| `Recall::load_gt_dense()` | Loads or generates dense ground truth datasets, performs linear scan if external GT file absent [tools/core/recall.cc:78-88](). |
| `Recall::recall_one_dense()` | Individual recall task executed in thread pool to process one query, perform search, and compare results to ground truth [tools/core/recall.cc:125-135](). |
| `TxtInputReader<T>` | Utility class for parsing raw input queries with support for sparse vector data and tag list metadata [tools/core/recall.cc:149-176](). |
| `parse_and_load_index_param()` | Helper function for parsing YAML configs and creating index and query parameters for recall and bench [tools/core/helper.h:63-93](). |

### Data Flow Diagram: Recall Evaluation

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query & Parameters"]
        RecallMetrics["Recall@K Metrics & Stats"]
    end

    subgraph "Code Entity Space"
        TxtReader["TxtInputReader::load_query"]
        GroundTruth["Recall::load_gt_dense (Linear Search)"]
        ThreadPool["ailego::ThreadPool"]
        RecallTask["Recall::recall_one_dense (Query Task)"]
        Index["core_interface::Index"]
        Helper["parse_and_load_index_param()"]
    end

    UserQuery --> TxtReader
    TxtReader --> GroundTruth
    GroundTruth --> RecallTask
    TxtReader --> ThreadPool
    ThreadPool --> RecallTask
    RecallTask --> Index
    Helper --> Index
    RecallTask --> RecallMetrics
```

**Explanation:**  

- User queries and parameters are parsed by `TxtInputReader`.  
- If no external ground truth file is provided, the tool generates ground truth by performing a linear (brute-force) search.  
- Recall calculations are distributed across multiple threads via a thread pool.  
- Each thread executes `recall_one_dense` tasks that perform vector search via the index and compare results to ground truth.  
- Final Recall@K metrics are aggregated and reported.

Sources:
[tools/core/recall.cc:30-54](), [tools/core/recall.cc:48-53](), [tools/core/recall.cc:78-88](), [tools/core/recall.cc:18-19](), [tools/core/recall.cc:149-176](), [tools/core/recall.cc:100-115](), [tools/core/recall.cc:30-147](), [tools/core/recall.cc:65-147](), [tools/core/recall.cc:125-135](), [tools/core/helper.h:63-93]()

---

## 2. Bench: Performance Measurement Tool

The **bench** tool benchmarks index search performance in terms of queries per second (QPS), latency statistics (mean, P99), and measures it under configurable concurrency and query batch sizes.

### Purpose & Scope

- Simulate concurrent query workloads using a thread pool.
- Support batching multiple queries in a single call for batch query performance evaluation.
- Run benchmark for a specified duration, collecting latencies and throughput metrics.
- Provide detailed latency distribution statistics and QPS.
- Support tag-based filtering to simulate filtered candidate sets.

### Implementation Details

The core class `Bench<T>` manages the benchmarking lifecycle:

- **Thread pool management:** Similar to recall, uses `ailego::ThreadPool` with threads set explicitly or defaulting to CPU count [tools/core/bench.cc:28-50]().
- **Query loading and batching:** Queries are loaded with `TxtInputReader` supporting sparse features and tags. Batches are formed if `batch_count_ > 1` by concatenating multiple queries and sparse vectors, along with tag lists [tools/core/bench.cc:61-143]().
- **Timed benchmark:** The benchmark runs for `bench_secs_` duration, monitored by wall clock elapsed time via `Monotime::MilliSeconds()`. Can stop on user interrupt signals [tools/core/bench.cc:158-177]().
- **Query dispatch:** Within worker threads, queries are executed repeatedly in a round-robin fashion across batches. Pre-filtering applies if tag-based filtering is configured via `FilterResultCache` and `IndexFilter` [tools/core/bench.cc:185-216]().
- **Statistics collection:** Latency samples and counts collected in `BenchResult` facilitate calculation of QPS, mean latency, and percentile latencies like P99 [tools/core/bench.cc:159-176]().
- **Output:** Results are printed to stdout at the end of the benchmark run for user analysis.

### Key Components

| Symbol | Description |
| --- | --- |
| `template <typename T> class Bench` | Manages concurrency, query batching, and benchmark execution of queries against index interface [tools/core/bench.cc:28-177](). |
| `Bench::run()` | Starts benchmarking threads, controls timing and termination, aggregates results [tools/core/bench.cc:146-177](). |
| `Bench::start_bench()` | Thread function that runs queries in a loop, applies filtering, and measures latency [tools/core/bench.cc:185-216](). |
| `BenchResult` | Singleton that collects per-query latency and count data, computes statistical metrics [tools/core/bench_result.h](). |
| `FilterResultCache` & `IndexFilter` | Implement tag pre-filtering for queries to simulate filter conditions before search [tools/core/bench.cc:194-213](). |
| `TxtInputReader<T>` | Loads dense queries and sparse tag metadata for batched query preparation [tools/core/bench.cc:61-143](). |

### Data Flow Diagram: Benchmarking Performance

```mermaid
graph LR
    subgraph "Natural Language Space"
        BenchConfig["Benchmark Configuration"]
        PerfStats["QPS, Latency, P99 Statistics"]
    end

    subgraph "Code Entity Space"
        BenchCls["Bench<T> Instance"]
        Pool["ailego::ThreadPool"]
        WorkerThread["Bench::start_bench (Worker Threads)"]
        IndexSearch["core_interface::Index::Search"]
        FilterCache["FilterResultCache / IndexFilter"]
        BResult["BenchResult (Latency & Count)"]
        TxtReader["TxtInputReader::load_query"]
    end

    BenchConfig --> BenchCls
    BenchCls --> TxtReader
    BenchCls --> Pool
    Pool --> WorkerThread
    WorkerThread --> IndexSearch
    WorkerThread --> FilterCache
    IndexSearch --> BResult
    BResult --> PerfReport
```

**Explanation:**  

- Benchmark configuration request is marshaled into a `Bench<T>` instance.  
- Queries are loaded from disk or input with sparse vector data and optional tag filters.  
- Worker threads execute queries from the batch sets, applying optional tag filtering pre-search.  
- Latency and QPS stats are collected in `BenchResult`, summarized and reported.

Sources:
[tools/core/bench.cc:28-50](), [tools/core/bench.cc:61-143](), [tools/core/bench.cc:158-177](), [tools/core/bench.cc:185-216](), [tools/core/bench.cc:159-176](), [tools/core/bench.cc:28-177](), [tools/core/bench.cc:146-177](), [tools/core/bench.cc:194-213](), [tools/core/bench_result.h]()

---

## 3. Shared Supporting Utilities and Configuration

### Global Configuration (Threading and Logging)

- Evaluation tools rely on `GlobalConfig` singleton to manage process-level settings including thread counts, memory capacity, and logging [src/include/zvec/db/config.h:35-217](), [src/db/common/config.cc:33-152]().
- Typical relevant settings:
  - `query_thread_count` and `optimize_thread_count` specify concurrency levels [src/include/zvec/db/config.h:95-96](), [src/include/zvec/db/config.h:105-106]().
  - Logging type and level (console or file) influence output verbosity [src/include/zvec/db/config.h:91-92]().
  - Thread binding is disabled by default and controlled at DB layer [src/include/zvec/db/config.h:97](), [src/include/zvec/db/config.h:107]().
- Initialization is idempotent and enforced to be called only once per process [src/db/common/config.cc:121-125]().
- The `jieba_dict_dir` setting for FTS tokenizers can be configured globally, via environment variable `ZVEC_JIEBA_DICT_DIR`, or per-field [src/include/zvec/db/config.h:111](), [src/db/index/column/fts_column/tokenizer/jieba_tokenizer.cc:36-45]().

### Index Parameter Loading Helper

- The helper function `parse_and_load_index_param()` (in `tools/core/helper.h`) parses YAML configurations to initialize index and query parameters, returning a pointer to a `core_interface::Index` instance configured for recall or bench.
- It supports parsing parameters such as index types, refiner parameters, quantization options, and query parameters.

### Query Input Parsing

- Query inputs for both recall and bench tools are parsed with `TxtInputReader<T>`, which supports flexible text input formats:
  - Multi-level splitting by separators.
  - Loading dense vectors, sparse vector components, and tag lists.
- This utility converts text-based query files into in-memory structures optimized for batch processing.

### Continuous Benchmark Workflow Automation

- Continuous performance benchmarking is automated via a GitHub Actions workflow `.github/workflows/continuous_bench.yml` (currently disabled) that triggers manual workflow_dispatch events.
- It invokes the `vectordbbench` command-line tool with `zvec` backend for different quantize types and dataset cases.
- Results such as QPS, recall, and latency (P99) are extracted and exported as Prometheus metrics to an external metrics server [.github/workflows/scripts/run_vdb.sh:3-86]().

Sources:
[src/include/zvec/db/config.h:35-217](), [src/db/common/config.cc:33-152](), [src/include/zvec/db/config.h:95-96](), [src/include/zvec/db/config.h:105-106](), [src/include/zvec/db/config.h:91-92](), [src/include/zvec/db/config.h:97](), [src/include/zvec/db/config.h:107](), [src/db/common/config.cc:121-125](), [src/include/zvec/db/config.h:111](), [src/db/index/column/fts_column/tokenizer/jieba_tokenizer.cc:36-45](), [tools/core/helper.h](), [tools/core/recall.cc:149-176](), [tools/core/bench.cc:61-143](), [.github/workflows/continuous_bench.yml:9](), [.github/workflows/scripts/run_vdb.sh:3-86]()

---

# Summary Tables of Core Classes

| Tool | Core Class | Responsibilities |
| --- | --- | --- |
| Recall | `Recall<T>` | Loads queries, generates or loads ground truth, performs multi-threaded recall evaluation, computes recall@K metrics. |
| Bench | `Bench<T>` | Loads queries, batches queries, runs concurrent query execution, measures latency and QPS, performs optional tag filtering. |
| Shared | `TxtInputReader<T>` | Parses query inputs including sparse vectors and tag metadata for batched queries. |
| Shared | `GlobalConfig` | Manages global configuration like thread counts, memory limits, and log settings. |
| Shared | `parse_and_load_index_param()` | Parses YAML configs into index and query parameter instances, creates index interfaces. |

---

# Diagrams Recap

### Recall Tool: From Natural Language Space to Code Entities

```mermaid
graph TD
    UserQueries["User Query Input"]
    QueryLoader["TxtInputReader::load_query"]
    GroundTruthGen["Recall::load_gt_dense (linear brute-force)"]
    ThreadPool["ailego::ThreadPool"]
    RecallTask["Recall::recall_one_dense"]
    IndexIface["core_interface::Index"]
    ConfigHelper["parse_and_load_index_param()"]
    RecallStats["Recall Metrics Output"]

    UserQueries --> QueryLoader
    QueryLoader --> GroundTruthGen
    QueryLoader --> ThreadPool
    ThreadPool --> RecallTask
    RecallTask --> IndexIface
    ConfigHelper --> IndexIface
    RecallTask --> RecallStats
```

### Bench Tool: From Natural Language Space to Code Entities

```mermaid
graph LR
    BenchConfig["Bench Config (concurrency, batch count)"]
    QueryLoader["TxtInputReader::load_query"]
    ThreadPool["ailego::ThreadPool"]
    BenchWorker["Bench::start_bench (multiple threads)"]
    IndexSearch["core_interface::Index::Search"]
    FilterCache["FilterResultCache / IndexFilter"]
    StatCollector["BenchResult (latency, qps stats)"]
    PerfReport["Performance Metrics Output"]

    BenchConfig --> QueryLoader
    QueryLoader --> ThreadPool
    ThreadPool --> BenchWorker
    BenchWorker --> IndexSearch
    BenchWorker --> FilterCache
    IndexSearch --> StatCollector
    StatCollector --> PerfReport
```

---

# References

- Recall Tool implementation: `tools/core/recall.cc:15-210`  
- Bench Tool implementation: `tools/core/bench.cc:28-216`  
- Global Configuration: `src/include/zvec/db/config.h:35-217`, `src/db/common/config.cc:33-152`  
- Index parameter helper: `tools/core/helper.h:63-192`  
- Query input parsing: `tools/core/recall.cc:149-176`, `tools/core/bench.cc:61-143`  
- Continuous benchmark automation: `.github/workflows/scripts/run_vdb.sh:3-86`  

Sources:  
[tools/core/recall.cc](), [tools/core/bench.cc](), [tools/core/helper.h](), [src/include/zvec/db/config.h](), [src/db/common/config.cc](), [.github/workflows/scripts/run_vdb.sh](), [src/db/index/column/fts_column/tokenizer/jieba_tokenizer.cc]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/01-ci-pipeline.yml](.github/workflows/01-ci-pipeline.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/bazel.cmake](cmake/bazel.cmake)
- [cmake/version.cmake](cmake/version.cmake)
- [examples/c++/CMakeLists.txt](examples/c++/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ailego/CMakeLists.txt](src/ailego/CMakeLists.txt)
- [src/ailego/math/inner_product_matrix_fp16_avx.cc](src/ailego/math/inner_product_matrix_fp16_avx.cc)
- [src/ailego/math/inner_product_matrix_fp16_avx512fp16.cc](src/ailego/math/inner_product_matrix_fp16_avx512fp16.cc)
- [src/ailego/math/inner_product_matrix_fp32_sse.cc](src/ailego/math/inner_product_matrix_fp32_sse.cc)
- [src/ailego/math/mips_euclidean_distance_matrix_fp32_sse.cc](src/ailego/math/mips_euclidean_distance_matrix_fp32_sse.cc)
- [src/binding/CMakeLists.txt](src/binding/CMakeLists.txt)
- [src/binding/c/CMakeLists.txt](src/binding/c/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)

</details>



This section provides an overview of the infrastructure used to build, package, and distribute the `zvec` engine. The system is designed to handle a complex C++ core with SIMD optimizations, provide Python bindings via `pybind11`, and ensure cross-platform compatibility across Linux (x86_64/ARM64), macOS (ARM64), Windows (x64), and mobile/embedded platforms like Android, iOS, and RISC-V.

## Architecture Overview

The `zvec` build and distribution pipeline bridges high-performance C++ code with the Python ecosystem. It uses CMake as the primary build engine, augmented by a Bazel-like macro layer for target definition, and `scikit-build-core` for Python integration.

### Build and Distribution Flow

The following diagram illustrates the relationship between source code entities (`CPP`, `PY`, `CM`, `PJ`, `MAP`), build system components (`BZ`, `SK`, `CBW`, `PB`), and generated artifacts (`BIN`, `WHL`, `SO`, `C_API`):

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        CPP["C++ Source src/"]
        PY["Python Source python/zvec/"]
        CM["CMakeLists.txt"]
        PJ["pyproject.toml"]
        MAP["exports.map / exports.mac"]
    end

    subgraph "Build_System"
        BZ["bazel.cmake macros"]
        SK["scikit-build-core"]
        CBW["cibuildwheel"]
        PB["pybind11_add_module"]
    end

    subgraph "Artifacts"
        BIN["Binary Tools local_builder, bench"]
        WHL["Python Wheels .whl"]
        SO["_zvec.so / .dylib / .pyd"]
        C_API["zvec_c_api"]
    end

    CPP --> BZ
    CM --> BZ
    BZ --> BIN
    BZ --> C_API
    
    PY --> SK
    PJ --> SK
    MAP --> PB
    SK --> CBW
    CBW --> WHL
    SO -- "Bundled_in" --> WHL
    PB --> SO
```

This diagram shows C++ and Python source repositories feeding into CMake with Bazel-like macros and `scikit-build-core`, resulting in native binaries, shared libraries, and Python wheel packages.

Sources: [CMakeLists.txt:8-112](), [src/binding/c/CMakeLists.txt:52-55](), [cmake/bazel.cmake:14-130]()

---

## CMake Build System

The core C++ engine and tools are managed by CMake, enhanced by a custom macro layer defined in `cmake/bazel.cmake` that models Bazel-style targets. This design simplifies managing multiple internal libraries, subprojects, and targets with consistent compiler flags and dependencies.

### Key Build Features

- **Bazel-like Macros for Target Definitions:**  
  The macros `cc_library`, `cc_binary`, `cc_test`, `cc_proto_library` (among others) encapsulate C++ and CUDA compilation, linking, headers, and dependencies into concise target declarations [cmake/bazel.cmake:14-133]().

- **Hardware Feature Detection and Compile Flags:**  
  The build system auto-detects CPU capabilities (e.g., SSE, AVX2, AVX512, AVX512FP16 for x86_64; NEON for ARM) and applies related `-march` or MSVC `/arch` compiler flags per file or submodule to produce optimized SIMD kernels [CMakeLists.txt:109-112](), [src/ailego/CMakeLists.txt:20-117]().

- **Conditional Compilation for Algorithm Support:**  
  Support for algorithms like RaBitQ and DiskANN is toggled based on CPU/OS detection, filtering out unsupported architecture files [src/core/CMakeLists.txt:33-50](). The `ZVEC_ON_MUSL` flag is also detected to adjust for smaller stack sizes on musl libc [CMakeLists.txt:59-70](), affecting memory allocation in sparse vector operations [src/ailego/math/inner_product_matrix_fp32_sse.cc:169-176](), [src/ailego/math/inner_product_matrix_fp16_avx.cc:169-176]().

- **Shared Library and Static Library Configuration:**  
  Options control whether the build outputs single all-in-one shared libraries (`libzvec.so`) or static component libraries [src/CMakeLists.txt:18-171](). The C API library `zvec_c_api` is built as a shared library and can statically link internal `zvec` components [src/binding/c/CMakeLists.txt:52-55]().

- **MSVC Compilation Defaults:**  
  On Windows, the build uses `/Z7` embedded debug info instead of `/Zi` to improve compatibility with `sccache`, alongside warning suppressions for cleaner build logs [CMakeLists.txt:10-40]().

For full details on toggles, hardware detection, and all CMake macros, see the child page [CMake Build Configuration](#7.1).

Sources: [CMakeLists.txt:1-137](), [cmake/bazel.cmake:1-133](), [src/ailego/CMakeLists.txt:20-117](), [src/CMakeLists.txt:18-171](), [src/binding/c/CMakeLists.txt:52-55]()

---

## Third-Party Dependencies

The project vendor-manages third-party dependencies under the `thirdparty/` directory using submodules and CMake's `ExternalProject_Add`. Managed components include Apache Arrow, RocksDB, antlr4, lz4, CRoaring, FastPFOR (with SIMDe/RISC-V patches), snowball stemmer codegen, cppjieba, utf8proc, yaml-cpp, googletest, glog, gflags, magic_enum, and RaBitQ-Library.

Dependencies are patched for compatibility and performance, and integration is controlled via CMake options to balance build reproducibility with modern C++ standards and ABI compatibility.

For detailed third-party dependency management and patching strategies, see [Third-Party Dependencies](#7.2).

Sources: [CMakeLists.txt:1-137]()

---

## Python Packaging and Wheel Distribution

`zvec` integrates with the Python packaging ecosystem via `scikit-build-core`, which uses CMake machinery for native extension compilation plus standardized setup via `pyproject.toml`.

- **Scikit-build-core and cibuildwheel:**  
  The Python package build pipeline supports multiple Python versions and platforms (Linux x86_64/ARM64, manylinux/musllinux, macOS ARM64, and Windows AMD64). `cibuildwheel` standardizes cross-platform wheel building with appropriate ABI tags and auditwheel fixes for Linux compatibility [src/binding/python/CMakeLists.txt:38-79]().

- **Versioning and Symbol Visibility:**  
  Linking uses linker version scripts (`exported_symbols_cpp.lds` on Linux, `exported_symbols_cpp.txt` on macOS) for symbol control, reducing final binary size and hiding internal symbols [src/CMakeLists.txt:152-167](). On musl libc environments, static linking of libstdc++ and libgcc is employed [src/CMakeLists.txt:121-143]().

- **Smoke Tests Post-Publish:**  
  After deployment, separate smoke tests ensure the wheel imports correctly and passes basic API version checks across different environments [.github/cmake/sdk-smoke/smoke.c:1-22](), [.github/cmake/sdk-smoke/CMakeLists.txt:1-64]().

For comprehensive Python packaging details, see [Python Packaging and Wheel Distribution](#7.3).

Sources: [src/binding/python/CMakeLists.txt:38-79](), [src/CMakeLists.txt:121-167]()

---

## CI/CD Pipelines

`zvec` employs GitHub Actions workflows for continuous integration, testing, and automated package release processes. The pipeline spans multiple OSes and architectures, including Linux, macOS, Windows, Android, iOS, and RISC-V cross-compilation.

### Pipeline Overview

- **Main Build and Test:**  
  The main CI pipeline, defined in `.github/workflows/01-ci-pipeline.yml`, orchestrates builds and tests across platforms including macOS, Linux, Windows, Android, iOS, and musllinux [01-ci-pipeline.yml:55-142]().
- **Nightly Coverage Reports & Quality Gates:**  
  Nightly jobs generate coverage reports via Codecov [.github/workflows/nightly_coverage.yml:1-102](), while `lint` and `clang-tidy` jobs act as automated PR quality gates [01-ci-pipeline.yml:39-53]().

### CI Workflow Coordination Diagram

```mermaid
graph TD
    subgraph "Triggers"
        PUSH["Push_to_main"]
        PR["Pull_Request"]
        SCHED["Nightly_Schedule"]
        WD["Workflow_Dispatch"]
    end

    subgraph "Quality_Gates"
        LINT_WF["02-lint-check.yml"]
        CLANG_TIDY_WF["clang_tidy.yml"]
        COV_WF["nightly_coverage.yml"]
        CMAKE_SUB_WF["08-cmake-subproject-integration.yml"]
    end

    subgraph "Build_&_Test_Matrix"
        MACOS_LINUX_BUILD["03-macos-linux-build.yml"]
        WINDOWS_BUILD["05-windows-build.yml"]
        ANDROID_BUILD["04-android-build.yml"]
        IOS_BUILD["06-ios-build.yml"]
        MUSLLINUX_BUILD["09-musllinux-build.yml"]
    end

    subgraph "Artifacts_&_Reports"
        CODECOV["Codecov_Upload"]
        WHEELS["Python_Wheels"]
        SUBPROJECT_BIN["Subproject_Examples"]
    end

    PUSH --> LINT_WF
    PR --> LINT_WF
    PUSH --> CLANG_TIDY_WF
    PR --> CLANG_TIDY_WF

    LINT_WF --> MACOS_LINUX_BUILD
    CLANG_TIDY_WF --> MACOS_LINUX_BUILD

    LINT_WF --> WINDOWS_BUILD
    CLANG_TIDY_WF --> WINDOWS_BUILD

    LINT_WF --> ANDROID_BUILD
    CLANG_TIDY_WF --> ANDROID_BUILD

    LINT_WF --> IOS_BUILD
    CLANG_TIDY_WF --> IOS_BUILD

    LINT_WF --> MUSLLINUX_BUILD
    CLANG_TIDY_WF --> MUSLLINUX_BUILD

    SCHED --> COV_WF
    COV_WF --> CODECOV
    SCHED --> CMAKE_SUB_WF
    CMAKE_SUB_WF --> SUBPROJECT_BIN

    WD --> WHEELS
```

For a detailed description of the workflows, matrix build configurations, and quality gates, see [CI Pipelines and Code Quality](#7.4).

Sources: [.github/workflows/01-ci-pipeline.yml:39-141]()

---

## Child Pages

| Section | Title | Description |
|---|---|---|
| 7.1 | [CMake Build Configuration](#7.1) | Detailed build macros, hardware flags, shared/static library targets, and versioning. |
| 7.2 | [Third-Party Dependencies](#7.2) | Management of thirdparty submodules, patches, and integration strategy. |
| 7.3 | [Python Packaging and Wheel Distribution](#7.3) | Python integration via scikit-build-core, cibuildwheel, symbol visibility, and packaging.|
| 7.4 | [CI Pipelines and Code Quality](#7.4) | GitHub Actions workflows for cross-platform builds, tests, coverage, linting, and releases.|

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cmake/sdk-smoke/CMakeLists.txt](.github/cmake/sdk-smoke/CMakeLists.txt)
- [.github/cmake/sdk-smoke/smoke.c](.github/cmake/sdk-smoke/smoke.c)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/bazel.cmake](cmake/bazel.cmake)
- [cmake/option.cmake](cmake/option.cmake)
- [cmake/version.cmake](cmake/version.cmake)
- [examples/c++/CMakeLists.txt](examples/c++/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ailego/CMakeLists.txt](src/ailego/CMakeLists.txt)
- [src/binding/CMakeLists.txt](src/binding/CMakeLists.txt)
- [src/binding/c/CMakeLists.txt](src/binding/c/CMakeLists.txt)
- [src/core/algorithm/flat/CMakeLists.txt](src/core/algorithm/flat/CMakeLists.txt)
- [src/core/algorithm/flat_sparse/CMakeLists.txt](src/core/algorithm/flat_sparse/CMakeLists.txt)
- [src/core/algorithm/hnsw/CMakeLists.txt](src/core/algorithm/hnsw/CMakeLists.txt)
- [src/core/algorithm/hnsw_sparse/CMakeLists.txt](src/core/algorithm/hnsw_sparse/CMakeLists.txt)
- [src/core/algorithm/ivf/CMakeLists.txt](src/core/algorithm/ivf/CMakeLists.txt)
- [src/core/algorithm/vamana/CMakeLists.txt](src/core/algorithm/vamana/CMakeLists.txt)
- [src/core/metric/CMakeLists.txt](src/core/metric/CMakeLists.txt)
- [src/core/mixed_reducer/CMakeLists.txt](src/core/mixed_reducer/CMakeLists.txt)
- [src/db/CMakeLists.txt](src/db/CMakeLists.txt)
- [src/db/index/CMakeLists.txt](src/db/index/CMakeLists.txt)
- [src/db/index/column/fts_column/tokenizer/token_filter.h](src/db/index/column/fts_column/tokenizer/token_filter.h)
- [thirdparty/CMakeLists.txt](thirdparty/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)

</details>



The purpose of this page is to document the CMake build system configuration for `zvec`, detailing its modular and macro-driven approach to defining targets, managing options, detecting hardware features, configuring build types, and integrating subprojects and versioning.

---

## 1. Overview

The root `CMakeLists.txt` initializes the build environment, configures compiler and linker flags, detects platform and CPU capabilities, and includes custom CMake modules:

- `cmake/bazel.cmake`: Defines high-level macros (`cc_library`, `cc_binary`, `cc_test`, etc.) that simplify building static/shared libraries, executables, tests, and protobuf targets with consistent patterns [cmake/bazel.cmake:1-133]().
- `cmake/option.cmake`: Contains toggles and logic for CPU microarchitecture options, compiler flag validations, and hardware feature detection [cmake/option.cmake:1-193]().
- `cmake/version.cmake`: Manages project version definitions exposed to build targets and generated headers.

After setting options and auto-detection, it adds subdirectories for core libraries, database layer, bindings, tools, and third-party dependencies. It also defines all-in-one shared libraries that aggregate static component libraries into single shared objects for easier use and distribution [src/CMakeLists.txt:10-171]().

Sources: [CMakeLists.txt:1-95](), [cmake/bazel.cmake:1-133](), [cmake/option.cmake:1-193](), [src/CMakeLists.txt:10-171]()

---

## 2. The `bazel.cmake` Macro Layer

The `bazel.cmake` module implements a macro layer inspired by Bazel's BUILD syntax to abstract CMake target declarations, reducing repetitive boilerplate and enforcing project-wide policies [cmake/bazel.cmake:1-133]().

### Key Functions / Macros

| Macro            | Functionality                                           | Core Arguments & Behavior                                |
|------------------|--------------------------------------------------------|----------------------------------------------------------|
| `cc_library`     | Build C/C++ static/shared library                       | `NAME`, `SRCS`, `INCS`, `PUBINCS`, `LIBS`, `DEFS`, `VERSION`; supports `STATIC`, `SHARED`, `OBJECTS`, `STRICT`, `ALWAYS_LINK`, `PACKED` flags. Adds standard include dirs, sets visibility, and links libraries intelligently. [cmake/bazel.cmake:13-30]() |
| `cc_binary`      | Build C/C++ executable binary                           | `NAME`, `SRCS`, `INCS`, `DEFS`, `LIBS`, `VERSION`; supports `STRICT` and `PACKED`. Links dependencies, sets entry points. [cmake/bazel.cmake:34-47]() |
| `cc_test`        | Build C/C++ executable test program                     | Extends `cc_binary` with additional testing arguments, enables test suite registration. [cmake/bazel.cmake:50-63]() |
| `cc_gtest`, `cc_gmock` | Build GoogleTest / GoogleMock executable programs    | Specialized test macros with built-in gtest/gmock linkage. [cmake/bazel.cmake:91-120]() |
| `cc_proto_library` | Generate protobuf sources and build protobuf library     | Handles `.proto` file compilation, C++ wrapper generation, and links to protobuf compiler/runtime. Defines `NAME`, `SRCS`, `PROTOROOT`. [cmake/bazel.cmake:122-133]() |
| `cuda_library`, `cuda_binary`, `cuda_test` | CUDA target variants                            | Similar to `cc_library` and `cc_binary` but with CUDA flags support and linking. [cmake/bazel.cmake:145-193]() |

### Behavior and Data Flow

- These macros encapsulate common CMake commands such as `add_library()`, `add_executable()`, `target_include_directories()`, `target_link_libraries()`, and compiler options setup.
- They perform dependency checking and transparently add include directories for public/private visibility.
- Support for `OBJECTS` mode to generate object libraries for use in all-in-one shared library bundling [cmake/bazel.cmake:30]().
- Export definitions are managed to control symbol visibility especially on Windows [cmake/bazel.cmake:29]().
- Version strings passed from `version.cmake` are injected automatically [cmake/bazel.cmake:28]().

This macro layer is included early by the root `CMakeLists.txt` and core subprojects to standardize target declaration [CMakeLists.txt:93]().

```mermaid
flowchart LR
    RootCMake["CMakeLists.txt"] -->|Includes| BazelMacros["cmake/bazel.cmake"]
    BazelMacros -->|Defines| cc_library["cc_library"]
    BazelMacros --> cc_binary["cc_binary"]
    BazelMacros --> cc_test["cc_test"]
    BazelMacros --> cc_gtest["cc_gtest"]
    BazelMacros --> cc_proto_library["cc_proto_library"]
    SubprojectCMake["src/CMakeLists.txt"] -->|Uses macros| cc_library
    SubprojectCMake --> cc_proto_library
```
Sources: [cmake/bazel.cmake:1-230](), [src/CMakeLists.txt:1-9]()

---

## 3. Build Options and Hardware Feature Detection (`option.cmake`)

This module controls compilation flags selection, hardware microarchitecture toggles, and feature detection to specialize generated code for available CPUs [cmake/option.cmake:1-193]().

### Architecture Options and Flags

- Options are provided to explicitly enable/disable microarchitectures and ISA sets such as:
  - Intel: Nehalem, Sandy Bridge, Haswell, Broadwell, Skylake, Skylake AVX512, Icelake, Sapphire Rapids, Emerald Rapids, Granite Rapids [cmake/option.cmake:6-15]().
  - AMD Zen1/Zen2/Zen3 [cmake/option.cmake:20-22]().
  - ARM: ARMv8-A through ARMv8.6-A [cmake/option.cmake:25-31]().
  - `ENABLE_NATIVE`: Enable native CPU architecture flag [cmake/option.cmake:17]().
  - `AUTO_DETECT_ARCH`: Controls automatic detection toggled by default unless overridden [cmake/option.cmake:48]().

- The function `setup_compiler_march_for_x86` attempts to find supported `-march` (or MSVC `/arch:`) flags for SSE, AVX2, AVX512, AVX512FP16 instruction sets on x86 architectures, setting up variables used for source-level per-file compilation flags [cmake/option.cmake:130-192]().

- ARM architectures on non-MSVC compilers add `-march=armv8-a` for NEON support [cmake/option.cmake:100-104]().

### Applying Flags

- If options are set explicitly, `AUTO_DETECT_ARCH` disables to avoid conflicts [cmake/option.cmake:49-55]().
- Checks compiler support for flags, fails if mandatory flags are not supported [cmake/option.cmake:80-86]().
- Uses internal helpers `_AppendFlags` to accumulate compiler flags [cmake/option.cmake:59-65]().

### Usage in Subprojects

- The subprojects assign these flags to source files needing specific ISA support:
  - `src/ailego` assigns SSE, AVX2, AVX512, AVX512FP16 dispatch files with the corresponding flags [src/ailego/CMakeLists.txt:61-91]().
  - `src/db` sets SSE and AVX2 flags for specialized files like `bitpacked_simd_sse41.cc` and `bitpacked_simd_avx2.cc` [src/db/CMakeLists.txt:17-23]().

```mermaid
graph TD
    option_cmake["cmake/option.cmake"] -->|Defines options| arch_options["ARCH_OPTIONS"]
    arch_options -->|Check compiler support| setup_march["setup_compiler_march_for_x86"]
    setup_march -->|Sets flags| MATH_MARCH_FLAGS["MATH_MARCH_FLAG_SSE, AVX2, AVX512, AVX512FP16"]
    MATH_MARCH_FLAGS --> ailego_build["src/ailego/CMakeLists.txt"]
    ailego_build -->|Sets source compile properties| math_files_sse["math files sse"]
    ailego_build --> math_files_avx2["math files avx2"]
    ailego_build --> math_files_avx512["math files avx512"]
    ailego_build --> math_files_avx512fp16["math files avx512fp16"]
```
Sources: [cmake/option.cmake:1-193](), [src/ailego/CMakeLists.txt:20-123](), [src/db/CMakeLists.txt:10-25]()

---

## 4. Build Types and Compiler Flags

Standard CMake build types (`Debug`, `Release`, `Coverage`, `RelWithDebInfo`) are supported with specific compiler optimization and debug info settings.

### Key Compiler Flags

| Flag / Variable              | Purpose                                   |
|-----------------------------|-------------------------------------------|
| `-Wall -Werror=return-type` | Treat warnings as errors (GCC/Clang)      | [CMakeLists.txt:44-45]()
| `/Z7`                       | MSVC debug info embedded in object files  | [CMakeLists.txt:13-20]()
| `/EHsc`                     | MSVC exception handling model              | [CMakeLists.txt:22]()
| `-ffunction-sections`        | Enable fine-grained dead code elimination| [CMakeLists.txt:47]()
| `-fdata-sections`            | Enable fine-grained dead data elimination | [CMakeLists.txt:47]()

### MSVC Specifics

- Sets Unicode source encoding with `/utf-8` [CMakeLists.txt:11]().
- Fixes warnings related to data type conversions [CMakeLists.txt:27-40]().
- Enables `/Z7` debug info format for compatibility with sccache/ccache [CMakeLists.txt:13-20]().
- Uses `/arch:AVX2` or `/arch:AVX512` when available for specialized instruction sets [cmake/option.cmake:136-148]().

### LTO (Link-Time Optimization)

- Controls LTO via `ZVEC_ENABLE_LTO` option [CMakeLists.txt:79]().
- Enabled only for `Release` builds if compiler supports IPO [CMakeLists.txt:80-89]().

### musl Detection

- The build detects musl libc on Linux by examining `ldd` output to toggle `ZVEC_ON_MUSL` for musl ABI compatibility [CMakeLists.txt:56-70](). This affects downstream compilation and linking behavior, especially for static linking of libraries like `libstdc++` to avoid runtime linker issues on musl-based distros [src/ailego/CMakeLists.txt:135-136]().

Sources: [CMakeLists.txt:1-70](), [cmake/option.cmake:136-148](), [src/ailego/CMakeLists.txt:135-136]()

---

## 5. Shared Library Targets and All-in-One Static Library Bundling (`src/CMakeLists.txt`)

The codebase organizes its internal components into static libraries and then provides all-in-one shared libraries bundling these with special linker options to guarantee inclusion and symbol visibility [src/CMakeLists.txt:10-171]().

### Internal Components

| Library Target    | Description                     |
|-------------------|--------------------------------|
| `zvec_ailego`     | Utility and acceleration layer | [src/ailego/CMakeLists.txt:140-145]()
| `zvec_core`       | Core ANN algorithm libraries   | [src/CMakeLists.txt:7]()
| `zvec` (DB Layer) | Database engine static library  | [src/db/CMakeLists.txt:35-56]()

### All-in-One Shared Libraries

- The root `src/CMakeLists.txt` exposes function `zvec_add_all_in_one_shared` which: [src/CMakeLists.txt:21-171]()
  - Creates a shared library target with a stub C++ source for linking [src/CMakeLists.txt:39-42]().
  - Links all internal static libraries forcibly:
    - On Linux/Unix: uses `-Wl,--whole-archive` ... `-Wl,--no-whole-archive` linker flags [src/CMakeLists.txt:114-117]().
    - On macOS: uses `-Wl,-force_load` per library [src/CMakeLists.txt:99-101]().
    - On Windows: leverages object library targets with export definitions to control symbol visibility and avoid DLL export conflicts [src/CMakeLists.txt:63-77]().
  - Performs static linking of `libstdc++` and `libgcc` on Linux if static libraries are available for better portability [src/CMakeLists.txt:121-143]().

- Examples include all-in-one shared libs named like `libzvec.so`, `libzvec_core.so`, `libzvec_ailego.so` [CMakeLists.txt:125-128]().

```mermaid
flowchart TD
  StaticLibs["zvec_ailego zvec_core zvec"] -->|Force-archive linking| AllInOne["zvec_add_all_in_one_shared"]
  AllInOne --> Executables["db-example ailego-example core-example"]
```
Sources: [src/CMakeLists.txt:10-171](), [src/ailego/CMakeLists.txt:139-145](), [src/db/CMakeLists.txt:35-56]()

---

## 6. Subproject Integration and Versioning

### Subprojects

The main subdirectories include:

- `src/ailego/`: Utility and SIMD kernel implementations built with hardware flags assigned [src/CMakeLists.txt:5]().
- `src/core/`: Core ANN library implementations, some conditional on hardware support [src/CMakeLists.txt:7]().
- `src/db/`: Database engine with dependencies on Arrow, RocksDB, and other third-party libraries [src/CMakeLists.txt:8]().
- `src/binding/python/`: Python bindings using pybind11, built conditionally [src/CMakeLists.txt:9]().
- `src/binding/c/`: C API layer built as a fat shared library embedding all internal libs statically to simplify distribution [src/CMakeLists.txt:9]().

Each subproject uses `cc_library` macros from `bazel.cmake` and includes `option.cmake` to pick up hardware and compilation options [src/ailego/CMakeLists.txt:1-2](), [src/db/CMakeLists.txt:1-2]().

### Versioning (`version.cmake`)

The project version is defined centrally and injected into all library targets and relevant header files:

- `cmake/version.cmake` produces version strings (e.g., `ZVEC_VERSION_STRING`) used in target properties and header templates.
- The C API headers embed the version, allowing runtime version queries [src/binding/c/CMakeLists.txt:20-32](), [.github/cmake/sdk-smoke/smoke.c:5-14]().
- All main libraries set the `VERSION` property for packaging and tooling feedback [src/ailego/CMakeLists.txt:144](), [src/db/CMakeLists.txt:55]().

Sources: [cmake/version.cmake](), [src/binding/c/CMakeLists.txt:20-32](), [src/ailego/CMakeLists.txt:144](), [src/db/CMakeLists.txt:55](), [src/CMakeLists.txt:5-9](), [.github/cmake/sdk-smoke/smoke.c:5-14]()

---

## 7. Detailed Data Flow: Building Shared Libraries with Architecture Awareness

```mermaid
flowchart TD
  RootCMake["CMakeLists.txt"] --> bazel_cmake["cmake/bazel.cmake"]
  RootCMake --> option_cmake["cmake/option.cmake"]
  RootCMake --> version_cmake["cmake/version.cmake"]
  RootCMake --> ailego_dir["src/ailego"]
  RootCMake --> core_dir["src/core"]
  RootCMake --> db_dir["src/db"]
  RootCMake --> binding_c["src/binding/c"]
  RootCMake --> binding_python["src/binding/python"]

  option_cmake -->|Sets compiler flags| ailego_dir
  option_cmake --> core_dir
  option_cmake --> db_dir

  bazel_cmake -->|Defines macros| ailego_dir
  bazel_cmake --> core_dir
  bazel_cmake --> db_dir
  bazel_cmake --> binding_c
  bazel_cmake --> binding_python

  ailego_dir --> static_lib_ailego["zvec_ailego"]
  core_dir --> static_lib_core["zvec_core"]
  db_dir --> static_lib_db["zvec"]

  static_lib_ailego --> all_in_one_shared["libzvec_ailego.so"]
  static_lib_core --> all_in_one_shared_core["libzvec_core.so"]
  static_lib_db --> all_in_one_shared_all["libzvec.so"]

  all_in_one_shared --> binding_python
  all_in_one_shared_core --> binding_python
  all_in_one_shared_all --> binding_c
```
Sources: [src/CMakeLists.txt:10-171](), [src/binding/c/CMakeLists.txt:40-190](), [CMakeLists.txt:125-128]()

---

## References

- `cmake/bazel.cmake`: Macro layer providing `cc_library`, `cc_binary`, `cc_test`, and related build macros.
- `cmake/option.cmake`: Defines CPU architecture flags, compiler compatibility checks, and hardware detection logic.
- `cmake/version.cmake`: Central version management.
- `src/CMakeLists.txt`: Root project configuration including third-party libraries and shared library bundling.
- `src/ailego/CMakeLists.txt`: SIMD and architecture-specific source compilation with appropriate flags.
- `src/db/CMakeLists.txt`: Database layer linking to third-party libraries.
- `src/binding/c/CMakeLists.txt`: Building fat standalone C API shared library targeting zero external dependencies.
- `examples/c++/CMakeLists.txt`: Example of how C++ applications link against the shared libraries.

Sources: All citations as linked inline above.

---

# Page: Third-Party Dependencies

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitmodules](.gitmodules)
- [cmake/utils.cmake](cmake/utils.cmake)
- [src/core/algorithm/hnsw_rabitq/CMakeLists.txt](src/core/algorithm/hnsw_rabitq/CMakeLists.txt)
- [tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc](tests/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer_test.cc)
- [tests/core/algorithm/hnsw_rabitq/rabitq_dispatch_test.cc](tests/core/algorithm/hnsw_rabitq/rabitq_dispatch_test.cc)
- [thirdparty/CRoaring/CMakeLists.txt](thirdparty/CRoaring/CMakeLists.txt)
- [thirdparty/CRoaring/CRoaring-2.0.4/LICENSE](thirdparty/CRoaring/CRoaring-2.0.4/LICENSE)
- [thirdparty/CRoaring/CRoaring-2.0.4/include/roaring/roaring.h](thirdparty/CRoaring/CRoaring-2.0.4/include/roaring/roaring.h)
- [thirdparty/CRoaring/CRoaring-2.0.4/roaring.c](thirdparty/CRoaring/CRoaring-2.0.4/roaring.c)
- [thirdparty/CRoaring/CRoaring-2.0.4/roaring.h](thirdparty/CRoaring/CRoaring-2.0.4/roaring.h)
- [thirdparty/CRoaring/CRoaring-2.0.4/roaring.hh](thirdparty/CRoaring/CRoaring-2.0.4/roaring.hh)
- [thirdparty/CRoaring/CRoaring-2.0.4/roaring64map.hh](thirdparty/CRoaring/CRoaring-2.0.4/roaring64map.hh)
- [thirdparty/RaBitQ-Library/CMakeLists.txt](thirdparty/RaBitQ-Library/CMakeLists.txt)
- [thirdparty/RaBitQ-Library/rabitq.defer_simd_errors.patch](thirdparty/RaBitQ-Library/rabitq.defer_simd_errors.patch)
- [thirdparty/antlr/CMakeLists.txt](thirdparty/antlr/CMakeLists.txt)
- [thirdparty/antlr/antlr4.windows.patch](thirdparty/antlr/antlr4.windows.patch)
- [thirdparty/arrow/CMakeLists.txt](thirdparty/arrow/CMakeLists.txt)
- [thirdparty/arrow/arrow.patch](thirdparty/arrow/arrow.patch)
- [thirdparty/gflags/CMakeLists.txt](thirdparty/gflags/CMakeLists.txt)
- [thirdparty/glog/CMakeLists.txt](thirdparty/glog/CMakeLists.txt)
- [thirdparty/googletest/CMakeLists.txt](thirdparty/googletest/CMakeLists.txt)
- [thirdparty/googletest/googletest.windows.patch](thirdparty/googletest/googletest.windows.patch)
- [thirdparty/lz4/CMakeLists.txt](thirdparty/lz4/CMakeLists.txt)
- [thirdparty/magic_enum/CMakeLists.txt](thirdparty/magic_enum/CMakeLists.txt)
- [thirdparty/rocksdb/CMakeLists.txt](thirdparty/rocksdb/CMakeLists.txt)
- [thirdparty/rocksdb/rocksdb.windows.patch](thirdparty/rocksdb/rocksdb.windows.patch)
- [thirdparty/snowball/CMakeLists.txt](thirdparty/snowball/CMakeLists.txt)
- [thirdparty/snowball/snowball_codegen.cmake](thirdparty/snowball/snowball_codegen.cmake)

</details>



This section documents the management and integration of third-party dependencies in the `zvec` codebase, located primarily under the `thirdparty/` directory. It covers the selection, submodule pinning, automated patching via `cmake/utils.cmake`, and build strategies for open-source libraries critical to `zvec`'s functionality, including Apache Arrow, RocksDB, ANTLR4, lz4, CRoaring, FastPFOR, Snowball codegen, cppjieba, utf8proc, yaml-cpp, googletest, glog, gflags, magic_enum, and the RaBitQ-Library.

---

## 1. Submodule Structure and Version Pinning

The `zvec` project uses Git submodules defined in `.gitmodules` to pin third-party libraries to specific versions or upstream commits [.gitmodules:1-59](). This guarantees build reproducibility and tracks upstream revisions deliberately.

| Submodule Path | Version/Tag | Description / Role |
| --- | --- | --- |
| `thirdparty/arrow/apache-arrow-21.0.0` | `v21.0.0` [.gitmodules:19-22]() | Columnar memory format and Acero execution engine |
| `thirdparty/rocksdb/rocksdb-8.1.1` | `v8.1.1` [.gitmodules:12-15]() | Persistent storage for WAL, scalar data, and metadata |
| `thirdparty/antlr/antlr4` | `master` tag [.gitmodules:30-33]() | SQL parser runtime |
| `thirdparty/lz4/lz4-1.9.4` | `v1.9.4` [.gitmodules:27-29]() | Fast compression for RocksDB blocks |
| `thirdparty/CRoaring` | Stable [.gitmodules:1]() | Roaring bitmap implementation for filtering |
| `thirdparty/FastPFOR/FastPFOR-0.4.0` | `v0.4.0` [.gitmodules:48-50]() | Integer compression for posting lists |
| `thirdparty/snowball/snowball-3.1.1` | `v3.1.1` [.gitmodules:57-59]() | Stemming algorithms for full-text search |
| `thirdparty/cppjieba/cppjieba-5.6.7` | `v5.6.7` [.gitmodules:45-47]() | Chinese word segmentation |
| `thirdparty/utf8proc/utf8proc-2.11.3` | `v2.11.3` [.gitmodules:54-56]() | UTF-8 string processing and normalization |
| `thirdparty/yaml-cpp/yaml-cpp-0.6.3` | `v0.6.3` [.gitmodules:16-18]() | YAML configuration parsing |
| `thirdparty/googletest/googletest-1.10.0` | `v1.10.0` [.gitmodules:1-4]() | Unit testing framework |
| `thirdparty/glog/glog-0.5.0` | `v0.5.0` [.gitmodules:23-26]() | Logging framework |
| `thirdparty/gflags/gflags-2.2.2` | `v2.2.2` [.gitmodules:9-11]() | Command-line flag parsing |
| `thirdparty/magic_enum/magic_enum-0.9.7` | `v0.9.7` [.gitmodules:34-37]() | Header-only C++ enum reflection |
| `thirdparty/RaBitQ-Library/RaBitQ-Library-0.1` | `v0.1` [.gitmodules:38-41]() | Vector quantization backend for HNSW-RaBitQ |

Sources: [.gitmodules:1-59]()

---

## 2. Patch Management and Automation

Because upstream third-party repositories frequently lack native adjustments for specialized cross-compilation targets (such as Android, iOS, MSVC, musl libc, or RISC-V), `zvec` uses an idempotent patch application function `apply_patch_once()` defined in `cmake/utils.cmake` [cmake/utils.cmake:20-65]().

```cmake
function(apply_patch_once patch_name target_dir patch_file)
    set(mark_file "${target_dir}/.${patch_name}_patched")
    if(EXISTS "${mark_file}")
        # Verifies if the patch is still present
        ...
    endif()
    execute_process(
        COMMAND git apply ${ARGN} --ignore-space-change --ignore-whitespace "${patch_file}"
        WORKING_DIRECTORY "${target_dir}"
        RESULT_VARIABLE patch_result
    )
    if(NOT patch_result EQUAL 0)
        message(FATAL_ERROR "Failed to apply patch...")
    else()
        file(WRITE "${mark_file}" "patched")
    endif()
endfunction()
```
[cmake/utils.cmake:20-65]()

This function checks for a hidden `.patch_name_patched` marker file and runs a git reverse-check to verify that tracked files have not overwritten the applied patch during a submodule update [cmake/utils.cmake:20-43]().

Sources: `cmake/utils.cmake:20-65]()`

---

## 3. Core Storage and Analytics Dependencies

### Apache Arrow
Apache Arrow (`apache-arrow-21.0.0`) is integrated via `ExternalProject_Add` [thirdparty/arrow/CMakeLists.txt:1-105](). It supplies the columnar memory layout, compute kernels, and Acero execution engine used by the SQL query planner.
- **Patches & Trimming:** Applies platform patches for Android, iOS, Windows, and Alpine Linux (`arrow.patch`, `arrow.alpinelinux.patch`), alongside `arrow.slim_compute.patch` which trims unused compute kernels to reduce binary size by ~14MB [thirdparty/arrow/CMakeLists.txt:3-28]().
- **Build Configuration:** Enforces static linkage (`DARROW_BUILD_SHARED=OFF`) and propagation of compiler launchers (`ccache`/`sccache`) [thirdparty/arrow/CMakeLists.txt:77-102]().

### RocksDB
RocksDB (`rocksdb-8.1.1`) provides the underlying key-value store for metadata, scalar columns, write-ahead logs (`WAL`), and inverted indices [thirdparty/rocksdb/CMakeLists.txt:1-98]().
- **Build Options:** Built with disabled tests, benchmarks, and tools (`WITH_TESTS OFF`, `WITH_TOOLS OFF`) and LZ4 compression enabled (`WITH_LZ4 ON`) [thirdparty/rocksdb/CMakeLists.txt:38-43]().
- **Optimization:** Overrides default size optimization flags to `-O3` / `/O2` on hot search paths [thirdparty/rocksdb/CMakeLists.txt:75-86]().

### lz4
lz4 (`lz4-1.9.4`) supplies fast block compression for RocksDB and data segments [thirdparty/lz4/CMakeLists.txt:1-154](). It is integrated via `ExternalProject_Add` with custom target triplets for cross-compilation (`ANDROID`, `IOS`) [thirdparty/lz4/CMakeLists.txt:15-85]() and static library exports [thirdparty/lz4/CMakeLists.txt:140-146]().

Sources: `thirdparty/arrow/CMakeLists.txt:1-128](), `thirdparty/rocksdb/CMakeLists.txt:1-99](), `thirdparty/lz4/CMakeLists.txt:1-155]()`

---

## 4. Indexing, Quantization, and Compression Helpers

### RaBitQ-Library
The RaBitQ library (`RaBitQ-Library-0.1`) is integrated as an interface and runtime static library (`rabitqlib_runtime`) [thirdparty/RaBitQ-Library/CMakeLists.txt:1-76]().
- **SIMD Dispatch:** Compiles specialized AVX2 and AVX512 translation units with explicit compiler options (`-mavx2`, `-mavx512f`, `-mfma`) [thirdparty/RaBitQ-Library/CMakeLists.txt:28-73]().
- **Patches:** Applies `rabitq_lut_reuse.patch` and `rabitq.defer_simd_errors.patch` via `apply_patch_once()` [thirdparty/RaBitQ-Library/CMakeLists.txt:9-22]().

### FastPFOR
FastPFOR (`FastPFOR-0.4.0`) is used for integer compression of posting lists. On non-x86 architectures (such as ARM or RISC-V), it integrates with SIMDe to emulate SSE instructions.

Sources: `thirdparty/RaBitQ-Library/CMakeLists.txt:1-77]()`

---

## 5. Text Processing and Parsing Subsystems

### ANTLR4
ANTLR4 parses SQL statements and full-text search query expressions. Its C++ runtime is built as `antlr4_static` (aliased to `antlr4`) with warning suppressions for Clang and GCC [thirdparty/antlr/CMakeLists.txt:1-37]().

### Snowball Stemmer
Snowball (`snowball-3.1.1`) handles word stemming for full-text search tokenization. 
- **Codegen Pipeline:** Uses a custom CMake script (`thirdparty/snowball/snowball_codegen.cmake`) translating `modules.txt` rules into UTF-8 C stemmer sources [thirdparty/snowball/snowball_codegen.cmake:1-189](). During cross-compilation, a native `snowball_compiler` is built using `SNOWBALL_HOST_CC` before generating target files [thirdparty/snowball/CMakeLists.txt:12-45]().

### cppjieba & utf8proc
`cppjieba` (backed by `limonp`) handles Chinese tokenization, while `utf8proc` performs Unicode normalization across text columns.

Sources: `thirdparty/antlr/CMakeLists.txt:1-38](), `thirdparty/snowball/CMakeLists.txt:1-101](), `thirdparty/snowball/snowball_codegen.cmake:1-189]()`

---

## 6. Testing, Logging, and Utilities

- **googletest:** Provides the unit test harness (`gtest`, `gmock`), configured to match project CRT settings on MSVC [thirdparty/googletest/CMakeLists.txt:1-48]().
- **glog & gflags:** Manage system logging and command-line parsing.
- **yaml-cpp:** Parses configuration files for offline builders and tools.
- **magic_enum:** Offers header-only enum reflection for runtime typing and conversions.

Sources: `thirdparty/googletest/CMakeLists.txt:1-49]()`

---

## 7. Architecture and Build Mappings

### Diagram: Natural Language to Code Entity Mapping (Build & Patch System)
```mermaid
graph TD
    Submodules["GitSubmodules"] -->|"Triggered in CMake"| UtilsCMake["cmake/utils.cmake"]
    UtilsCMake -->|"Calls apply_patch_once()"| PatchFiles["PatchFiles"]
    
    PatchFiles -->|"arrow.patch"| ArrowProj["ExternalProject: ARROW.BUILD"]
    PatchFiles -->|"rocksdb.windows.patch"| RocksDBProj["Target: rocksdb"]
    PatchFiles -->|"rabitq_lut_reuse.patch"| RabitQProj["Target: rabitqlib_runtime"]
    
    ArrowProj -->|"Produces"| ArrowLib["libarrow.a / libarrow_acero.a"]
    RocksDBProj -->|"Produces"| RocksDBLib["librocksdb.a"]
    RabitQProj -->|"Produces"| RabitQLib["librabitqlib_runtime.a"]

    subgraph CodeEntitySpace
        UtilsCMake
        ArrowProj
        RocksDBProj
        RabitQProj
        ArrowLib
        RocksDBLib
        RabitQLib
    end
```
Sources: `cmake/utils.cmake:20-65](), `thirdparty/arrow/CMakeLists.txt:97-110](), `thirdparty/rocksdb/CMakeLists.txt:87-87](), `thirdparty/RaBitQ-Library/CMakeLists.txt:48-53]()

### Diagram: Snowball Codegen and RaBitQ Dispatch Architecture
```mermaid
graph TD
    ModulesTxt["modules.txt"] -->|"Parsed by"| CodegenScript["snowball_generate_utf8()"]
    CodegenScript -->|"Invokes"| HostCompiler["snowball_compiler"]
    HostCompiler -->|"Generates"| StemmerC["stem_UTF_8_*.c"]
    StemmerC -->|"Compiled into"| SnowballLib["Static Library: snowball"]

    CPUFeatures["cpu_features.cpp"] -->|"Runtime check"| DispatchCPP["dispatch.cpp"]
    DispatchCPP -->|"Dispatches"| AVX2Src["pack_excode_avx2.cpp"]
    DispatchCPP -->|"Dispatches"| AVX512Src["pack_excode_avx512.cpp"]
    
    AVX2Src -->|"Linked to"| RabitQRun["Target: rabitqlib_runtime"]
    AVX512Src -->|"Linked to"| RabitQRun

    subgraph CodeEntitySpace
        CodegenScript
        HostCompiler
        StemmerC
        SnowballLib
        DispatchCPP
        AVX2Src
        AVX512Src
        RabitQRun
    end
```
Sources: `thirdparty/snowball/snowball_codegen.cmake:51-85](), `thirdparty/snowball/CMakeLists.txt:31-67](), `thirdparty/RaBitQ-Library/CMakeLists.txt:24-53]()

---

# Page: Python Packaging and Wheel Distribution

# Python Packaging and Wheel Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/cmake/sdk-smoke/smoke.cc](.github/cmake/sdk-smoke/smoke.cc)
- [.github/scripts/macos_x64_python_smoke.py](.github/scripts/macos_x64_python_smoke.py)
- [.github/workflows/09-musllinux-build.yml](.github/workflows/09-musllinux-build.yml)
- [.github/workflows/_build_macos_x64_sdk.yml](.github/workflows/_build_macos_x64_sdk.yml)
- [.github/workflows/_build_prebuilt.yml](.github/workflows/_build_prebuilt.yml)
- [.github/workflows/_build_wheel_job.yml](.github/workflows/_build_wheel_job.yml)
- [.github/workflows/build_test_wheel.yml](.github/workflows/build_test_wheel.yml)
- [.github/workflows/build_wheel.yml](.github/workflows/build_wheel.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pyproject.toml](pyproject.toml)
- [src/ailego/logger/logger.cc](src/ailego/logger/logger.cc)
- [src/binding/python/CMakeLists.txt](src/binding/python/CMakeLists.txt)
- [src/core/algorithm/diskann/diskann_builder_entity.cc](src/core/algorithm/diskann/diskann_builder_entity.cc)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_entity.h](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_entity.h)
- [tools/core/README.md](tools/core/README.md)

</details>



This page documents the zvec Python packaging and wheel distribution pipeline. It leverages the modern Python PEP 517 build backend `scikit-build-core` combined with `cibuildwheel` to automate multi-platform wheel builds. The backend is implemented in C++ with Pybind11 bindings (`_zvec`), distributed as platform-specific wheels compatible with Python 3.10 through 3.14 on Linux (manylinux and musllinux), macOS, and Windows.

---

## Packaging Infrastructure Overview

zvec uses `scikit-build-core` as its build backend [pyproject.toml:86-94](), enabling tight integration of C++ compilation through CMake with standard Python packaging tools like `pip` and `python -m build`. The Python package metadata, build requirements, and platform-specific build configurations are centrally declared in `pyproject.toml` [pyproject.toml:4-140]().

The `cibuildwheel` tool orchestrates multi-architecture wheel builds in containers (Linux) and native runners (macOS/Windows), producing `manylinux_2_28` and `musllinux_1_2` wheels for Linux architectures and native wheels for macOS ARM64/x86_64 and Windows AMD64 [pyproject.toml:171-204]().

`setuptools_scm` is used to dynamically extract version information from Git tags during build and runtime, enabling versioning consistent with the source control state [pyproject.toml:90](), [pyproject.toml:137-140]().

Pybind11 facilitates binding generation for the core C++ database backend (`_zvec`), exposing a Pythonic interface in the `python/zvec` package [pyproject.toml:117](), [src/binding/python/CMakeLists.txt:32]().

| Component | Role | Reference |
|---|---|---|
| **scikit-build-core** | PEP 517 backend integrating CMake with Python packaging workflows | [pyproject.toml:86-94]() |
| **cibuildwheel** | Multi-platform wheel builder using docker and native tools for cross-arch and OS builds | [pyproject.toml:171-181]() |
| **setuptools_scm** | Dynamic versioning from git tags | [pyproject.toml:90](), [pyproject.toml:137-140]() |
| **pybind11** | Generates C++ bindings for Python | [pyproject.toml:89](), [src/binding/python/CMakeLists.txt:19]() |

### Wheel Build and Distribution Pipeline

```mermaid
graph TD
    subgraph Source ["Source Space"]
        Src["C++ Source Code (src/)"]
        PyWrap["Python Package (python/zvec)"]
        PyProj["Build Config (pyproject.toml)"]
        CMake["CMake Build Script (CMakeLists.txt)"]
    end

    subgraph BuildBackend ["Build Backend: scikit-build-core"]
        Config["Configure Build (cmake.build-type=Release)"]
        Compile["Compile Native Code (Ninja)"]
        Bindings["Generate Pybind11 Module (_zvec)"]
    end

    subgraph Distribution ["Distribution Targets"]
        Linux["manylinux_2_28 Image"]
        MuslLinux["musllinux_1_2 Image"]
        Mac["macOS ARM64 & x86_64"]
        Win["Windows AMD64"]
        Wheel["Python Wheel (.whl)"]
    end

    Src --> Config
    PyWrap --> Config
    PyProj --> Config
    CMake --> Config
    Config --> Compile
    Compile --> Bindings
    Bindings --> Wheel

    Linux --> Wheel
    MuslLinux --> Wheel
    Mac --> Wheel
    Win --> Wheel
```
Sources: [pyproject.toml:4-128](), [pyproject.toml:171-209]()

---

## Build Configuration (`pyproject.toml`)

The `pyproject.toml` file defines all metadata, build system requirements, platform settings, and test dependencies [pyproject.toml:4-204]().

### Key Build Settings

- **Build backend:** Uses `scikit-build-core` version ≥ 0.11 with `cmake` (≥ 3.26, <4.0) and `ninja` (≥ 1.11) to perform compiled builds of the C++ backend and Python bindings [pyproject.toml:87-93]().
- **Build type:** `Release` by default, with symbol stripping enabled (`install.strip = true`) to minimize wheel size [pyproject.toml:104-105]().
- **Component installation:** Only artifacts tagged for the `"python"` component are installed into the wheel, excluding the full C++ SDK libraries and headers [pyproject.toml:107-110]().
- **Platform support:** Wheels are built for Linux (`manylinux_2_28` and `musllinux_1_2` images), macOS (ARM64 and x86_64 universal tags expanded), and Windows (AMD64) [pyproject.toml:116](), [pyproject.toml:184-204]().

```toml
[tool.scikit-build]
cmake.build-type = "Release"
install.strip = true
install.components = ["python"]
wheel.expand-macos-universal-tags = true
wheel.packages = ["python/zvec"]

[tool.cibuildwheel]
build = ["cp310-*", "cp311-*", "cp312-*", "cp313-*", "cp314-*"]
test-command = "cd {project} && pytest python/tests -v --tb=short"
build-frontend = "build"
test-requires = ["pytest", "pytest-xdist", "numpy"]

[tool.cibuildwheel.linux]
archs = ["auto"]
manylinux-x86_64-image = "manylinux_2_28"
manylinux-aarch64-image = "manylinux_2_28"
musllinux-x86_64-image = "quay.io/pypa/musllinux_1_2_x86_64:2026.03.01-1"
musllinux-aarch64-image = "quay.io/pypa/musllinux_1_2_aarch64:2026.03.01-1"
skip = ["*-manylinux_i686"]

[tool.cibuildwheel.macos]
archs = ["auto"]
environment = { MACOSX_DEPLOYMENT_TARGET = "11.0" }

[tool.cibuildwheel.windows]
archs = ["auto64"]
```

### Versioning Details

- Dynamic versioning is handled by `setuptools_scm`: [pyproject.toml:137-140]()
  - Uses `guess-next-dev` version scheme for development tags [pyproject.toml:139]().
  - Disables local version tags (`no-local-version`) [pyproject.toml:138]().
  - Has a fallback version of `0.0.0` if Git metadata is unavailable [pyproject.toml:140]().

This ensures the wheel version matches the current git tag or commit state.

Sources: [pyproject.toml:86-140](), [pyproject.toml:171-204]()

---

## Continuous Integration and `cibuildwheel` Pipeline

zvec uses GitHub Actions workflows (`build_wheel.yml`, `_build_wheel_job.yml`) to automate the building, testing, and publishing of Python wheels across supported platforms [.github/workflows/build_wheel.yml:1-47](), [.github/workflows/_build_wheel_job.yml:1-173]().

### Build and Test Workflow

- Environment is prepared by installing `cibuildwheel==3.4.0`, build tools (`cmake`, `ninja`), and dependencies (`pybind11`), with caching enabled to accelerate builds [.github/workflows/_build_wheel_job.yml:49-53]().
- `python -m cibuildwheel` is invoked to build wheels targeting each declared Python version and platform [.github/workflows/_build_wheel_job.yml:67-71]().
- Wheels are automatically tested by running `pytest` on the full Python test suite inside the built environment [pyproject.toml:180-181](). For macOS x86_64, a focused smoke test `macos_x64_python_smoke.py` is executed to validate the installation [.github/workflows/_build_wheel_job.yml:59-65]().
- Wheels are uploaded to PyPI or TestPyPI repositories using `twine`, skipping already existing versions [.github/workflows/_build_wheel_job.yml:121-128]().

### Detailed Pipeline Flow

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions Workflow"
    participant CBW as "cibuildwheel Engine"
    participant PyPI as "PyPI / TestPyPI Registry"
    participant VEnv as "Isolated VirtualEnv"

    GHA->>CBW: "Invoke python -m cibuildwheel"
    CBW->>CBW: "Compile C++ extensions in Release mode"
    CBW->>CBW: "Run pytest test suite"
    CBW-->>GHA: "Produce wheel artifacts (.whl)"

    GHA->>PyPI: "Upload via twine upload"
    loop Poll for Wheel Availability
        GHA->>PyPI: "pip install --dry-run zvec==version"
        PyPI-->>GHA: "Installation status"
    end

    GHA->>VEnv: "Create clean virtualenv"
    VEnv->>VEnv: "Install zvec wheel from index"
    VEnv->>VEnv: "Execute smoke test import zvec"
```
This ensures built wheels are published, available, and importable before marking a release step complete [.github/workflows/_build_wheel_job.yml:130-173]().

Sources: [.github/workflows/build_wheel.yml:1-47](), [.github/workflows/build_test_wheel.yml:1-51](), [.github/workflows/_build_wheel_job.yml:1-173](), [pyproject.toml:171-181]()

---

## Symbol Visibility and Shared Library Composition

zvec’s Python extension module (`_zvec`) is built as a combined shared library embedding several internal static C++ libraries (such as `core_knn_flat_static`, `core_knn_hnsw_static`, `zvec_turbo`, and `zvec`) [src/binding/python/CMakeLists.txt:32-132]().

### Symbols Exported

To strictly control export surface and reduce ABI pollution:

- On Linux platforms, a linker version script (`exports.map`) defines public symbols via `--version-script` [src/binding/python/CMakeLists.txt:38-40](), [src/binding/python/CMakeLists.txt:68-70]().
- On macOS, an exported symbols list file (`exports.mac`) is passed via `-Wl,-exported_symbols_list` [src/binding/python/CMakeLists.txt:41-43](), [src/binding/python/CMakeLists.txt:105-107]().
- On musl Linux, `_zvec` statically links `libstdc++` and `libgcc` to avoid `patchelf` issues [src/binding/python/CMakeLists.txt:73-80]().

This mechanism hides internal implementation symbols and keeps the shared object minimal.

```mermaid
graph LR
    subgraph StaticLibs ["Internal Static Libraries"]
        hnsw["core_knn_hnsw_static"]
        flat["core_knn_flat_static"]
        turbo["zvec_turbo"]
        zdb["zvec (db static)"]
    end

    subgraph ExportScripts ["Export Control Files"]
        map["exports.map (Linux Linker Script)"]
        mac["exports.mac (macOS Symbol List)"]
    end

    subgraph TargetModule ["Pybind11 Extension"]
        zvec_so["_zvec.so Module"]
    end

    hnsw --> zvec_so
    flat --> zvec_so
    turbo --> zvec_so
    zdb --> zvec_so
    map -.-> zvec_so
    mac -.-> zvec_so
```
Sources: [src/binding/python/CMakeLists.txt:21-133]()

---

## Platform Compatibility and Docker Environment

### Linux Wheels

- Linux wheels use `manylinux_2_28` images for `x86_64` and `aarch64` architectures to ensure widespread glibc 2.28+ compatibility [pyproject.toml:187-188]().
- Musllinux wheels for Alpine-based distributions are built using `musllinux_1_2` images (`quay.io/pypa/musllinux_1_2_x86_64:2026.03.01-1`) [pyproject.toml:189-190]().

### macOS Wheels

- Builds for macOS support both ARM64 and x86_64 architectures [pyproject.toml:198]().
- Deployment target is set to macOS 11.0 (`MACOSX_DEPLOYMENT_TARGET = "11.0"`) [pyproject.toml:201]().
- Universal wheel tags are expanded via `wheel.expand-macos-universal-tags = true` [pyproject.toml:116]().

### Windows Wheels

- Windows wheels are built for 64-bit AMD64 with MSVC toolchain on GitHub runners [pyproject.toml:204]().
- Ninja generator is utilized for parallel compilation [pyproject.toml:93]().

### Platform Matrix for Wheels

| Platform | Architectures | Build Environment | Runner / Container |
|---|---|---|---|
| Linux | x86_64, aarch64 | `manylinux_2_28` / `musllinux_1_2` Docker images | Ubuntu runners with container [pyproject.toml:187-190]() |
| macOS | ARM64, x86_64 | Native macOS build with CMake / Ninja | macOS GitHub runners [pyproject.toml:198-201]() |
| Windows | AMD64 | Native MSVC + Ninja + Python | Windows GitHub runners [pyproject.toml:204]() |

Sources: [pyproject.toml:184-205](), [.github/workflows/build_wheel.yml:1-47]()

---

## Prebuilt SDK Releases and Smoke Testing

In addition to Python wheels, zvec provides prebuilt C++ SDK archives (`.tar.gz` and `.zip`) for integration into standalone C++ applications via the `_build_prebuilt.yml` and `release.yml` workflows [.github/workflows/_build_prebuilt.yml:1-182](), [.github/workflows/release.yml:1-144]().

The build process for these SDKs explicitly disables Python bindings (`-DBUILD_PYTHON_BINDINGS=OFF`) and enables C bindings (`-DBUILD_C_BINDINGS=ON`), along with shared library builds for `zvec`, `zvec_core`, and `zvec_ailego` [.github/workflows/_build_prebuilt.yml:165-170]().

A C++ smoke test (`smoke.cc`) is compiled and run against the staged SDK (`-DZVEC_SDK_DIR`) to verify correct database creation, document insertion, dense/sparse vector queries, and read-only reopening [.github/cmake/sdk-smoke/smoke.cc:22-132]().

```mermaid
graph TD
    subgraph SDKWorkflow ["Prebuilt SDK Pipeline (_build_prebuilt.yml)"]
        Chk["Checkout Code"] --> Dep["Setup Python & Build Dependencies"]
        Dep --> CMakeConfig["Configure CMake (-DBUILD_C_BINDINGS=ON)"]
        CMakeConfig --> BuildInstall["Build and Install SDK Targets"]
        BuildInstall --> Stage["Stage Package Contents"]
        Stage --> Smoke["Run Smoke Test (smoke.cc)"]
        Smoke --> Archive["Package into .tar.gz / .zip"]
        Archive --> Upload["Upload Artifacts"]
    end

    subgraph ReleaseWorkflow ["Release Publishing (release.yml)"]
        Download["Download Prebuilt Artifacts"] --> Verify["Verify Binary Metadata & Version Tags"]
        Verify --> Release["Create GitHub Release with Assets"]
    end

    Upload --> Download
```
Sources: [.github/workflows/_build_prebuilt.yml:1-182](), [.github/workflows/release.yml:1-144](), [.github/cmake/sdk-smoke/smoke.cc:1-132]()

---

# References

- [pyproject.toml:4-204]()
- [.github/workflows/build_wheel.yml:1-47]()
- [.github/workflows/build_test_wheel.yml:1-51]()
- [.github/workflows/_build_wheel_job.yml:1-173]()
- [.github/workflows/_build_prebuilt.yml:1-182]()
- [.github/workflows/_build_macos_x64_sdk.yml:1-145]()
- [.github/workflows/release.yml:1-144]()
- [.github/cmake/sdk-smoke/smoke.cc:1-132]()
- [.github/scripts/macos_x64_python_smoke.py:1-116]()
- [src/binding/python/CMakeLists.txt:1-135]()

---

# Page: CI Pipelines and Code Quality

# CI Pipelines and Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/auto-assign-config.yml](.github/auto-assign-config.yml)
- [.github/cmake/subproject-integration/CMakeLists.txt](.github/cmake/subproject-integration/CMakeLists.txt)
- [.github/workflows/01-ci-pipeline.yml](.github/workflows/01-ci-pipeline.yml)
- [.github/workflows/02-lint-check.yml](.github/workflows/02-lint-check.yml)
- [.github/workflows/03-macos-linux-build.yml](.github/workflows/03-macos-linux-build.yml)
- [.github/workflows/04-android-build.yml](.github/workflows/04-android-build.yml)
- [.github/workflows/05-windows-build.yml](.github/workflows/05-windows-build.yml)
- [.github/workflows/06-ios-build.yml](.github/workflows/06-ios-build.yml)
- [.github/workflows/07-linux-riscv-build.yml](.github/workflows/07-linux-riscv-build.yml)
- [.github/workflows/08-cmake-subproject-integration.yml](.github/workflows/08-cmake-subproject-integration.yml)
- [.github/workflows/auto-assign.yml](.github/workflows/auto-assign.yml)
- [.github/workflows/build_wheel_on_windows.yml](.github/workflows/build_wheel_on_windows.yml)
- [.github/workflows/clang_tidy.yml](.github/workflows/clang_tidy.yml)
- [.github/workflows/community-pr-handler.yml](.github/workflows/community-pr-handler.yml)
- [.github/workflows/issue-auto-assign.yml](.github/workflows/issue-auto-assign.yml)
- [.github/workflows/nightly_coverage.yml](.github/workflows/nightly_coverage.yml)
- [scripts/build_android.sh](scripts/build_android.sh)
- [scripts/build_ios.sh](scripts/build_ios.sh)
- [src/ailego/math/inner_product_matrix_fp16_avx.cc](src/ailego/math/inner_product_matrix_fp16_avx.cc)
- [src/ailego/math/inner_product_matrix_fp16_avx512fp16.cc](src/ailego/math/inner_product_matrix_fp16_avx512fp16.cc)
- [src/ailego/math/inner_product_matrix_fp32_sse.cc](src/ailego/math/inner_product_matrix_fp32_sse.cc)
- [src/ailego/math/mips_euclidean_distance_matrix_fp32_sse.cc](src/ailego/math/mips_euclidean_distance_matrix_fp32_sse.cc)
- [src/core/algorithm/cluster/kmeans_cluster.cc](src/core/algorithm/cluster/kmeans_cluster.cc)
- [src/core/algorithm/cluster/stratified_cluster.cc](src/core/algorithm/cluster/stratified_cluster.cc)
- [src/core/algorithm/ivf/ivf_builder.cc](src/core/algorithm/ivf/ivf_builder.cc)
- [src/core/algorithm/ivf/ivf_centroid_index.cc](src/core/algorithm/ivf/ivf_centroid_index.cc)
- [tests/ailego/container/cube_test.cc](tests/ailego/container/cube_test.cc)
- [thirdparty/FastPFOR/CMakeLists.txt](thirdparty/FastPFOR/CMakeLists.txt)
- [thirdparty/FastPFOR/fastpfor.riscv.patch](thirdparty/FastPFOR/fastpfor.riscv.patch)

</details>



This page documents the Continuous Integration (CI) infrastructure and automated testing pipelines for the `zvec` codebase. The CI system is implemented using GitHub Actions workflows to ensure code quality, cross-platform compatibility (Linux, macOS, Android, iOS, Windows, and RISC-V), and stable performance through automated linting, unit testing, coverage reporting, and benchmarking.

The workflows cover building and testing on various platforms, static code analysis, linting, coverage measurement, and PR management automation, fostering a robust development and release process.

---

## 7.4.1 Main CI Pipeline Overview

The core CI pipeline is defined in [.github/workflows/01-ci-pipeline.yml:1-32](). It triggers on:

- Pushes to `main` branch
- Merge groups
- Pull requests targeting `main`

with explicit path ignores for documentation and GitHub workflow config files to avoid unnecessary runs. The pipeline employs the `concurrency` mechanism to cancel any in-progress runs on the same refs when a new commit is pushed, optimizing resource usage.

### Execution Stages:

1. **Lint Checks (`lint` job)**  
   Runs the linting pipeline defined in [.github/workflows/02-lint-check.yml]() (referenced by [.github/workflows/01-ci-pipeline.yml:44-45]()). This includes Python code linters (e.g., ruff) and C++ code style checks (e.g., clang-format), providing fast feedback on style violations and simple errors.

2. **Static Analysis (`clang-tidy` job)**  
   Runs a specialized workflow [.github/workflows/clang_tidy.yml:1-12]() (referenced by [.github/workflows/01-ci-pipeline.yml:52-53]()) that executes `clang-tidy` on changed C/C++ files. This step performs deep static analysis but only on modified files to save time.

3. **Parallel Build and Test Matrix (`build-and-test-*` jobs)**  
   On successful lint and static analysis, multiple build-and-test jobs run in parallel targeting different platforms, OS versions, architectures, and compilers:

   - macOS ARM64 (macos-15 and macos-26) (referenced by [.github/workflows/01-ci-pipeline.yml:55-72]())
   - macOS x64 (referenced by [.github/workflows/01-ci-pipeline.yml:73-81]())
   - macOS x64 Wheel Build (referenced by [.github/workflows/01-ci-pipeline.yml:82-91]())
   - Linux ARM64 (Ubuntu 24.04 ARM) (referenced by [.github/workflows/01-ci-pipeline.yml:92-100]())
   - Linux x64 (Ubuntu 24.04) with GCC and Clang compilers (referenced by [.github/workflows/01-ci-pipeline.yml:101-118]())
   - Android cross-build (referenced by [.github/workflows/01-ci-pipeline.yml:119-124]())
   - iOS cross-build (referenced by [.github/workflows/01-ci-pipeline.yml:131-135]())
   - Windows build (referenced by [.github/workflows/01-ci-pipeline.yml:125-130]())
   - musllinux build (musl C library environment) (referenced by [.github/workflows/01-ci-pipeline.yml:137-141]())

This comprehensive platform matrix ensures code correctness and performance consistency across the major target environments.

```mermaid
flowchart TD
    WorkflowPush["01-ci-pipeline.yml"] -->|Triggers| MainPipeline["Main CI Pipeline"]
    MainPipeline --> LintJob["02-lint-check.yml"]
    LintJob --> TidyJob["clang_tidy.yml"]
    TidyJob --> MatrixJobs["Parallel Build & Test Jobs"]
    MatrixJobs --> MacArm["macos-15 / macos-26"]
    MatrixJobs --> LinuxX64["ubuntu-24.04"]
    MatrixJobs --> AndroidBuild["04-android-build.yml"]
    MatrixJobs --> IosBuild["06-ios-build.yml"]
    MatrixJobs --> WinBuild["05-windows-build.yml"]
```

Sources: [.github/workflows/01-ci-pipeline.yml:1-141](), [.github/workflows/02-lint-check.yml](), [.github/workflows/clang_tidy.yml:1-12]()

---

## 7.4.2 Linting and Pre-Commit Quality Gates

### Automated Linting (Lint Job)

The lint job is foundational in the pipeline, swiftly checking code style and simple errors with tools:

- **Ruff**: Fast Python linter covering style and logical errors
- **Clang-Format**: C++ source formatting enforcement
- Additional static scanners for secrets, licensing, and markdown quality checks

The lint workflow ([.github/workflows/02-lint-check.yml]()) is invoked early to block builds if style violations or simple errors appear. This ensures developers maintain consistent style and reduce trivial CI failures.

### Clang-Tidy Static Analysis

Static code analysis is managed in the workflow [.github/workflows/clang_tidy.yml:1-195](). It:

- Detects changed C/C++ files using `tj-actions/changed-files` in pull requests and pushes ([.github/workflows/clang_tidy.yml:21-37]())
- Filters these changed files against `compile_commands.json` (generated by CMake) to find only files part of the current build, avoiding unnecessary analysis ([.github/workflows/clang_tidy.yml:60-66](), [.github/workflows/clang_tidy.yml:68-113]())
- Sets up a build with compile commands exported and runs `clang-tidy` in parallel on filtered files ([.github/workflows/clang_tidy.yml:153-175]())
- Reports errors and warnings as workflow failures ([.github/workflows/clang_tidy.yml:177-188]())

This targeted static analysis improves code robustness without excessive CI duration.

```mermaid
graph TD
    ChangedFilesAction["tj-actions/changed-files"] --> FilterScript["Filter C/C++ Files (.c, .cc, .cpp, .h)"]
    CMakeExport["CMake Export Compile Commands"] --> CompileDB["build/compile_commands.json"]
    FilterScript --> PythonMatch["Python Filtering Script"]
    CompileDB --> PythonMatch
    PythonMatch --> ClangTidyExec["clang-tidy Parallel Execution"]
    ClangTidyExec --> SourceDir["src/ Core Source Code"]
```

Sources: [.github/workflows/clang_tidy.yml:1-195](), [.github/workflows/02-lint-check.yml]()

---

## 7.4.3 Community PR and Auto-Assign Automation

`zvec` employs automation to improve contributor experience and review assignment.

### Community PR Handler

The [.github/workflows/community-pr-handler.yml:1-148]() workflow runs on pull request events targeting `main`. It:

- Differentiates community contributors from maintainers based on the PR author's association (OWNER, MEMBER, COLLABORATOR are maintainers) ([.github/workflows/community-pr-handler.yml:21-47]())
- For community contributors:
  - Checks out the base branch and reads `.github/CODEOWNERS` ([.github/workflows/community-pr-handler.yml:50-55](), [.github/CODEOWNERS]())
  - Matches changed files against CODEOWNERS patterns ([.github/workflows/community-pr-handler.yml:98-117]())
  - Automatically assigns owners as reviewers/assignees to the PR ([.github/workflows/community-pr-handler.yml:128-138]())

This reduces manual triage and ensures proper expertise in PR review.

### Auto Assign PR Author

The [.github/workflows/auto-assign.yml:1-25]() workflow automatically assigns the PR author as an assignee when a pull request is opened, reopened, or marked ready for review. It uses the configuration from [.github/auto-assign-config.yml]().

### Issue Auto Assign

The [.github/workflows/issue-auto-assign.yml:1-99]() workflow automatically assigns issues based on labels or a preferred assignee specified in the issue body. It uses a mapping of labels (e.g., `bug`, `feature`) to specific maintainers ([.github/workflows/issue-auto-assign.yml:22-30]()).

Sources:
- [.github/workflows/community-pr-handler.yml:1-148]()
- [.github/workflows/auto-assign.yml:1-25]()
- [.github/workflows/issue-auto-assign.yml:1-99]()
- [.github/CODEOWNERS]()
- [.github/auto-assign-config.yml]()

---

## 7.4.4 Build and Test Workflow (macOS/Linux)

The general build and test procedure for macOS and Linux targets is centralized in [.github/workflows/03-macos-linux-build.yml:1-304]().

### Key Steps:

- **Checkout & Setup:**
  - Checks out source and submodules recursively ([.github/workflows/03-macos-linux-build.yml:38-41]())
  - Installs and configures `ccache` for faster repeated builds ([.github/workflows/03-macos-linux-build.yml:43-48]())
  - Sets up Python 3.10 environment (cached pip, installs required Python packages) ([.github/workflows/03-macos-linux-build.yml:49-55]())

- **Optional Compiler Setup:**
  - Installs Clang with `libomp-dev` on Linux (if Clang compiler is explicitly requested) ([.github/workflows/03-macos-linux-build.yml:56-61]())

- **Build:**
  - Detects number of CPU cores and exports as `NPROC` ([.github/workflows/03-macos-linux-build.yml:69-77]())
  - Installs Python packages including `pybind11`, `cmake`, `ninja`, `pytest`, `setuptools_scm`, `scikit-build-core` ([.github/workflows/03-macos-linux-build.yml:89-99]())
  - Performs `pip install .` with build flags:
    - Enables building tools (`BUILD_TOOLS=ON`) ([.github/workflows/03-macos-linux-build.yml:131]())
    - Warnings as errors (`ENABLE_WERROR=ON`) ([.github/workflows/03-macos-linux-build.yml:132]())
    - Ccache integration for compiler launcher ([.github/workflows/03-macos-linux-build.yml:133-134]())
  - Supports multiple architectures and OS parameters passed from matrix jobs ([.github/workflows/03-macos-linux-build.yml:31-36]())
  - Includes a check for CMake subproject integration using a dedicated `CMakeLists.txt` ([.github/workflows/03-macos-linux-build.yml:102-121](), [.github/cmake/subproject-integration/CMakeLists.txt]())

- **Test:**
  - Runs C++ unit tests (`unittest` target) ([.github/workflows/03-macos-linux-build.yml:138-144]())
  - Runs Python tests via `pytest` on `python/tests/` ([.github/workflows/03-macos-linux-build.yml:159-164]())
  - Builds and runs C++ and C language example binaries to verify runtime behavior ([.github/workflows/03-macos-linux-build.yml:192-206]())

| Task | Description | Reference |
| --- | --- | --- |
| Detect CPU Count | Set `NPROC` env variable for parallelism | [.github/workflows/03-macos-linux-build.yml:69-77]() |
| Conditional Clang Install | Install Clang & libomp for Linux | [.github/workflows/03-macos-linux-build.yml:56-61]() |
| Install Python Packages | Install build/test dependencies | [.github/workflows/03-macos-linux-build.yml:89-99]() |
| Check CMake Subproject | Verify `zvec` can be used as a subproject | [.github/workflows/03-macos-linux-build.yml:102-121]() |
| Build with CMake & Pip | Build zvec with tools, ccache enabled | [.github/workflows/03-macos-linux-build.yml:123-136]() |
| Run C++ Unit Tests | Build and run `unittest` target | [.github/workflows/03-macos-linux-build.yml:138-144]() |
| Run Python Tests | Run test suite via `pytest` | [.github/workflows/03-macos-linux-build.yml:159-164]() |
| Build and Run Examples | Compile and execute C++ and C samples | [.github/workflows/03-macos-linux-build.yml:192-206]() |

Sources: [.github/workflows/03-macos-linux-build.yml:1-215]()

---

## 7.4.5 Android Cross-Compilation and Testing

The Android cross-build pipeline is detailed in [.github/workflows/04-android-build.yml:1-185](). It supports cross-compiling the core `zvec` library and tests for Android (`x86_64` and `arm64-v8a` ABIs).

### Workflow Highlights:

- **Environment Setup:**
  - Installs build tools (`cmake`, `ninja`, `build-essential`, `python3`) ([.github/workflows/04-android-build.yml:37-43]())
  - Sets up Android SDK, NDK (version `26.1.10909125`), platform tools, and emulator components ([.github/workflows/04-android-build.yml:16-18](), [.github/workflows/04-android-build.yml:56-70]())
  - Configures KVM access for virtualization ([.github/workflows/04-android-build.yml:61-63]())

- **Build Step:**
  - Uses Android NDK toolchain via CMake option `-DCMAKE_TOOLCHAIN_FILE` for cross-compilation ([.github/workflows/04-android-build.yml:98-103]())
  - Builds targeted test suites including `diskann_mobile_compat_test` and `diskann_mobile_collection_test` ([.github/workflows/04-android-build.yml:121-131]())

```mermaid
graph TD
    AndroidCheckout["Checkout Source & Submodules"] --> AndroidSDKSetup["Install Android SDK, NDK, Tools"]
    AndroidSDKSetup --> AndroidCMake["Configure & Build via NDK Toolchain"]
    AndroidCMake --> AndroidDiskAnnTests["Build diskann_mobile_compat_test & diskann_mobile_collection_test"]
    AndroidDiskAnnTests --> AndroidAdbRun["Run Executables via adb on Emulator"]
```

Sources: [.github/workflows/04-android-build.yml:1-185]()

---

## 7.4.6 iOS Cross-Compilation and Testing

The iOS build pipeline is implemented in [.github/workflows/06-ios-build.yml:1-193](). It supports building for both iOS simulators and physical devices.

### Workflow Details:

- **Build Matrix:**  
  Includes `SIMULATORARM64` (simulator arm64) and `OS` (device arm64) builds on macOS runners ([.github/workflows/06-ios-build.yml:14-26]()).

- **Configuration:**  
  Cross-compiles with CMake options for iOS, SDK paths obtained via `xcrun`, deployment targets, and architecture flags ([.github/workflows/06-ios-build.yml:45-66]()).

- **Build and Test:**
  - Builds unittest `.app` bundles for testing ([.github/workflows/06-ios-build.yml:99-104]())
  - Builds public static C++ examples (`zvec_cpp_examples`) and verifies their presence ([.github/workflows/06-ios-build.yml:69-81]())
  - Builds required DiskAnn test targets (`diskann_mobile_compat_test`, `diskann_mobile_collection_test`) ([.github/workflows/06-ios-build.yml:83-97]())
  - On simulator targets, boots an available iOS simulator device via `xcrun simctl` and runs tests ([.github/workflows/06-ios-build.yml:105-193]()).

```mermaid
graph TD
    IosCheckout["Checkout & Submodules"] --> IosCMake["Configure CMake for iOS Target"]
    IosCMake --> IosAppBuild["Build zvec Library & Test .app Bundles"]
    IosAppBuild --> IosSimulatorBoot["Boot iOS Simulator using simctl"]
    IosSimulatorBoot --> IosLaunch["Install & Launch Test Apps on Simulator"]
```

Sources: [.github/workflows/06-ios-build.yml:1-193]()

---

## 7.4.7 Weekly Linux RISC-V Build and Tests

The [.github/workflows/07-linux-riscv-build.yml:1-208]() defines a scheduled weekly build and test on RISC-V Linux.

### Key Points:

- Runs on `ubuntu-24.04-riscv` runner to ensure support on RISC-V architecture ([.github/workflows/07-linux-riscv-build.yml:17-21]()).
- Steps include:
  - Source checkout with submodules ([.github/workflows/07-linux-riscv-build.yml:23-27]())
  - Install build dependencies (`ccache`, `python3-pybind11`, etc.) ([.github/workflows/07-linux-riscv-build.yml:28-42]())
  - Build with CMake using Unix Makefiles generator and `ccache` ([.github/workflows/07-linux-riscv-build.yml:49-62]())
  - Archive and upload build workspace as artifact ([.github/workflows/07-linux-riscv-build.yml:64-76]())
  - Separate jobs download the artifact and run C++ unit tests (`make unittest`) and Python tests via `pytest` ([.github/workflows/07-linux-riscv-build.yml:77-208]()).

Sources: [.github/workflows/07-linux-riscv-build.yml:1-208]()

---

## 7.4.8 Windows Build and PyPI Wheel Pipeline

Windows builds and wheel packaging are handled via [.github/workflows/build_wheel_on_windows.yml:1-199]() and [.github/workflows/05-windows-build.yml:1-166]().

### Pipeline Features:

- **Build Matrix:**  
  Supports multiple Windows runners (`windows-g9i`, `windows-2022`, `windows-2025`, `windows-11-arm`) and Python versions (3.10 through 3.14) ([.github/workflows/build_wheel_on_windows.yml:30-53](), [.github/workflows/05-windows-build.yml:16-31]()).

- **Setup & Build:**  
  - Configures MSVC environment using `ilammy/msvc-dev-cmd` and `sccache` for caching compilation output ([.github/workflows/05-windows-build.yml:53-67]()).
  - Uses `cibuildwheel` to create Python wheels, harnessing `setuptools_scm` for dynamic versioning ([.github/workflows/build_wheel_on_windows.yml:104-120]()).

- **Smoke Test & Publish:**  
  Installs the built wheel in a clean virtual environment, verifies import functionality, and optionally publishes to PyPI or TestPyPI via `twine` ([.github/workflows/build_wheel_on_windows.yml:122-189]()).

Sources: [.github/workflows/build_wheel_on_windows.yml:1-199](), [.github/workflows/05-windows-build.yml:1-166]()

---

## 7.4.9 Nightly Coverage Reporting

The nightly coverage report pipeline [.github/workflows/nightly_coverage.yml:1-102]() runs daily at midnight CST (16:00 UTC).

### Workflow:

- Checks out the `main` branch and submodules ([.github/workflows/nightly_coverage.yml:24-29]())
- Sets up Python with pip caching ([.github/workflows/nightly_coverage.yml:30-36]())
- Installs system packages including `lcov` and `libaio` ([.github/workflows/nightly_coverage.yml:48-53]())
- Builds project with `COVERAGE` build type to enable coverage instrumentation ([.github/workflows/nightly_coverage.yml:68-76]())
- Runs Python tests with coverage collection and generates `.xml` reports ([.github/workflows/nightly_coverage.yml:78-83]())
- Runs C++ tests and executes `scripts/gcov.sh` to produce `.lcov` reports filtered to `zvec` sources ([.github/workflows/nightly_coverage.yml:85-94]())
- Uploads coverage results to Codecov ([.github/workflows/nightly_coverage.yml:96-102]()).

Sources: [.github/workflows/nightly_coverage.yml:1-102]()

---

## 7.4.10 Summary Diagram: CI Pipeline Components and Codebase Relations

This diagram correlates the main GitHub Actions workflows to the codebase components and test targets they interact with.

```mermaid
graph LR
    MainCI["01-ci-pipeline.yml"] --> LintWorkflow["02-lint-check.yml"]
    MainCI --> TidyWorkflow["clang_tidy.yml"]
    MainCI --> MacLinuxBuild["03-macos-linux-build.yml"]
    MainCI --> AndroidWorkflow["04-android-build.yml"]
    MainCI --> WinWorkflow["05-windows-build.yml"]
    MainCI --> IosWorkflow["06-ios-build.yml"]
    MainCI --> RiscvWorkflow["07-linux-riscv-build.yml"]

    LintWorkflow --> SourceDir["src/ Core Source Code"]
    TidyWorkflow --> SourceDir
    MacLinuxBuild --> SourceDir
    MacLinuxBuild --> CppUnitTests["unittest target"]
    MacLinuxBuild --> PyTests["python/tests/"]
    AndroidWorkflow --> CppUnitTests
    WinWorkflow --> CppUnitTests
    WinWorkflow --> PyTests
    IosWorkflow --> CppUnitTests
    RiscvWorkflow --> CppUnitTests
    RiscvWorkflow --> PyTests
```

Sources: [.github/workflows/01-ci-pipeline.yml:1-141](), [.github/workflows/03-macos-linux-build.yml:1-215](), [.github/workflows/04-android-build.yml:1-185]()

# End of 7.4 - CI Pipelines and Code Quality

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/c++/core/main.cc](examples/c++/core/main.cc)
- [examples/c++/db/main.cc](examples/c++/db/main.cc)
- [src/db/index/storage/parquet_buffer_pool.cc](src/db/index/storage/parquet_buffer_pool.cc)
- [src/db/index/storage/parquet_buffer_pool.h](src/db/index/storage/parquet_buffer_pool.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/db/CMakeLists.txt](tests/db/CMakeLists.txt)
- [tests/db/utf8_acp/CMakeLists.txt](tests/db/utf8_acp/CMakeLists.txt)
- [tests/db/utf8_acp/acp.manifest.in](tests/db/utf8_acp/acp.manifest.in)
- [tests/db/utf8_acp/utf8_acp_test.cc](tests/db/utf8_acp/utf8_acp_test.cc)
- [tests/db/utf8_collection_test.cc](tests/db/utf8_collection_test.cc)

</details>



The `zvec` codebase employs a multi-layered testing strategy to ensure the correctness and robustness of its high-performance vector search algorithms and database engine. The overall test infrastructure spans C++ (`gtest`/`gmock`) for core algorithm and engine internals validation, and Python (`pytest`) for API-level and integration testing. These complementary test domains provide comprehensive coverage from low-level implementation details to end-user interface behaviors.

This page provides a high-level overview of how tests are organized and how they interact with the main components in both C++ and Python spaces. More detailed information is available in the child pages dedicated to each test domain and specialized testing categories.

Sources:
- [tests/CMakeLists.txt:7-16]()
- [tests/db/CMakeLists.txt:36-61]()

---

## Testing Architecture Overview

The entire testing framework is seamlessly integrated into the project’s CMake-based build system via a custom `bazel.cmake` macro layer. This macro facilitates defining test targets leveraging Google Test (`gtest`) and Google Mock (`gmock`) for C++ sources, while Python tests are managed by `pytest`.

C++ tests are organized principally in the `tests/` directory, subdivided into modules corresponding to the underlying engine layers (algorithmic cores, database segments, full-text search components, UTF-8 and ANSI code page handling, and internal utils like `ailego`). The build system automatically discovers all test source files matching `*_test.cc`, building executable `gtest` binaries with the framework and registering them for execution [tests/db/CMakeLists.txt:36-61]().

Python tests reside in the `python/tests/` directory, covering functional workflows on `Collection`, recall evaluations for ANN indices, schema and index parameter validations, embeddings, rerankers, and full-text search features.

Additionally, there is a specialized test suite for crash recovery in `tests/db/crash_recovery/`, including helper binaries for data generation and collection optimization to validate WAL and manifest replay [tests/db/CMakeLists.txt:5]().

Together, these testing domains ensure correctness, performance consistency, and crash safety across the entire stack.

Sources:
- [tests/db/CMakeLists.txt:5]()
- [tests/db/CMakeLists.txt:36-61]()

---

## C++ Unit Tests (`gtest`/`gmock`)

The C++ tests focus on validating the core database and algorithmic layers implemented in C++. They include:

- **Algorithm Tests**: Validation of core ANN index algorithms including Flat, HNSW (dense and sparse), IVF and IVF variants, Vamana, DiskANN, and RaBitQ quantizers. These tests verify streaming builders, searchers, and index lifecycle functionality. The `tests/db/CMakeLists.txt` file explicitly links various core KNN libraries to the test executables, such as `core_knn_flat`, `core_knn_hnsw`, `core_knn_ivf`, `core_knn_diskann`, and their RaBitQ and sparse variants [tests/db/CMakeLists.txt:42-49]().
- **Metric and Quantizer Validations**: Unit tests for metric computations (Euclidean, InnerProduct, Cosine) and quantization schemes including int8/int4/PQ pipelines ensure mathematical precision. The `core_metric` and `core_quantizer` libraries are linked to the C++ tests [tests/db/CMakeLists.txt:50-53]().
- **Database Segment and Collection Tests**: Covers segment lifecycle management, DML (insert, update, delete) validations, WAL durability, manifest handling, and forward stores. Includes tests of the SQL engine components and Full-Text Search subsystem integration. For example, `tests/db/utf8_collection_test.cc` tests `Collection::CreateAndOpen`, `Collection::flush`, `Collection::stats`, and `Collection::destroy` [tests/db/utf8_collection_test.cc:68-140]().
- **UTF-8 and ANSI Code Page Tests**: Targeting filesystem and path correctness across Unicode and various Windows ANSI code pages on file/directory operations to ensure cross-platform stability. The `tests/db/utf8_acp/` directory contains tests that build separate executables for different Windows ANSI code pages to verify path handling [tests/db/utf8_acp/CMakeLists.txt:37-65](). `Utf8CollectionTest` verifies collection creation, insertion, flushing, and reopening in UTF-8 paths [tests/db/utf8_collection_test.cc:68-101]().
- **ailego Util Tests**: Tests for the internal concurrency, buffer management, and SIMD acceleration utilities.

The C++ tests use mocking via `gmock` extensively, for example to isolate SQL engine query planning from storage implementations, as well as for testing index interfaces.

For detailed information and source references, see the child page: [C++ Unit Tests](#8.1).

Sources:
- [tests/db/CMakeLists.txt:42-53]()
- [tests/db/utf8_collection_test.cc:68-140]()
- [tests/db/utf8_acp/CMakeLists.txt:37-65]()

---

## Python Tests (`pytest`)

Python tests focus on the integration layer and user-facing API workflows via `pytest`. Key aspects include:

- **Collection Lifecycle and DML Operations**: Tests cover collection creation, open/close scenarios, insert/update/delete operations, flush and data persistence, and fetch semantics.
- **Recall Accuracy and Benchmarking**: Specialized tests calculate ground-truth nearest neighbors using brute-force distance algorithms and verify approximate index recall against these.
- **Schema and Index Parameter Validation**: Extensive tests verify the correctness of schema definitions, index creation, drop, and completeness statistics.
- **Embedding and Reranker Integration**: Validates dense and sparse embedding functions, third-party embedding services, and reranker implementations integrated via Python extension layers.
- **Full-Text Search and Group-By Queries**: Tests exercise complex query types combining vector similarity with text filtering and aggregation semantics.
- **DiskANN, Vamana, RaBitQ Support in Python**: Ensures bindings and usage patterns perform correctly in Python, including multi-threading and GIL release scenarios.
- **Fixtures and Test Helpers**: Provides reusable schema templates and collection fixtures for standardized setup and teardown.

These tests facilitate validation from the API perspective, enabling end-to-end verification of storage and query functionalities.

For detailed information and source references, see the child page: [Python Tests](#8.2).

Sources:
- [examples/c++/db/main.cc:168-180]()

---

## Crash Recovery Testing

Crash recovery tests are a specialized suite focusing on transactional durability and data integrity post-crash. These tests reside under `tests/db/crash_recovery/` and contain:

- Helper binaries such as `data_generator` and `collection_optimizer` which generate large data sets and execute segment optimization workflows.
- Sequences of writes and optimizations simulating crashes and validating WAL and manifest replay correctness.
- Utilities for validating the consistent recovery of IDMaps and DeleteStores.
  
Crash recovery tests ensure that the Write-Ahead Log (WAL) and manifests provide reliable, atomic recovery guarantees as specified by the engine design.

See the child page for details: [Crash Recovery Testing](#8.3).

Sources:
- [tests/db/CMakeLists.txt:5]()

---

## Testing Entity Relationship Diagram

The following diagram illustrates how the testing layers interact conceptually with the main system components, bridging natural language test concepts to concrete code entities like `CollectionImpl` and `IndexStreamer`.

"Testing Tool to Code Entity Mapping"
```mermaid
graph TD
    subgraph PythonSpace["Python Space (pytest)"]
        pytest["pytest"] --> python_tests["python/tests/"]
        python_tests --> Collection["zvec.Collection"]
        python_tests --> Doc["zvec.Doc"]
    end

    subgraph CppSpace["C++ Space (gtest/gmock)"]
        cc_test["cc_test (bazel.cmake)"] --> tests_core["tests/core/"]
        cc_test --> tests_db["tests/db/"]
        cc_test --> tests_ailego["tests/ailego/"]
        
        tests_core --> IndexStreamer["core::IndexStreamer"]
        tests_db --> CollectionImpl["db::CollectionImpl"]
        tests_db --> SegmentImpl["db::SegmentImpl"]
        tests_ailego --> ParquetBufferPool["db::ParquetBufferPool"]
    end

    Collection -- "pybind11 bindings" --> CollectionImpl
    python_tests -- "DML validation" --> Doc
    IndexStreamer -- "IndexFactory" --> SegmentImpl
    cc_test -- "bazel.cmake integration" --> tests_db
```
Sources:
- [tests/CMakeLists.txt:7-9]()
- [tests/db/CMakeLists.txt:38]()
- [src/db/index/storage/parquet_buffer_pool.h:114]()
- [src/db/index/storage/parquet_buffer_pool.cc:132]()
- [examples/c++/db/main.cc:5]()
- [examples/c++/core/main.cc:4]()

---

## Data Lifecycle in Testing

To understand typical testing workflows from schema definition to data persistence, indexing, and verification, see this sequence diagram bridging test execution flow to database operations:

"Data Lifecycle and Verification Sequence"
```mermaid
sequenceDiagram
    participant T as "Test Suite (Python/C++)"
    participant S as "zvec::CollectionSchema"
    participant C as "zvec::Collection"
    participant Seg as "zvec::SegmentImpl"
    participant FTS as "zvec::fts::FtsColumnIndexer"

    Note over T,S: "Test Setup"
    T->>S: "TestHelper::CreateNormalSchema()"
    T->>C: "Collection::CreateAndOpen(path, schema)"
    Note right of C: "e.g., Collection::CreateAndOpen(kUtf8Dir, *schema, opts)"

    Note over T,Seg: "Data Ingestion"
    T->>C: "insert documents"
    C->>Seg: "segment->Insert(doc)"
    Note right of Seg: "WAL Logging & IDMap update"
    Note right of C: "e.g., TestHelper::CollectionInsertDoc(col, 0, kDocCount)"

    Note over T,FTS: "Index Creation"
    T->>C: "create_index(column, params)"
    C->>Seg: "segment->create_fts_index()"

    Note over T,C: "Persistence & Verification"
    T->>C: "flush()"
    T->>C: "stats()"
    C-->>T: "document count & stats"
    Note right of C: "e.g., col->flush()"
    Note right of C: "e.g., col->stats()"
```
Sources:
- [tests/db/utf8_collection_test.cc:68-90]()
- [examples/c++/db/main.cc:168]()

---

## Summary and Navigation

The testing infrastructure covers a comprehensive range from unit tests of core C++ components to integration and functional tests in Python, supplemented by durability and crash recovery tests.

For deeper insights, please consult the detailed child pages:

- [C++ Unit Tests](#8.1) — Detailed documentation of C++ `gtest` suites for algorithms (HNSW, IVF, Flat, Vamana, DiskANN), metrics, database segments, and utilities.
- [Python Tests](#8.2) — Detailed documentation of Python `pytest` suites covering Collection API validation, embeddings, recall accuracy, and database features.
- [Crash Recovery Testing](#8.3) — Detailed coverage of recovery tests simulating crashes and validating Write-Ahead Log correctness.

---

# Child Pages

- [C++ Unit Tests](#8.1)
- [Python Tests](#8.2)
- [Crash Recovery Testing](#8.3)

---

Sources:  
- [tests/CMakeLists.txt:1-16]()  
- [tests/db/CMakeLists.txt:1-61]()  
- [tests/db/utf8_collection_test.cc:1-140]()  
- [tests/db/utf8_acp/utf8_acp_test.cc:1-203]()  
- [tests/db/utf8_acp/CMakeLists.txt:1-65]()  
- [src/db/index/storage/parquet_buffer_pool.h:1-148]()  
- [src/db/index/storage/parquet_buffer_pool.cc:1-152]()
- [examples/c++/db/main.cc:1-264]()
- [examples/c++/core/main.cc:1-88]()

---

# Page: C++ Unit Tests

# C++ Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/c/basic_example.c](examples/c/basic_example.c)
- [examples/c/collection_schema_example.c](examples/c/collection_schema_example.c)
- [examples/c/doc_example.c](examples/c/doc_example.c)
- [examples/c/field_schema_example.c](examples/c/field_schema_example.c)
- [examples/c/index_example.c](examples/c/index_example.c)
- [examples/c/optimized_example.c](examples/c/optimized_example.c)
- [src/ailego/math/norm2_matrix.h](src/ailego/math/norm2_matrix.h)
- [src/core/algorithm/hnsw/hnsw_dist_calculator.h](src/core/algorithm/hnsw/hnsw_dist_calculator.h)
- [src/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer.h](src/core/algorithm/hnsw_rabitq/hnsw_rabitq_streamer.h)
- [src/db/collection.cc](src/db/collection.cc)
- [src/db/index/common/delete_store.h](src/db/index/common/delete_store.h)
- [src/db/index/segment/segment.cc](src/db/index/segment/segment.cc)
- [src/db/index/segment/segment.h](src/db/index/segment/segment.h)
- [src/db/index/storage/memory_forward_store.cc](src/db/index/storage/memory_forward_store.cc)
- [src/db/index/storage/memory_forward_store.h](src/db/index/storage/memory_forward_store.h)
- [src/db/index/storage/parquet_buffer_pool.cc](src/db/index/storage/parquet_buffer_pool.cc)
- [src/db/index/storage/parquet_buffer_pool.h](src/db/index/storage/parquet_buffer_pool.h)
- [src/db/sqlengine/planner/doc_filter.cc](src/db/sqlengine/planner/doc_filter.cc)
- [tests/ailego/math/mips_euclidean_distance_matrix_fp32_test.cc](tests/ailego/math/mips_euclidean_distance_matrix_fp32_test.cc)
- [tests/ailego/math/mips_euclidean_distance_matrix_int4_test.cc](tests/ailego/math/mips_euclidean_distance_matrix_int4_test.cc)
- [tests/ailego/math/mips_euclidean_distance_matrix_int8_test.cc](tests/ailego/math/mips_euclidean_distance_matrix_int8_test.cc)
- [tests/c/CMakeLists.txt](tests/c/CMakeLists.txt)
- [tests/c/utils.c](tests/c/utils.c)
- [tests/core/algorithm/diskann/diskann_builder_test.cc](tests/core/algorithm/diskann/diskann_builder_test.cc)
- [tests/core/algorithm/hnsw/hnsw_streamer_test.cc](tests/core/algorithm/hnsw/hnsw_streamer_test.cc)
- [tests/core/algorithm/hnsw_sparse/hnsw_sparse_streamer_test.cc](tests/core/algorithm/hnsw_sparse/hnsw_sparse_streamer_test.cc)
- [tests/db/CMakeLists.txt](tests/db/CMakeLists.txt)
- [tests/db/collection_test.cc](tests/db/collection_test.cc)
- [tests/db/concurrent_read_test.cc](tests/db/concurrent_read_test.cc)
- [tests/db/index/storage/mem_store_test.cc](tests/db/index/storage/mem_store_test.cc)
- [tests/db/sqlengine/mock_segment.h](tests/db/sqlengine/mock_segment.h)
- [tests/db/utf8_acp/CMakeLists.txt](tests/db/utf8_acp/CMakeLists.txt)
- [tests/db/utf8_acp/acp.manifest.in](tests/db/utf8_acp/acp.manifest.in)
- [tests/db/utf8_acp/utf8_acp_test.cc](tests/db/utf8_acp/utf8_acp_test.cc)
- [tests/db/utf8_collection_test.cc](tests/db/utf8_collection_test.cc)

</details>



The C++ unit test suite in `zvec` is built on the **Google Test (gtest)** and **Google Mock (gmock)** frameworks. These tests validate the core components of the system, ranging from low-level SIMD math kernels and ANN algorithms to high-level database operations, SQL engine execution, and crash recovery mechanisms.

## Test Infrastructure and Patterns

The codebase follows several consistent testing patterns:
*   **Factory-based Initialization**: Tests frequently use `IndexFactory` to instantiate streamers, builders, and searchers, ensuring that the tests exercise the same plugin-loading logic used in production [tests/core/algorithm/hnsw/hnsw_streamer_test.cc:87-88]().
*   **Storage Abstraction**: Tests use `MMapFileStorage` or `BufferStorage` to simulate disk I/O and memory-mapped persistence [tests/core/algorithm/hnsw/hnsw_streamer_test.cc:96-101]().
*   **Mocking and Data Generation**: Shared utilities generate synthetic datasets (FP32, INT8, Sparse) with deterministic values for validation [tests/core/algorithm/hnsw/hnsw_streamer_test.cc:49-60]().
*   **Test Lifecycle Management**: Test fixtures manage environment setup/cleanup, such as removing temporary test directories using `zvec::test_util::RemoveTestPath` [tests/core/algorithm/hnsw/hnsw_streamer_test.cc:79-84]().

### Code Entity Mapping: Test Lifecycle
The following diagram illustrates how a typical algorithm unit test (e.g., `HnswStreamerTest`) interacts with the core framework entities.

**Algorithm Test Flow**
```mermaid
graph TD
    subgraph "Test_Suite [HnswStreamerTest]"
        A["SetUp()"] --> B["IndexFactory::CreateStreamer('HnswStreamer')"]
        B --> C["streamer->init(IndexMeta, Params)"]
        D["IndexFactory::CreateStorage('MMapFileStorage')"] --> E["storage->open(dir, true)"]
        E --> F["streamer->open(storage)"]
    end

    subgraph "Execution_Logic"
        G["streamer->add_impl(i, vec.data(), qmeta, ctx)"]
        H["streamer->search_bf_impl(vec.data(), qmeta, ctx)"]
        I["ASSERT_EQ(0, ctx->result().size())"]
        F --> G
        G --> H
        H --> I
    end

    subgraph "Cleanup_Phase"
        J["streamer->flush(0UL)"]
        K["TearDown()"]
        I --> J
        J --> K
    end
```
Sources: [tests/core/algorithm/hnsw/hnsw_streamer_test.cc:74-84](), [tests/core/algorithm/hnsw/hnsw_streamer_test.cc:86-117]()

---

## Algorithm and Interface Tests

### Dense and Sparse Streamers
Tests for `FlatStreamer`, `HnswStreamer`, and `HnswSparseStreamer` focus on the streaming ingestion path. They verify that vectors added via `add_impl` are immediately searchable or correctly persisted after a `flush` operation [tests/core/algorithm/hnsw/hnsw_streamer_test.cc:107-117]().

*   **HNSW Streamer**: `HnswStreamerTest` includes `TestAddVector` and `TestLinearSearch` to verify that vectors are correctly indexed, retrieved, and queried via brute-force validation [tests/core/algorithm/hnsw/hnsw_streamer_test.cc:86-185]().
*   **Sparse HNSW**: `HnswSparseStreamerTest` validates the sparse HNSW implementation, including `add_impl` and `search_impl` for sparse vectors (`HnswSparseStreamer`), comparing results against brute-force search to measure recall [tests/core/algorithm/hnsw_sparse/hnsw_sparse_streamer_test.cc:102-203]().
*   **Vamana (DiskANN)**: `VamanaStreamerTest` validates the Vamana graph-based algorithm, testing ingestion and approximate nearest neighbor queries against linear search baselines.
*   **DiskANN Builder**: `DiskAnnBuilderTest` verifies the `DiskAnnBuilder`'s `train` and `build` phases, ensuring correct index creation and dumping [tests/core/algorithm/diskann/diskann_builder_test.cc:75-118](). It also includes regression tests for small dataset build times (addressing lost-wakeup conditions in progress loops) and memory limit capping for PQ chunk counts [tests/core/algorithm/diskann/diskann_builder_test.cc:124-189]().

### Interface and Parameter Tests
The interface tests exercise high-level index abstractions, parameter builders, and serialization logic across various backend implementations defined in CMake targets [tests/db/CMakeLists.txt:38-60]().

Sources: [tests/core/algorithm/hnsw/hnsw_streamer_test.cc:86-185](), [tests/core/algorithm/hnsw_sparse/hnsw_sparse_streamer_test.cc:102-203](), [tests/core/algorithm/diskann/diskann_builder_test.cc:75-189](), [tests/db/CMakeLists.txt:38-60]()

---

## Database and SQL Engine Tests

### Collection and Segment Operations
*   **Collection Lifecycle**: `CollectionTest` validates `CreateAndOpen`, `Open`, and `Destroy` sequences. It also tests read-only modes and directory write-blocking scenarios using `DirectoryWriteBlockerForTest` [tests/db/collection_test.cc:68-207](). The `SetUp` and `TearDown` methods ensure clean test environments by removing directories [tests/db/collection_test.cc:70-79]().
*   **Concurrent Reads**: `ConcurrentReadTest` validates thread safety and data correctness when multiple reader threads execute `fetch()` or `query()` concurrently against an active writer performing segment switches and flushes [tests/db/concurrent_read_test.cc:104-176]().
*   **Memory Forward Store**: `MemForwardStore` tests ensure that documents are correctly inserted into the in-memory cache, converted to Arrow `RecordBatch` builders, and flushed when cache limits are reached [src/db/index/storage/memory_forward_store.cc:127-155](). It also validates `locate_single_source` for retrieving specific rows across batch boundaries [src/db/index/storage/memory_forward_store.cc:164-208]().

### SQL Engine Execution
Tests validate the query analysis and execution pipeline.
*   **Mock Segments**: `MockSegment`, `MockVectorIndexer`, and `MockInvertIndexer` isolate the SQL engine from physical storage during query execution testing, providing canned results for `Search`, `Fetch`, and inverted index lookups [tests/db/sqlengine/mock_segment.h:33-155]().
*   **Document Filters**: `DocFilter` tests evaluate inverted condition trees, forward filter expressions, and bitmap evaluations [src/db/sqlengine/planner/doc_filter.cc:24-66]().

Sources: [tests/db/collection_test.cc:68-207](), [tests/db/concurrent_read_test.cc:104-176](), [src/db/index/storage/memory_forward_store.cc:127-208](), [tests/db/sqlengine/mock_segment.h:33-155](), [src/db/sqlengine/planner/doc_filter.cc:24-66]()

---

## Crash Recovery Tests

The crash recovery suite uses separate helper binaries and deterministic data generation to simulate unexpected process termination. These tests are excluded on iOS and Windows due to POSIX process requirements.

*   **Helper Tools**:
    *   `data_generator`: Performs batch operations (insert, update, delete) with configurable delays to interrupt WAL or storage writes.
    *   `collection_optimizer`: Simulates crashes during segment merging and index optimization via the `optimize` call.
*   **Recovery Execution**: `CrashRecoveryTest` uses process execution wrappers to fork a child, wait for a specific duration, and simulate abrupt termination.
*   **Verification**: After a crash, the test verifies that `Collection::Open` correctly restores state by checking document counts and fetching previously inserted primary keys.

**Database Test Entity Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        COL["Collection"]
        SEG["Segment"]
        WAL["Write Ahead Log"]
        REC["Recovery Process"]
    end

    subgraph "Code_Entity_Space"
        COL --> C_IMPL["CollectionImpl [src/db/collection.cc]"]
        SEG --> S_IMPL["SegmentImpl [src/db/index/segment/segment.cc]"]
        WAL --> W_FILE["WalFile [src/db/index/storage/wal/wal_file.cc]"]
        REC --> R_GEN["data_generator [tests/db/crash_recovery/data_generator.cc]"]
    end
    
    C_IMPL -- "recovery() [src/db/collection.cc:174]()" --> S_IMPL
    S_IMPL -- "replays" --> W_FILE
    R_GEN -- "interrupts" --> W_FILE
```
Sources: [src/db/collection.cc:174]()

---

## Metric, Quantizer, and Turbo Tests

These tests validate the correctness and performance of distance metrics, quantization schemes, and SIMD-accelerated kernels.

*   **Metric Tests**: Distance matrix tests verify the correctness of MIPS, Squared Euclidean, and Inner Product calculations across data types (FP32, FP16, INT8, INT4) by comparing against reference implementations.
*   **Turbo Kernels**: SIMD-accelerated kernels (SSE, AVX, AVX512, NEON) are tested for vector distance calculations and quantization routines, ensuring bit-exact or precision-bounded matches against scalar baselines.
*   **Quantizer Tests**: Quantization pipeline tests ensure that vector quantizers (e.g., INT8, INT4, PQ) maintain high recall and transform vectors accurately.

Sources: [tests/db/CMakeLists.txt:38-60]()

---

## Utility Library Tests (ailego)

The `ailego` internal library includes tests for core infrastructure components:
*   **Buffer Management**: Tests validate block eviction queues and vector page tables, ensuring thread-safe access to underlying memory blocks.
*   **Clustering Algorithms**: KMeans and stratified clustering trainers are tested to verify centroid calculations for vector sets.
*   **File I/O**: Low-level file operations, locking mechanisms, and path handling are validated across cross-platform file helper tests.

Sources: [tests/db/collection_test.cc:44-46]()

---

## UTF-8 and ACP Tests

These tests ensure correct handling of character encodings, particularly for full-text search and string manipulation.
*   **UTF-8/ACP Conversion**: Tests validate conversion routines between UTF-8 and ANSI Code Page (ACP) encodings for cross-platform text processing compatibility.
*   **Test Manifests**: Manifest configuration files provide test vectors for encoding and text tokenization suites.

Sources: [tests/db/CMakeLists.txt:8]()

---

# Page: Python Tests

# Python Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/detail/fixture_helper.py](python/tests/detail/fixture_helper.py)
- [python/tests/detail/test_collection_create_and_open.py](python/tests/detail/test_collection_create_and_open.py)
- [python/tests/detail/test_collection_ddl.py](python/tests/detail/test_collection_ddl.py)
- [python/tests/detail/test_collection_dml.py](python/tests/detail/test_collection_dml.py)
- [python/tests/detail/test_collection_exception.py](python/tests/detail/test_collection_exception.py)
- [python/tests/detail/test_collection_open.py](python/tests/detail/test_collection_open.py)
- [python/tests/detail/test_collection_recall.py](python/tests/detail/test_collection_recall.py)
- [python/tests/test_collection.py](python/tests/test_collection.py)
- [python/tests/test_collection_diskann.py](python/tests/test_collection_diskann.py)
- [python/tests/test_collection_fts.py](python/tests/test_collection_fts.py)
- [python/tests/test_collection_group_by.py](python/tests/test_collection_group_by.py)
- [python/tests/test_collection_hnsw_rabitq.py](python/tests/test_collection_hnsw_rabitq.py)
- [python/tests/test_convert.py](python/tests/test_convert.py)
- [python/tests/test_doc.py](python/tests/test_doc.py)
- [python/tests/test_fts_query.py](python/tests/test_fts_query.py)
- [python/tests/test_hnsw_contiguous_memory.py](python/tests/test_hnsw_contiguous_memory.py)
- [python/tests/test_query_executor.py](python/tests/test_query_executor.py)
- [python/tests/test_vamana.py](python/tests/test_vamana.py)
- [python/zvec/executor/query_executor.py](python/zvec/executor/query_executor.py)
- [python/zvec/extension/multi_vector_reranker.py](python/zvec/extension/multi_vector_reranker.py)
- [python/zvec/model/convert.py](python/zvec/model/convert.py)
- [python/zvec/model/doc.py](python/zvec/model/doc.py)
- [python/zvec/model/param/query.py](python/zvec/model/param/query.py)
- [src/binding/python/include/python_doc.h](src/binding/python/include/python_doc.h)
- [src/binding/python/model/python_doc.cc](src/binding/python/model/python_doc.cc)
- [src/db/collection_query_internal.h](src/db/collection_query_internal.h)
- [src/db/common/typedef.h](src/db/common/typedef.h)

</details>



The Python test suite for `zvec` is located under `python/tests/` and provides comprehensive coverage for the library's Python-facing API, including collection DML/DQL/DDL/open lifecycles, recall accuracy, schema and parameter validation, embeddings and re-rankers, full-text search (FTS), group-by queries, specialized ANN indexes (DiskANN/Vamana/RaBitQ), GIL release behaviors, and global database configuration. These tests validate the `pybind11` bindings and ensure that high-level Python abstractions correctly interface with the underlying C++ engine.

Sources: [python/tests/detail/test_collection_dml.py:1-20](), [python/tests/test_vamana.py:1-53](), [python/tests/detail/test_db_config.py:1-33](), [python/tests/detail/fixture_helper.py:1-53]()

---

## Test Suite Structure and Fixtures

The test suite is organized into functional areas, utilizing `pytest` as the primary test runner. It leverages a set of specialized helper modules for document generation, distance verification, schema construction, and platform checks.

### Core Functional Areas
*   **Collection DML/DQL/DDL**: Tests for Data Manipulation Language (`insert`, `update`, `upsert`, `delete`, `fetch`), Data Query Language (vector search, filtering), and Data Definition Language (`create_and_open`, `open`, `destroy`, `flush`, `close`, index creation/dropping) [python/tests/detail/test_collection_dml.py:5-16](), [python/tests/detail/test_collection_ddl.py:21-65](), [python/tests/detail/test_collection_open.py:110-176]().
*   **Recall Accuracy**: Validates the retrieval quality of approximate nearest neighbor (ANN) indices (HNSW, IVF, Vamana) against exact brute-force results generated in Python [python/tests/detail/test_collection_recall.py:15-40](), [python/tests/detail/test_collection_recall.py:88-122]().
*   **Schema & Parameters**: Ensures validation of `CollectionSchema`, `FieldSchema`, and various `IndexParam` subclasses [python/tests/test_params.py:54-206](), [python/tests/test_vamana.py:150-194]().
*   **Database Config**: Tests global system initialization, memory limits, and logging configurations via `zvec.init()` [python/tests/detail/test_db_config.py:72-130](). These tests often run in subprocesses to ensure clean global state [python/tests/detail/test_db_config.py:35-62]().
*   **Embeddings and Re-rankers**: Evaluates dense/sparse embedding function protocols and built-in re-rankers (`RrfReRanker`, `WeightedReRanker`, `CallbackReRanker`) within `QueryExecutor` [python/zvec/executor/query_executor.py:105-189](), [python/tests/test_query_executor.py:165-201]().
*   **FTS and Group-By**: Validates full-text search syntax (`query_string`, `match_string`), tokenization, and grouped aggregation via `GroupResult` [python/tests/test_fts_query.py:23-105](), [python/zvec/model/doc.py:191-201]().
*   **DiskANN, Vamana, and RaBitQ**: Specialized tests for HNSW-RaBitQ quantization [python/tests/test_collection_hnsw_rabitq.py:169-209](), Vamana (DiskANN) index construction [python/tests/test_vamana.py:144-180](), and IVF-RaBitQ parameters [python/tests/test_params.py:209-215]().

### Support Utilities & Fixtures
*   `fixture_helper.py`: Provides reusable `pytest` fixtures (`basic_schema`, `full_schema`, `full_schema_new`) and platform detection flags like `DISKANN_SUPPORTED` [python/tests/detail/fixture_helper.py:1-12](), [python/tests/detail/fixture_helper.py:58-125]().
*   `doc_helper.py`: Utilities for generating synthetic documents and verifying field-level equality [python/tests/detail/doc_helper.py:1-1]().
*   `distance_helper.py`: Python-based implementations of distance metrics (L2, IP, Cosine) used to verify C++ search results [python/tests/detail/distance_helper.py:1-1]().

Sources: [python/tests/detail/fixture_helper.py:1-125](), [python/tests/test_fts_query.py:23-105](), [python/zvec/model/doc.py:191-201]()

---

## Data Flow: Search Accuracy (Recall) Testing

Recall tests compare the results of approximate nearest neighbor (ANN) searches against a "Ground Truth" generated by exact linear scans.

### Ground Truth Generation
The system uses `compute_exact_similarity_scores` to compute exact similarities in Python [python/tests/detail/test_collection_recall.py:88-122](). It handles different sorting orders based on `MetricType`:
*   **L2/Cosine**: Ascending order (smaller distance is better) [python/tests/detail/test_collection_recall.py:102-111]().
*   **IP**: Descending order (larger inner product is better) [python/tests/detail/test_collection_recall.py:113-115]().

### Precision Handling
For `MetricType.COSINE` with `DataType.VECTOR_FP16`, tests implement clamping and filtering to handle floating-point precision errors [python/tests/detail/test_collection_recall.py:118-121](), [python/tests/detail/test_collection_recall.py:150-154]().

### Recall Flow: Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RequestRecallTest"]
        B["GenerateGroundTruth"]
        C["ExecuteAnnQuery"]
        D["CompareResults"]
    end

    subgraph "CodeEntitySpace"
        A1["python/tests/detail/test_collection_recall.py"]
        B1["compute_exact_similarity_scores()"]
        C1["zvec.Collection.query()"]
        D1["get_ground_truth_map()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    
    B1 -- "Uses" --> E1["python/tests/detail/distance_helper.py"]
    C1 -- "Calls" --> F1["zvec.model.Collection.query"]
    D1 -- "Calls" --> B1
```
Sources: [python/tests/detail/test_collection_recall.py:88-207]()

---

## Parameter, Schema, and Query Execution Validation

Tests ensure that parameters passed from Python are correctly typed and that attributes are protected as read-only.

### Index Parameter Tests
Each `IndexParam` subclass is tested for default values and custom configuration:
*   **HnswIndexParam**: Validates `m`, `ef_construction`, and `quantize_type` [python/tests/test_params.py:84-94]().
*   **IVFIndexParam**: Validates `n_list`, `metric_type`, and `quantize_type` [python/tests/test_params.py:175-181]().
*   **VamanaIndexParam**: Validates `max_degree`, `search_list_size`, `alpha`, and `saturate_graph` [python/tests/test_vamana.py:147-158]().
*   **IvfRabitqIndexParam**: Validates `total_bits`, `nlist`, and `sample_count` [python/tests/test_params.py:209-215]().
*   **InvertIndexParam**: Validates `enable_range_optimization` and `enable_extended_wildcard` [python/tests/test_params.py:54-58]().
*   **FlatIndexParam**: Validates `metric_type`, `quantize_type`, and `use_contiguous_memory` [python/tests/test_params.py:138-145]().

### Full-Text Search (FTS) Validation
The `Query` dataclass includes validation for FTS parameters [python/zvec/model/param/query.py:49-101](). Tests ensure that `query_string` and `match_string` are mutually exclusive [python/zvec/model/param/query.py:158-162]() and that FTS cannot be combined with vector search in a single `Query` object [python/zvec/model/param/query.py:151-155]().

### Query Execution Routing
The `QueryExecutor` handles single-query vs multi-query routing [python/zvec/executor/query_executor.py:104-133](). Single queries are sent as `_SearchQuery` objects directly to C++ [python/zvec/executor/query_executor.py:134-144](), while multi-queries are batched into `_MultiQuery` with re-ranker strategies (`RrfReRanker`, `WeightedReRanker`, `CallbackReRanker`) [python/zvec/executor/query_executor.py:146-189]().

### Parameter & Query Mapping: Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "PythonParametersAndQueries"
        P1["HnswIndexParam"]
        P2["VamanaIndexParam"]
        P3["Fts"]
        P4["QueryContext"]
        P5["QueryExecutor"]
    end

    subgraph "CppInternalClasses"
        C1["zvec::HnswIndexParams"]
        C2["zvec::VamanaIndexParams"]
        C3["zvec::FtsParams"]
        C4["zvec::_MultiQuery"]
        C5["zvec::_Collection"]
    end

    subgraph "TestFiles"
        T1["python/tests/test_params.py"]
        T2["python/tests/test_vamana.py"]
        T3["python/tests/test_fts_query.py"]
        T4["python/tests/test_query_executor.py"]
    end

    P1 -- "Binds to" --> C1
    P2 -- "Binds to" --> C2
    P3 -- "Binds to" --> C3
    P4 -- "Assembles" --> C4
    P5 -- "Dispatches to" --> C5
    
    T1 -- "Tests" --> P1
    T2 -- "Tests" --> P2
    T3 -- "Tests" --> P3
    T4 -- "Tests" --> P4
    T4 -- "Tests" --> P5
```
Sources: [python/tests/test_params.py:54-206](), [python/tests/test_vamana.py:144-212](), [python/zvec/model/param/query.py:33-101](), [python/zvec/executor/query_executor.py:104-189]()

---

## Database Config and Initialization

System configuration is managed via the `GlobalConfig` singleton, exposed to Python for process-wide settings.

### Global Configuration Lifecycle
`GlobalConfig` can only be initialized once per process [src/db/common/config.cc:120-125](). The `initialize` method validates the `ConfigData` structure, ensuring values like `memory_limit_bytes` and `query_thread_count` are valid [src/db/common/config.cc:46-88]().

### Configurable Parameters and Validation
*   **Memory Limit**: Validated against `MIN_MEMORY_LIMIT_BYTES` and system limits detected via `CgroupUtil` [src/db/common/config.cc:47-55](). Python tests verify that setting limits below 100MB raises a `RuntimeError` [python/tests/detail/test_db_config.py:134-137]().
*   **Threads**: `query_thread_count` and `optimize_thread_count` must be greater than zero [src/db/common/config.cc:58-60](). Python tests ensure `ValueError` is raised for invalid counts [python/tests/detail/test_db_config.py:168-174]().
*   **Logging**: Supports `LogType.CONSOLE` and `LogType.FILE`. File logging requires a non-empty `log_dir` and `log_basename` [src/db/common/config.cc:90-103](). Python tests verify log file creation [python/tests/detail/test_db_config.py:85-115]().
*   **Scan Ratios**: `invert_to_forward_scan_ratio` must be in the range `[0, 1]` [src/db/common/config.cc:63-67](). Python tests validate this range [python/tests/detail/test_db_config.py:207-212]().

Sources: [src/db/common/config.cc:33-118](), [python/tests/detail/test_db_config.py:72-212](), [tests/db/common/config_test.cc:32-60]()

---

## Subsystem Test Details

### Collection Open/Close and Lifecycle (`test_collection_open.py`)
This test file focuses on the lifecycle management of `Collection` objects, covering `zvec.create_and_open()`, `zvec.open()`, `Collection.close()`, and `Collection.destroy()` [python/tests/detail/test_collection_open.py:82-108]().
*   **Idempotency and Resource Release**: `test_close_is_idempotent` verifies calling `close()` multiple times is safe [python/tests/detail/test_collection_open.py:156-176](). `test_close_releases_collection_for_reopen` ensures closing a collection releases underlying file locks, allowing it to be reopened even if Python references to the C++ object persist [python/tests/detail/test_collection_open.py:111-148](). Operations on a closed collection's native handle fail gracefully with a `ValueError` [python/tests/detail/test_collection_open.py:151-152]().
*   **Path Handling**: `INVALID_PATH_LIST` tests error handling for non-existent or malformed directories [python/tests/detail/test_collection_open.py:29-34]().

### Document Model (`test_doc.py`)
Tests both the Python-level `Doc` class and the underlying C++ `_Doc` object exposed via `pybind11`:
*   **Python `Doc`**: Tests initialization with single, hybrid, and multi-vectors, including automatic conversion of `numpy.ndarray` to Python lists [python/tests/test_doc.py:33-95]().
*   **C++ `_Doc`**: Directly tests setting and getting primary keys, scores, and scalar field types (string, bool, int, float, array types) [python/tests/test_doc.py:104-278](). It ensures `nullable` constraints are respected, raising `ValueError` if `None` is set on a non-nullable field [python/tests/test_doc.py:124-126]().

### Vamana Index (`test_vamana.py`)
Validates the Python bindings and end-to-end functionality of the Vamana (DiskANN) index:
*   **Surface Tests**: Verifies default values, custom construction, `to_dict` serialization, `__repr__`, and `pickle` round-trip for `VamanaIndexParam` [python/tests/test_vamana.py:150-212]().
*   **End-to-End**: Builds a collection with a Vamana index, inserts documents, and performs top-k queries across writer segments and optimized persisted segments [python/tests/test_vamana.py:220-300]().

Sources: [python/tests/detail/test_collection_open.py:21-176](), [python/tests/test_doc.py:33-278](), [python/tests/test_vamana.py:150-300]()

---

# Page: Crash Recovery Testing

# Crash Recovery Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ailego/io/file.cc](src/ailego/io/file.cc)
- [src/ailego/utility/file_helper.cc](src/ailego/utility/file_helper.cc)
- [src/db/common/file_helper.cc](src/db/common/file_helper.cc)
- [src/db/common/logger.h](src/db/common/logger.h)
- [src/db/index/common/version_manager.cc](src/db/index/common/version_manager.cc)
- [src/db/index/common/version_manager.h](src/db/index/common/version_manager.h)
- [src/db/index/storage/store_helper.h](src/db/index/storage/store_helper.h)
- [src/db/sqlengine/parser/zvec_parser.cc](src/db/sqlengine/parser/zvec_parser.cc)
- [src/include/zvec/ailego/utility/file_helper.h](src/include/zvec/ailego/utility/file_helper.h)
- [tests/android_gmock_main.cc](tests/android_gmock_main.cc)
- [tests/android_gtest_main.cc](tests/android_gtest_main.cc)
- [tests/db/crash_recovery/CMakeLists.txt](tests/db/crash_recovery/CMakeLists.txt)
- [tests/db/crash_recovery/collection_optimizer.cc](tests/db/crash_recovery/collection_optimizer.cc)
- [tests/db/crash_recovery/data_generator.cc](tests/db/crash_recovery/data_generator.cc)
- [tests/db/crash_recovery/optimize_recovery_test.cc](tests/db/crash_recovery/optimize_recovery_test.cc)
- [tests/db/crash_recovery/utility.h](tests/db/crash_recovery/utility.h)
- [tests/db/crash_recovery/write_recovery_test.cc](tests/db/crash_recovery/write_recovery_test.cc)
- [tests/db/index/column/inverted_column/inverted_column_indexer_bool_test.cc](tests/db/index/column/inverted_column/inverted_column_indexer_bool_test.cc)
- [tests/db/index/common/version_manager_test.cc](tests/db/index/common/version_manager_test.cc)

</details>



This page details the crash recovery testing infrastructure within the zvec codebase, specifically focusing on the `tests/db/crash_recovery` directory. The primary purpose of these tests is to validate the durability and consistency of the zvec database when unexpected termination (crashes) occurs during write operations or optimization processes. This involves simulating crashes and then verifying that the database can be reopened successfully and that data integrity is maintained through WAL (Write-Ahead Log) and manifest replay mechanisms.

Sources:
- [tests/db/crash_recovery/CMakeLists.txt:1-84]()
- [tests/db/crash_recovery/write_recovery_test.cc:1-199]()
- [tests/db/crash_recovery/collection_optimizer.cc:1-139]()
- [tests/db/crash_recovery/utility.h:1-191]()
- [tests/db/crash_recovery/data_generator.cc:1-194]()
- [tests/db/crash_recovery/optimize_recovery_test.cc:1-210]()

## Test Infrastructure Overview

The crash recovery tests are implemented in C++ using the Google Test framework. They rely on helper binaries to simulate concurrent operations and crashes. The core idea is to:
1. Perform a series of write or optimization operations using a helper process.
2. Forcefully terminate this helper process at a critical point to simulate a crash.
3. Attempt to reopen the zvec collection in the main test process.
4. Verify the state of the collection (e.g., document count, data integrity) after recovery.

The tests are designed to be skipped on iOS and Windows platforms due to limitations with POSIX process APIs like `fork()`, `execvp()`, and `kill()` which are crucial for simulating crashes [tests/db/crash_recovery/CMakeLists.txt:4-9]().

Sources:
- [tests/db/crash_recovery/CMakeLists.txt:1-84]()

### Helper Binaries

Two key helper binaries are used:

* `data_generator`: This executable is responsible for performing various write operations (`insert`, `upsert`, `update`, `delete`) on a zvec collection [tests/db/crash_recovery/data_generator.cc:31-36](). It supports a `--version` argument to generate deterministic document content for updates and upserts [tests/db/crash_recovery/data_generator.cc:53]().
* `collection_optimizer`: This executable opens an existing zvec collection and triggers an `optimize` operation [tests/db/crash_recovery/collection_optimizer.cc:88-107]().

These binaries are built as part of the test suite but are excluded from the `ALL` target to prevent them from being built unnecessarily during a full project build [tests/db/crash_recovery/CMakeLists.txt:53-54](), [tests/db/crash_recovery/CMakeLists.txt:63-64]().

Sources:
- [tests/db/crash_recovery/CMakeLists.txt:53-64]()
- [tests/db/crash_recovery/CMakeLists.txt:63-64]()
- [tests/db/crash_recovery/collection_optimizer.cc:88-107]()
- [tests/db/crash_recovery/data_generator.cc:31-36]()
- [tests/db/crash_recovery/data_generator.cc:53]()

#### `data_generator` Implementation Details

The `data_generator` binary takes command-line arguments for the collection path, start and end document IDs, the operation to perform, and a version number [tests/db/crash_recovery/data_generator.cc:40-54](). It opens the specified zvec collection [tests/db/crash_recovery/data_generator.cc:151-163]() and then iterates through the document ID range, creating `zvec::Doc` objects using `zvec::CreateTestDoc` [tests/db/crash_recovery/data_generator.cc:179-180]() and performing the specified operation in batches [tests/db/crash_recovery/data_generator.cc:184-190]().

The `CreateTestDoc` helper function [tests/db/crash_recovery/utility.h:87-155]() generates documents with a variety of field types (int32, int64, float, string, bool, array_int32, array_string, dense_fp32_vector, sparse_fp32_vector) and deterministic values based on the `doc_id` and `version` parameters. This determinism is crucial for verifying data integrity after recovery.

Sources:
- [tests/db/crash_recovery/data_generator.cc:40-54]()
- [tests/db/crash_recovery/data_generator.cc:151-163]()
- [tests/db/crash_recovery/data_generator.cc:179-180]()
- [tests/db/crash_recovery/data_generator.cc:184-190]()
- [tests/db/crash_recovery/utility.h:87-155]()

#### `collection_optimizer` Implementation Details

The `collection_optimizer` binary takes a single command-line argument: `--path` to the collection [tests/db/crash_recovery/collection_optimizer.cc:32-33](). It opens the collection [tests/db/crash_recovery/collection_optimizer.cc:88-98]() and then calls `collection->optimize(zvec::OptimizeOptions{2})` [tests/db/crash_recovery/collection_optimizer.cc:107]().

Sources:
- [tests/db/crash_recovery/collection_optimizer.cc:32-33]()
- [tests/db/crash_recovery/collection_optimizer.cc:88-98]()
- [tests/db/crash_recovery/collection_optimizer.cc:107]()

### Process Execution and Crash Simulation

The `ExecuteProcess` function [tests/db/crash_recovery/write_recovery_test.cc:56-135]() and `ExecuteOptimizer` [tests/db/crash_recovery/optimize_recovery_test.cc:53-117]() handle process spawning and signal injection.

**On POSIX systems (Linux/macOS):**
1. It `fork()`s a child process [tests/db/crash_recovery/write_recovery_test.cc:101]().
2. The child process uses `execvp()` to execute the helper binary [tests/db/crash_recovery/write_recovery_test.cc:118]().
3. If `kill_after_seconds` is specified, the parent process waits for that duration [tests/db/crash_recovery/write_recovery_test.cc:125]() and sends `SIGKILL` using `kill()` [tests/db/crash_recovery/write_recovery_test.cc:126]().
4. The parent calls `waitpid()` and verifies that the child was terminated by a signal [tests/db/crash_recovery/write_recovery_test.cc:127-128]().

**On Windows:**
1. `CreateProcessA` spawns the helper binary [tests/db/crash_recovery/write_recovery_test.cc:67-70]().
2. If simulated crash is requested, `TerminateProcess()` is invoked on the process handle [tests/db/crash_recovery/write_recovery_test.cc:79-82]().

Sources:
- [tests/db/crash_recovery/optimize_recovery_test.cc:53-117]()
- [tests/db/crash_recovery/write_recovery_test.cc:56-135]()

### Diagram: Crash Simulation Workflow

Title: "Crash Simulation Process Flow"
```mermaid
graph TD
    Main[MainTestProcess] --> ShouldCrash{ShouldCrash?}
    ShouldCrash -- Yes --> Sleep[SleepForNSeconds]
    ShouldCrash -- No --> Wait[WaitForChildExit]
    Sleep --> Kill[SendSIGKILLOrTerminateProcess]
    Kill --> Wait
    Wait --> CheckStatus[VerifyExitStatus]
    CheckStatus -- CrashExpected --> AssertCrash[AssertTerminatedBySignalOrNonZero]
    CheckStatus -- NormalExpected --> AssertNormal[AssertNormalExitCodeZero]
    Main --> Fork[ForkChildProcess]
    Fork --> ChildExec[ChildExecvpHelperBinary]
    ChildExec --> ChildOps[PerformDatabaseOperations]
    ChildOps -- CrashPoint --> Kill
    ChildOps -- NormalCompletion --> Wait
```
Sources:
- [tests/db/crash_recovery/optimize_recovery_test.cc:53-117]()
- [tests/db/crash_recovery/write_recovery_test.cc:56-135]()

## Write Recovery Tests (`write_recovery_test.cc`)

The `write_recovery_test.cc` file contains tests that simulate crashes during various write operations.

### `CrashRecoveryTest` Fixture

The `CrashRecoveryTest` class [tests/db/crash_recovery/write_recovery_test.cc:151-161]() manages test setup and teardown:
* `SetUp()`: Cleans up the test directory (`./write_recovery_test_db`) and locates the `data_generator` binary [tests/db/crash_recovery/write_recovery_test.cc:154-155]().
* `TearDown()`: Removes the test directory after execution [tests/db/crash_recovery/write_recovery_test.cc:159]().

Sources:
- [tests/db/crash_recovery/write_recovery_test.cc:151-161]()

### Test Cases

* `BasicInsertAndReopen`: Validates normal execution by inserting 5000 documents, closing the collection, reopening it, and asserting the expected document count [tests/db/crash_recovery/write_recovery_test.cc:164-179]().
* `CrashRecoveryDuringInsertion`: Inserts 10,000 documents via `data_generator`, terminates it after 5 seconds, and verifies successful reopening and data retention [tests/db/crash_recovery/write_recovery_test.cc:182-199]().
* Additional tests cover upserts, updates, deletes, and mixed operations under abrupt process termination.

Sources:
- [tests/db/crash_recovery/write_recovery_test.cc:164-199]()

## Optimize Recovery Tests (`optimize_recovery_test.cc`)

The `optimize_recovery_test.cc` file validates recovery when a crash interrupts segment consolidation or index optimization.

### `OptimizeRecoveryTest` Fixture

* `SetUp()`: Prepares the test directory (`./optimize_recovery_test_db`) and locates `collection_optimizer` [tests/db/crash_recovery/optimize_recovery_test.cc:131-141]().
* `TearDown()`: Cleans up database artifacts [tests/db/crash_recovery/optimize_recovery_test.cc:139]().

Sources:
- [tests/db/crash_recovery/optimize_recovery_test.cc:131-141]()

### Test Cases

* `CrashDuringOptimize`: Inserts 50,000 documents in batches, launches `collection_optimizer`, crashes it after 4 seconds, and reopens the collection to verify full data integrity, search functionality, and subsequent write availability [tests/db/crash_recovery/optimize_recovery_test.cc:145-210]().

Sources:
- [tests/db/crash_recovery/optimize_recovery_test.cc:145-210]()

## WAL/Manifest Replay Validation and Utilities

Crash recovery relies heavily on the underlying `VersionManager::Recovery` and manifest codec infrastructure [src/db/index/common/version_manager.cc:37-111](). When a collection is opened, it decodes the manifest file and replays active WAL logs to recover unpersisted states.

The `utility.h` file [tests/db/crash_recovery/utility.h:1-191]() provides:
* `CreateTestSchema`: Returns a predefined schema containing scalar, array, dense vector, and sparse vector fields [tests/db/crash_recovery/utility.h:38-65]().
* `CreateTestDoc`: Generates deterministic document instances [tests/db/crash_recovery/utility.h:87-155]().
* `LocateBinary`: Resolves binary paths using environment overrides like `TEST_BINARY_DIR` [tests/db/crash_recovery/utility.h:167-191]().

Sources:
- [src/db/index/common/version_manager.cc:37-111]()
- [tests/db/crash_recovery/utility.h:1-191]()

### Diagram: Data Flow in Crash Recovery Testing

Title: "Crash Recovery Data Flow"
```mermaid
graph TD
    subgraph TestExecution
        TestMain[MainTestProcess] --> CreateCol[CreateCollection]
        CreateCol --> LaunchHelper[LaunchHelperBinary]
        LaunchHelper --> CheckCrash{SimulateCrash?}
        CheckCrash -- Yes --> KillHelper[KillHelperProcess]
        CheckCrash -- No --> NormalExit[HelperExitsNormally]
        KillHelper --> ReopenCol[ReopenCollection]
        NormalExit --> ReopenCol
        ReopenCol --> Validate[ValidateDataIntegrity]
    end

    subgraph HelperProcess
        HelperStart[HelperStart] --> OpenCol[OpenCollection]
        OpenCol --> OpType{OperationType?}
        OpType -- WriteOps --> CallWrite[CallCollectionWriteMethods]
        OpType -- Optimize --> CallOpt[CallCollectionOptimize]
        CallWrite --> WriteWAL[WriteToWAL]
        CallOpt --> WriteWAL
        WriteWAL --> MemUpdate[UpdateInMemoryState]
        MemUpdate --> Flush[FlushToDisk]
        Flush --> Manifest[UpdateManifest]
    end

    subgraph RecoveryPhase
        OpenAPI[CollectionOpen] --> ReadManifest[ReadManifestVersion]
        ReadManifest --> FindState[IdentifyConsistentState]
        FindState --> ReplayWAL[ReplayWALEntries]
        ReplayWAL --> RebuildMem[RebuildInMemoryState]
        RebuildMem --> CheckSeg[VerifySegmentConsistency]
        CheckSeg --> Ready[CollectionReady]
    end

    LaunchHelper -- "Executes" --> HelperStart
    ReopenCol -- "Triggers" --> OpenAPI
    Validate -- "Uses" --> Ready
```
Sources:
- [tests/db/crash_recovery/collection_optimizer.cc:1-139]()
- [tests/db/crash_recovery/data_generator.cc:1-194]()
- [tests/db/crash_recovery/optimize_recovery_test.cc:1-210]()
- [tests/db/crash_recovery/write_recovery_test.cc:1-199]()

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binding/c/c_api.cc](src/binding/c/c_api.cc)
- [src/include/zvec/c_api.h](src/include/zvec/c_api.h)
- [tests/c/c_api_test.c](tests/c/c_api_test.c)
- [tests/db/iterator_test.cc](tests/db/iterator_test.cc)

</details>



The **C API** provides a C-compatible Foreign Function Interface (FFI) layer for the `zvec` engine [src/include/zvec/c_api.h:15-47](). It is designed to enable integration with various programming languages (such as Rust, Go, or Java) and to provide a stable binary interface (ABI) for applications that cannot link directly against the C++ codebase.

The C API follows the **Opaque Pointer Pattern**, where internal C++ objects like `Collection`, `Doc`, and `Schema` are exposed as pointers to incomplete struct types (e.g., `zvec_collection_t`) [src/include/zvec/c_api.h:388-388](). This ensures that the internal memory layout of C++ classes remains hidden from the caller, maintaining binary compatibility across versions.

Sources: [src/include/zvec/c_api.h:15-47](), [src/include/zvec/c_api.h:388-388]()

### System Architecture: C FFI Bridge

The following diagram illustrates how the C API acts as a thin wrapper over the core C++ subsystems, translating C-style calls and data structures into their C++ equivalents.

**Diagram: "C API Entity Mapping"**
```mermaid
graph TD
    subgraph "C_API_Layer [src/include/zvec/c_api.h]"
        zvec_collection_t["zvec_collection_t"]
        zvec_doc_t["zvec_doc_t"]
        zvec_collection_schema_t["zvec_collection_schema_t"]
        zvec_vector_query_t["zvec_vector_query_t"]
        zvec_index_params_t["zvec_index_params_t"]
        zvec_field_schema_t["zvec_field_schema_t"]
        zvec_log_config_t["zvec_log_config_t"]
        zvec_doc_iterator_t["zvec_doc_iterator_t"]
    end

    subgraph "CPP_Core_Layer [src/binding/c/c_api.cc]"
        Collection["zvec::Collection"]
        Doc["zvec::Doc"]
        CollectionSchema["zvec::CollectionSchema"]
        SearchQuery["zvec::SearchQuery"]
        IndexParams["zvec::IndexParams"]
        FieldSchema["zvec::FieldSchema"]
        LogConfig["zvec::LogConfig"]
        DocIterator["zvec::DocIterator"]
    end

    zvec_collection_t -->|wraps| Collection
    zvec_doc_t -->|wraps| Doc
    zvec_collection_schema_t -->|wraps| CollectionSchema
    zvec_vector_query_t -->|wraps| SearchQuery
    zvec_index_params_t -->|wraps| IndexParams
    zvec_field_schema_t -->|wraps| FieldSchema
    zvec_log_config_t -->|wraps| LogConfig
    zvec_doc_iterator_t -->|wraps| DocIterator
```
Sources: [src/include/zvec/c_api.h:388-388](), [src/include/zvec/c_api.h:601-601](), [src/binding/c/c_api.cc:34-40]()

### Key Components and Lifecycle

The C API manages the global lifecycle of the library and individual database objects through a set of initialization and destruction functions.

*   **Global Lifecycle**: The library requires explicit initialization via `zvec_initialize` and shutdown via `zvec_shutdown` to manage global resources like thread pools and logging [src/binding/c/c_api.cc:145-146]().
*   **Opaque Handles**: Most API functions operate on handles. For example, `zvec_collection_t` represents an open collection [src/include/zvec/c_api.h:388-388](), and `zvec_doc_t` represents a single document unit [src/include/zvec/c_api.h:601-601]().
*   **Error Handling**: Errors are managed via thread-local storage using `last_error_message` and `last_error_details` [src/binding/c/c_api.cc:149-151](). Users can retrieve detailed error messages using `zvec_get_last_error` [src/include/zvec/c_api.h:147-147]() or `zvec_get_last_error_details` [src/include/zvec/c_api.h:138-139](). The C API also provides macros like `ZVEC_CHECK_NOTNULL` and `ZVEC_TRY_RETURN_NULL` to simplify error propagation and exception handling from the underlying C++ layer [src/binding/c/c_api.cc:46-143]().
*   **Memory Management**: Every `create` function has a corresponding `destroy` or `free` function (e.g., `zvec_doc_create` and `zvec_doc_destroy`). The library provides `zvec_free` for memory allocated by the API that must be returned to the caller [src/include/zvec/c_api.h:258-258]().
*   **Iteration**: The API supports document iteration through `zvec_doc_iterator_t`, which wraps the C++ `DocIterator` to provide snapshot-isolated traversal of collection segments [tests/db/iterator_test.cc:75-75]().

**Diagram: "Document Ingestion Workflow"**
```mermaid
sequenceDiagram
    participant App as "C Application [tests/c/c_api_test.c]"
    participant C_API as "zvec_c_api [src/binding/c/c_api.cc]"
    participant CPP as "zvec::Collection [src/db/collection.h]"

    App->>C_API: "zvec_doc_create()"
    C_API->>CPP: "new zvec::Doc()"
    App->>C_API: "zvec_doc_add_field_by_value()"
    App->>C_API: "zvec_collection_insert()"
    C_API->>CPP: "Collection::insert()"
    CPP-->>C_API: "WriteResults"
    C_API-->>App: "ZVEC_OK"
```
Sources: [src/binding/c/c_api.cc:145-151](), [src/include/zvec/c_api.h:138-147](), [src/include/zvec/c_api.h:258-258](), [tests/db/iterator_test.cc:75-75]()

### Library Distribution

The C API is typically built as a **FAT shared library** (`libzvec_c_api.so` or `zvec_c_api.dll`). The build system uses visibility controls and linker scripts to ensure only designated C symbols are exposed.

| Feature | Description |
| :--- | :--- |
| **Visibility** | Symbols are controlled via `ZVEC_EXPORT` and `ZVEC_CALL` macros, ensuring correct visibility on Linux (GCC/Clang) and Windows (MSVC) [src/include/zvec/c_api.h:27-43](). |
| **Linkage** | Supports both static and dynamic linking via `ZVEC_BUILD_SHARED` and `ZVEC_USE_SHARED` macros [src/include/zvec/c_api.h:28-34](). |
| **Export Map** | Linker scripts define the exact global symbol list for the shared library. |
| **Platform** | Compatible with Linux, macOS, and Windows [src/include/zvec/c_api.h:27-43](). |
| **Version Info** | Provides semantic versioning (Major, Minor, Patch) and compatibility checks [src/include/zvec/c_api.h:54-98](). |
| **Testing** | Verified via comprehensive C test suites in `tests/c/c_api_test.c` covering versioning, error handling, and configuration [tests/c/c_api_test.c:92-153](). |

Sources: [src/include/zvec/c_api.h:27-43](), [tests/c/c_api_test.c:92-153]()

---

### Child Pages

- **[C API Reference](#9.1)**
  Detailed reference for all functions including global lifecycle (`zvec_initialize`), collection DDL/DML/DQL, document field manipulation (`zvec_doc_add_field_by_value`), and the error handling system. For details, see [C API Reference](#9.1).
- **[C API Examples and Integration](#9.2)**
  Practical guides on building the library and walking through example programs like `basic_example.c` and `index_example.c` for schema definition, HNSW/IVF index configuration, and batch document insertion. For details, see [C API Examples and Integration](#9.2).

---

# Page: C API Reference

# C API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binding/c/c_api.cc](src/binding/c/c_api.cc)
- [src/db/common/concurrent_roaring_bitmap.h](src/db/common/concurrent_roaring_bitmap.h)
- [src/db/common/error_code.cc](src/db/common/error_code.cc)
- [src/db/common/error_code.h](src/db/common/error_code.h)
- [src/db/common/rocksdb_context.cc](src/db/common/rocksdb_context.cc)
- [src/db/common/utils.h](src/db/common/utils.h)
- [src/include/zvec/c_api.h](src/include/zvec/c_api.h)
- [src/include/zvec/db/options.h](src/include/zvec/db/options.h)
- [tests/c/c_api_test.c](tests/c/c_api_test.c)
- [tests/db/iterator_test.cc](tests/db/iterator_test.cc)

</details>



The purpose of this section is to document all `zvec_*` functions provided by the C-compatible Foreign Function Interface (FFI) layer (`src/include/zvec/c_api.h`). This includes library version management, global initialization and shutdown, log/config data structures, string and array helpers, collection DDL/DML/DQL operations, doc iterators, document/field APIs, index parameter setters, error handling details, and memory management semantics.

---

## Global Lifecycle and Versioning

Before executing database operations, the library environment must be initialized. The C API provides version introspection and semantic version verification macros.

### Key Functions
- `zvec_initialize`: Initializes global runtime state, including logging and thread pools [src/binding/c/c_api.cc:170-185]().
- `zvec_shutdown`: Gracefully tears down global states and reclaims shared resources [src/binding/c/c_api.cc:187-202]().
- `zvec_get_version`: Returns the detailed version string (e.g. `base_version-git_info (built time)`) [src/include/zvec/c_api.h:54-63]().
- `zvec_check_version`: Validates semantic compatibility against major, minor, and patch numbers [src/include/zvec/c_api.h:66-76]().
- `zvec_get_version_major`, `zvec_get_version_minor`, `zvec_get_version_patch`: Returns individual version digits [src/include/zvec/c_api.h:78-99]().

**Sources:** [src/include/zvec/c_api.h:51-100](), [src/binding/c/c_api.cc:164-245](), [tests/c/c_api_test.c:92-131]()

---

## Error Handling Pattern

The C API implements thread-local error context storage. Most operations return a `zvec_error_code_t` or a pointer (returning `NULL` on failure), while detailed diagnostics (file, line, function, message) are logged to thread-local variables.

| Function | Description |
| :--- | :--- |
| `zvec_get_last_error` | Copies the last error message string for the current thread (caller must free via `zvec_free`) [src/include/zvec/c_api.h:142-147](). |
| `zvec_get_last_error_details` | Populates a `zvec_error_details_t` structure containing code, message, file name, and line number [src/include/zvec/c_api.h:124-139](). |
| `zvec_clear_error` | Clears thread-local error flags [src/include/zvec/c_api.h:150-153](). |

The underlying implementation uses macros such as `SET_LAST_ERROR` [src/binding/c/c_api.cc:46-47]() and `ZVEC_TRY_RETURN_NULL` [src/binding/c/c_api.cc:94-107]() to capture standard C++ exceptions and map them into `zvec_error_code_t` enums [src/include/zvec/c_api.h:108-120]().

**Sources:** [src/include/zvec/c_api.h:102-153](), [src/binding/c/c_api.cc:39-163](), [tests/c/c_api_test.c:133-153]()

---

## Collection DDL (Data Definition Language)

Collections are configured via `zvec_collection_schema_t`, containing zero or more `zvec_field_schema_t` structures, augmented with `zvec_index_params_t` for vector or inverted indexing.

### DDL Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Table["CollectionSchema"]
        Col["FieldSchema"]
        Idx["IndexParams"]
    end

    subgraph "CodeEntitySpace"
        CS["zvec_collection_schema_t"]
        FS["zvec_field_schema_t"]
        IP["zvec_index_params_t"]
        CO["CollectionOptions"]
    end

    Table --> CS
    Col --> FS
    Idx --> IP
    
    CS -- "zvec_collection_schema_add_field" --> FS
    FS -- "zvec_field_schema_set_index_params" --> IP
    CS -- "zvec_collection_create_and_open" --> DB["zvec_collection_t"]
    CO -- "zvec_collection_create_and_open" --> DB
```
Sources: [src/include/zvec/c_api.h:425-780](), [src/binding/c/c_api.cc:418-633](), [src/binding/c/c_api.h:841-850]()

### Key DDL Functions
- `zvec_collection_schema_create`: Allocates a new schema container [src/binding/c/c_api.cc:630-633]().
- `zvec_field_schema_create`: Defines a field with a specified data type (e.g., `ZVEC_DATA_TYPE_VECTOR_FP32`) [src/binding/c/c_api.cc:537-542]().
- `zvec_index_params_create`: Instantiates index configuration parameters (`HNSW`, `IVF`, `FLAT`, `INVERT`, `DISKANN`) [src/binding/c/c_api.cc:420-423]().
- `zvec_index_params_set_hnsw_params`: Configures HNSW hyperparameters such as `M` and `efConstruction` [src/binding/c/c_api.cc:460-466]().
- `zvec_collection_create_and_open`: Serializes schema, provisions storage, and opens the collection handle [src/binding/c/c_api.cc:841-850]().

**Sources:** [src/include/zvec/c_api.h:425-780](), [src/binding/c/c_api.cc:418-633](), [tests/c/c_api_test.c:40-53](), [src/binding/c/c_api.cc:944-954]()

---

## DML and Document API

Data ingestion relies on the `zvec_doc_t` container to bundle primary keys, scalar fields, and dense/sparse vector representations.

### Document Ingestion Data Flow
```mermaid
sequenceDiagram
    participant App as "C Application"
    participant Doc as "zvec_doc_t"
    participant Coll as "zvec_collection_t"
    
    App->>Doc: zvec_doc_create()
    App->>Doc: zvec_doc_add_field_by_value("id", ZVEC_DATA_TYPE_INT64, ...)
    App->>Doc: zvec_doc_add_field_by_value("vector", ZVEC_DATA_TYPE_VECTOR_FP32, ...)
    App->>Coll: zvec_collection_insert(docs, count, ...)
    Note over Coll: WAL Logging & Segment Update
    App->>Coll: zvec_collection_flush()
    Note over Coll: Persistence to Disk
```
Sources: [src/include/zvec/c_api.h:920-1120](), [src/binding/c/c_api.cc:1134-1240](), [src/binding/c/c_api.cc:903-942]()

### Document Operations
- **Creation**: `zvec_doc_create()` allocates a document container [src/binding/c/c_api.cc:1134-1137]().
- **Field Assignment**: `zvec_doc_add_field_by_value` populates specific typed fields [src/binding/c/c_api.cc:1186-1193]().
- **Batch Insertion**: `zvec_collection_insert` performs bulk writes [src/binding/c/c_api.cc:903-912]().
- **Deletion**: `zvec_collection_delete` removes documents by primary key [src/binding/c/c_api.cc:937-942]().

**Sources:** [src/include/zvec/c_api.h:920-1120](), [src/binding/c/c_api.cc:1134-1240](), [src/binding/c/c_api.cc:903-942]()

---

## DQL (Data Query Language) and Iterators

Queries are dispatched via search query structures, while iterators allow sequential collection scans.

### Iterator Architecture
```mermaid
graph LR
    subgraph "C API"
        IT["zvec_doc_iterator_t"]
        NEXT["zvec_doc_iterator_next"]
    end

    subgraph "C++ Internal"
        DCI["zvec::DocIterator"]
        IMPL["DocIterator::Impl"]
        READER["arrow::RecordBatchReader"]
        SEG["zvec::Segment"]
    end

    IT -- "wraps" --> DCI
    DCI -- "uses" --> IMPL
    IMPL -- "manages" --> READER
    IMPL -- "references" --> SEG
    NEXT -- "calls" --> DCI_NEXT["DocIterator::next()"]
```
Sources: [src/db/doc_iterator.cc:146-213](), [src/db/doc_iterator_internal.h:34-80](), [src/binding/c/c_api.cc:977-987]()

### Query and Iterator Functions
- `zvec_collection_query`: Executes similarity or hybrid queries, returning a `zvec_query_result_t` [src/binding/c/c_api.cc:956-963]().
- `zvec_collection_create_iterator`: Constructs a `zvec_doc_iterator_t` for full scans [src/binding/c/c_api.cc:977-987]().
- `zvec_doc_iterator_next`: Advances the snapshot iterator to return the next `zvec_doc_t` [src/db/doc_iterator.cc:156-213]().

**Sources:** [src/include/zvec/c_api.h:1125-1250](), [src/binding/c/c_api.cc:956-1080](), [src/db/doc_iterator.cc:146-213]()

---

## Memory Management Patterns

The C API enforces strict ownership rules:
1. **Creation/Destruction Symmetry**: Objects allocated with `_create` or `_open` must be freed using matching `_destroy` or `_close` functions [src/binding/c/c_api.cc:873-878]().
2. **Opaque Pointers**: Types like `zvec_collection_t` wrap internal C++ namespaces behind transparent pointers [src/binding/c/c_api.cc:31-38]().
3. **Caller-Owned Buffers**: Functions returning allocated strings (e.g., error messages) require explicit cleanup via `zvec_free()` [src/include/zvec/c_api.h:147-148]().

| Type | Allocation Function | Deallocation Function |
| :--- | :--- | :--- |
| `zvec_collection_t` | `zvec_collection_open` | `zvec_collection_destroy` |
| `zvec_doc_t` | `zvec_doc_create` | `zvec_doc_destroy` |
| `zvec_query_result_t`| `zvec_collection_query` | `zvec_query_result_destroy` |
| `char*` (Error msg) | `zvec_get_last_error` | `zvec_free` |
| `zvec_collection_schema_t` | `zvec_collection_schema_create` | `zvec_collection_schema_destroy` |

**Sources:** [src/include/zvec/c_api.h:218-350](), [src/binding/c/c_api.cc:1242-1258](), [tests/c/c_api_test.c:39-52]()

---

# Page: C API Examples and Integration

# C API Examples and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/bazel.cmake](cmake/bazel.cmake)
- [cmake/version.cmake](cmake/version.cmake)
- [examples/c++/CMakeLists.txt](examples/c++/CMakeLists.txt)
- [examples/c/basic_example.c](examples/c/basic_example.c)
- [examples/c/collection_schema_example.c](examples/c/collection_schema_example.c)
- [examples/c/diskann_example.c](examples/c/diskann_example.c)
- [examples/c/doc_example.c](examples/c/doc_example.c)
- [examples/c/field_schema_example.c](examples/c/field_schema_example.c)
- [examples/c/index_example.c](examples/c/index_example.c)
- [examples/c/optimized_example.c](examples/c/optimized_example.c)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ailego/CMakeLists.txt](src/ailego/CMakeLists.txt)
- [src/binding/CMakeLists.txt](src/binding/CMakeLists.txt)
- [src/binding/c/CMakeLists.txt](src/binding/c/CMakeLists.txt)
- [src/core/algorithm/diskann/CMakeLists.txt](src/core/algorithm/diskann/CMakeLists.txt)
- [tests/ailego/io/io_backend_test.cc](tests/ailego/io/io_backend_test.cc)
- [tests/c/CMakeLists.txt](tests/c/CMakeLists.txt)
- [tests/c/utils.c](tests/c/utils.c)
- [tests/core/algorithm/diskann/CMakeLists.txt](tests/core/algorithm/diskann/CMakeLists.txt)
- [tests/core/algorithm/diskann/diskann_searcher_test.cc](tests/core/algorithm/diskann/diskann_searcher_test.cc)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)

</details>



This page provides a technical walkthrough of the C API example programs located in `examples/c/` and the integration strategies used to provide a portable, high-performance vector database interface for C-based environments. The C API acts as a thin wrapper around the C++ `zvec_db` and `zvec_core` subsystems, utilizing the opaque pointer pattern for memory safety and ABI stability.

## Integration and Build Strategy

The `zvec` project employs a **FAT Shared Library** strategy for its C API (`zvec_c_api.so`) to ensure maximum portability across different Linux distributions, macOS, and Windows. This approach bundles all internal static libraries and third-party dependencies into a single binary artifact.

### FAT Shared Library (`zvec_c_api`)
The build system, defined in `src/binding/c/CMakeLists.txt`, configures the `zvec_c_api` target to compile a shared library using whole-archive extraction [src/binding/c/CMakeLists.txt:52-146]().
*   **Internal Libraries:** Whole-archive linking extracts all object files from `zvec`, `zvec_core`, `zvec_ailego`, and `zvec_turbo` [src/binding/c/CMakeLists.txt:94-143]().
*   **Platform Specifics:** On Linux/Unix, it links against `Threads::Threads` and `${CMAKE_DL_LIBS}` [src/binding/c/CMakeLists.txt:144-146](). On macOS, it uses `-Wl,-force_load` [src/binding/c/CMakeLists.txt:112-128](). On Windows (MSVC), it uses `/WHOLEARCHIVE:` [src/binding/c/CMakeLists.txt:94-110]().
*   **Portability:** The build system attempts to statically link `libstdc++` and `libgcc` on Linux when available to avoid host runtime mismatches [src/binding/c/CMakeLists.txt:149-187]().
*   **Symbol Visibility:** C++ symbols are hidden by default via `CXX_VISIBILITY_PRESET hidden`, exporting strictly the `zvec_*` C API functions [src/binding/c/CMakeLists.txt:58-65]().

**C API Execution Flow**
```mermaid
graph TD
    subgraph "ApplicationSpace[C]"
        CApp["basic_example.c"] -- "zvec_collection_insert()" --> FFILayer["src/binding/c/c_api.cc"]
    end

    subgraph "FATLibrary[zvec_c_api.so]"
        FFILayer -- "ZVEC_TRY_RETURN_ERROR" --> ZvecColl["zvec::Collection"]
        ZvecColl -- "Internal Logic" --> ZvecCore["zvec::core::Index"]
        ZvecColl -- "Persistence" --> ZvecDB["zvec::db::SQLEngine"]
    end
```
Sources: [examples/c/basic_example.c:180-181](), [src/binding/c/CMakeLists.txt:52-55](), [src/CMakeLists.txt:112-119]()

---

## Example Walkthroughs (`examples/c/`)

The repository includes explicit C programs demonstrating each layer of functionality.

### 1. Basic Operations (`basic_example.c`)
Demonstrates the foundational lifecycle: library initialization, schema definition, document construction, batch insertion, and synchronous querying.
*   **Schema Creation:** Instantiates a collection schema via `zvec_collection_schema_create()` [examples/c/basic_example.c:76-77]().
*   **Field Mapping:** Configures inverted indexes for string/ID fields and HNSW indexes for vector fields [examples/c/basic_example.c:90-126]().
*   **Lifecycle Execution:** Creates, opens, populates, and destroys collection resources [examples/c/basic_example.c:140-195]().

Sources: [examples/c/basic_example.c:38-195]()

### 2. Collection Schema Management (`collection_schema_example.c`)
Focuses on DDL configurations, segment size tuning, and metadata persistence parameters.
*   **Segment Boundary:** Uses `zvec_collection_schema_set_max_doc_count_per_segment()` to dictate segment splits [tests/c/utils.c:48]().
*   **Collection Options:** Sets runtime configurations through `zvec_collection_options_create()` [examples/c/diskann_example.c:140-144]().

Sources: [examples/c/collection_schema_example.c:44-127](), [tests/c/utils.c:48]()

### 3. Field Schema Management (`field_schema_example.c`)
Demonstrates multi-type field definitions, nullability attributes, and index algorithm bindings.
*   **Type Coverage:** Maps scalar types (`ZVEC_DATA_TYPE_INT32`, `STRING`, `FLOAT`, `BOOL`) and vector dimensions [tests/c/utils.c:112-170]().
*   **Index Binding:** Associates `zvec_index_params_t` configurations with specific `zvec_field_schema_t` targets [tests/c/utils.c:72-96]().

Sources: [examples/c/field_schema_example.c:38-193](), [tests/c/utils.c:112-170]()

### 4. Index Parameters (`index_example.c` & `diskann_example.c`)
Configures specific search algorithm parameters and quantization techniques.
*   **HNSW Parameters:** Sets graph connectivity (`M`) and construction depth (`efConstruction`) via `zvec_index_params_set_hnsw_params()` [tests/c/utils.c:58]().
*   **Metric Types:** Selects distance metrics such as `ZVEC_METRIC_TYPE_L2`, `ZVEC_METRIC_TYPE_IP`, and `ZVEC_METRIC_TYPE_COSINE` [examples/c/diskann_example.c:108]().
*   **DiskANN Index:** `diskann_example.c` demonstrates `ZVEC_INDEX_TYPE_DISKANN`, configuring `max_degree`, `list_size`, and `pq_chunk_num` for large-scale disk-resident search [examples/c/diskann_example.c:102-118]().

Sources: [examples/c/index_example.c:52-152](), [examples/c/diskann_example.c:102-126](), [tests/c/utils.c:51-64]()

### 5. Document Handling (`doc_example.c`)
Covers scalar data insertion, pointer extraction, and schema field validation.
*   **Document API:** Constructs records using `zvec_doc_create()` and populates fields using value-passing bindings [examples/c/basic_example.c:148-181]().
*   **Field Retrieval:** Extracts data pointers and values via `zvec_doc_get_field_value_basic()` [examples/c/doc_example.c:158-209]().

Sources: [examples/c/doc_example.c:42-209]()

### 6. Optimized Processing (`optimized_example.c`)
Highlights production-grade batching and memory-mapped file options.
*   **Batch Operations:** Executes bulk insertions with `zvec_collection_insert()` [examples/c/optimized_example.c:195-197]().
*   **Segment Optimization:** Triggers background compaction and merging via `zvec_collection_optimize()` [examples/c/optimized_example.c:215-226]().

Sources: [examples/c/optimized_example.c:113-230]()

---

## Code Entity Mapping

The following diagram bridges the C API boundary types to their underlying C++ implementations in `zvec_db` and `zvec_core`.

**C API to C++ Entity Mapping**
```mermaid
classDiagram
    class ZvecCollectionT["zvec_collection_t"] {
        <<Opaque Pointer>>
    }
    class ZvecDocT["zvec_doc_t"] {
        <<Opaque Pointer>>
    }
    class ZvecCollectionSchemaT["zvec_collection_schema_t"] {
        <<Opaque Pointer>>
    }
    class ZvecIndexParamsT["zvec_index_params_t"] {
        <<Opaque Pointer>>
    }

    class Collection["zvec::Collection"] {
        <<C++ Internal>>
    }
    class Doc["zvec::Doc"] {
        <<C++ Internal>>
    }
    class CollectionSchema["zvec::CollectionSchema"] {
        <<C++ Internal>>
    }
    class IndexParams["zvec::IndexParams"] {
        <<C++ Internal>>
    }

    ZvecCollectionT --|> Collection : "Wraps"
    ZvecDocT --|> Doc : "Wraps"
    ZvecCollectionSchemaT --|> CollectionSchema : "Wraps"
    ZvecIndexParamsT --|> IndexParams : "Wraps"

    ZvecCollectionCreateAndOpen["zvec_collection_create_and_open"] ..> ZvecCollectionCreateAndOpenCpp["zvec::Collection::create_and_open"] : "Dispatches"
    ZvecDocAddFieldByValue["zvec_doc_add_field_by_value"] ..> ZvecDocSetCpp["zvec::Doc::set"] : "Dispatches"
    ZvecCollectionInsert["zvec_collection_insert"] ..> ZvecCollectionInsertCpp["zvec::Collection::insert"] : "Dispatches"
```
Sources: [examples/c/basic_example.c:116-181](), [src/binding/c/c_api.cc:150-161](), [src/binding/c/c_api.cc:200-220]()

## Integration Summary

| Feature Category | Implementation Mechanism | Code Pointer |
| :--- | :--- | :--- |
| **Library Linking** | Link against `zvec_c_api` fat library using whole-archive extraction | [src/binding/c/CMakeLists.txt:94-187]() |
| **Error Handling** | Inspect `zvec_error_code_t` return values; fetch message strings via `zvec_get_last_error()` | [examples/c/basic_example.c:44-54]() |
| **Memory Lifecycle** | Explicit resource management pairing every `_create()` call with a matching `_destroy()` | [examples/c/basic_example.c:185-195]() |
| **Runtime Validation** | Verify ABI and runtime version compatibility using `zvec_get_version()` | [examples/c/optimized_example.c:58-60]() |

Sources: [src/binding/c/CMakeLists.txt:94-187](), [examples/c/basic_example.c:44-195](), [examples/c/optimized_example.c:58-60]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/test_embedding.py](python/tests/test_embedding.py)
- [python/tests/test_params.py](python/tests/test_params.py)
- [python/tests/test_schema.py](python/tests/test_schema.py)
- [python/zvec/model/param/__init__.pyi](python/zvec/model/param/__init__.pyi)
- [src/binding/python/model/param/python_param.cc](src/binding/python/model/param/python_param.cc)
- [src/core/algorithm/flat_sparse/flat_sparse_streamer.cc](src/core/algorithm/flat_sparse/flat_sparse_streamer.cc)
- [src/core/algorithm/flat_sparse/flat_sparse_utility.h](src/core/algorithm/flat_sparse/flat_sparse_utility.h)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_builder_entity.cc](src/core/algorithm/hnsw_sparse/hnsw_sparse_builder_entity.cc)
- [src/core/interface/index.cc](src/core/interface/index.cc)
- [src/core/interface/index_param.cc](src/core/interface/index_param.cc)
- [src/db/collection.cc](src/db/collection.cc)
- [src/db/common/constants.h](src/db/common/constants.h)
- [src/db/index/column/vector_column/engine_helper.hpp](src/db/index/column/vector_column/engine_helper.hpp)
- [src/db/index/common/delete_store.h](src/db/index/common/delete_store.h)
- [src/db/index/common/schema.cc](src/db/index/common/schema.cc)
- [src/db/index/common/type_helper.h](src/db/index/common/type_helper.h)
- [src/db/index/segment/segment.cc](src/db/index/segment/segment.cc)
- [src/db/index/segment/segment.h](src/db/index/segment/segment.h)
- [src/db/index/storage/memory_forward_store.cc](src/db/index/storage/memory_forward_store.cc)
- [src/db/index/storage/memory_forward_store.h](src/db/index/storage/memory_forward_store.h)
- [src/db/sqlengine/planner/doc_filter.cc](src/db/sqlengine/planner/doc_filter.cc)
- [src/include/zvec/core/interface/index_param.h](src/include/zvec/core/interface/index_param.h)
- [src/include/zvec/core/interface/index_param_builders.h](src/include/zvec/core/interface/index_param_builders.h)
- [src/include/zvec/db/index_params.h](src/include/zvec/db/index_params.h)
- [tests/core/interface/index_interface_test.cc](tests/core/interface/index_interface_test.cc)
- [tests/db/collection_test.cc](tests/db/collection_test.cc)
- [tests/db/concurrent_read_test.cc](tests/db/concurrent_read_test.cc)
- [tests/db/index/common/schema_test.cc](tests/db/index/common/schema_test.cc)
- [tests/db/index/storage/mem_store_test.cc](tests/db/index/storage/mem_store_test.cc)
- [tests/db/sqlengine/mock_segment.h](tests/db/sqlengine/mock_segment.h)

</details>



This page provides definitions and technical context for the domain-specific terminology, core classes, abbreviations, and architectural concepts used within the `zvec` codebase.

## System Architecture Overview

The following diagram maps high-level conceptual terms to their primary implementation entities in the C++, Python, and C layers.

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Conceptual_Space"
        A["Collection"]
        B["Segment"]
        C["Vector_Index"]
        D["Scalar_Index_/_FTS"]
        E["Quantization"]
        F["Document"]
    end

    subgraph "Code_Entity_Space_(C++)"
        A1["CollectionImpl"]
        B1["SegmentImpl"]
        C1["HnswStreamer_/_IVFBuilder_/_VamanaStreamer"]
        D1["InvertedColumnIndexer_/_FtsColumnIndexer"]
        E1["RaBitQ_/_FP16_/_INT8_/_INT4"]
        F1["Doc"]
    end

    subgraph "Code_Entity_Space_(Python/C)"
        A2["zvec.Collection"]
        F2["zvec.Doc"]
        A3["zvec_collection_t"]
        F3["zvec_doc_t"]
    end

    A <--> A1
    A1 <--> A2
    A1 <--> A3
    B <--> B1
    C <--> C1
    D <--> D1
    E <--> E1
    F <--> F1
    F1 <--> F2
    F1 <--> F3
    B1 --- F1
```
Sources: [src/db/collection.cc:70-80](), [src/db/index/segment/segment.cc:80-110]()

---

## Core Definitions and Classes

### Collection
The top-level logical container for data in `zvec`. It is defined by a `CollectionSchema` and manages multiple **Segments**. It provides the primary interface for DML and DQL operations.
*   **Implementation**: `CollectionImpl` [src/db/collection.cc:70-80]() (C++).
*   **Lifecycle**: Operations include `insert` [src/db/collection.cc:119-120](), `query` [src/db/collection.cc:129-131](), and `flush` [src/db/collection.cc:89]().
*   **Storage**: Persisted to a directory path provided during creation [src/db/collection.cc:74-75]().

Sources: [src/db/collection.cc:70-131]()

### Segment
A horizontal partition of a Collection. `zvec` uses a segmented architecture where data is written to segments that can be later merged or compacted via `optimize`.
*   **Implementation**: `SegmentImpl` [src/db/index/segment/segment.cc:80-110]() (C++).
*   **Management**: Handled via segment managers and versioning controls.

Sources: [src/db/index/segment/segment.cc:80-110]()

### IDMap
A mapping component that translates logical document keys or internal sequence assignments to physical storage addresses within segments.
*   **Implementation**: `IDMap` [src/db/collection.cc:47]() interface.

Sources: [src/db/collection.cc:47]()

### DeleteStore
A component responsible for tracking deleted documents within a segment using bitmap or roaring structures to filter out dropped records during scans and vector searches.
*   **Implementation**: `DeleteStore` [src/db/collection.cc:46]() interface.

Sources: [src/db/collection.cc:46]()

### IndexMeta
A metadata structure that describes the properties of an index, such as its data type, dimension, and metric type. It is crucial for the `zvec_core` layer to correctly initialize and manage index instances.
*   **Implementation**: `core::IndexMeta` [src/include/zvec/core/interface/index_param.h:59]() (aliased as `IndexMeta`).
*   **Usage**: Used by `Index::ParseMetricName` [src/core/interface/index.cc:91-129]() and `Index::CreateAndInitMetric` [src/core/interface/index.cc:131-150]() to configure metrics.

Sources: [src/include/zvec/core/interface/index_param.h:59-62](), [src/core/interface/index.cc:91-150]()

### Streamer
An abstraction in the `zvec_core` layer responsible for providing data access streams to index builders and searchers.
*   **Implementation**: `core::IndexStreamer` [src/core/interface/index.cc:83-85]().
*   **Usage**: `Index::index_searcher()` [src/core/interface/index.cc:83-85]() returns a streamer instance.

Sources: [src/core/interface/index.cc:81-89]()

### Reformer
A component that transforms vector data, often as part of a pre-processing or quantization pipeline (such as rotation or normalization), to improve search efficiency or reduce error.
*   **Implementation**: Initialized via `Index::CreateAndInitConverterReformer` [src/core/interface/index.cc:153-209]().

Sources: [src/core/interface/index.cc:153-209]()

### Converter
A component responsible for converting vector data between different formats or data types (e.g., FP32 to FP16, INT8, or quantized representations) during index ingestion or search.
*   **Implementation**: Initialized via `Index::CreateAndInitConverterReformer` [src/core/interface/index.cc:153-209]().

Sources: [src/core/interface/index.cc:153-209]()

### DocIterator
A mechanism for streaming full-collection document traversal across C++, C, and Python bindings, allowing batch iteration over records.
*   **Implementation**: `DocIterator` [src/db/collection.cc:34]() and its internal implementation.
*   **Usage**: `CollectionImpl::create_iterator` [src/db/collection.cc:141-143]() creates an iterator.

Sources: [src/db/collection.cc:34](), [src/db/collection.cc:141-143]()

---

## Vector Search & Quantization Concepts

### RaBitQ
An error-correction based binary/compact quantization technique for fast distance estimation and memory compression in high-dimensional vector spaces.
*   **Implementation**: Configured via `IVFRabitqIndexParam` [tests/core/interface/index_interface_test.cc:158-168]() and `HnswRabitqIndexParam` [python/zvec/model/param/__init__.pyi:23]().
*   **Flags**: Controlled by build-time flags such as `RABITQ_SUPPORTED` [src/db/index/segment/segment.cc:40]().

Sources: [src/db/index/segment/segment.cc:40-42](), [tests/core/interface/index_interface_test.cc:157-176]()

### PQ-INT8
Product Quantization combined with 8-bit integer quantization codes. A specific configuration of `PqQuantizerParam` [src/include/zvec/core/interface/index_param.h:162-175]() where vectors are divided into chunks and quantized.
*   **Implementation**: `PqQuantizerParam` [src/include/zvec/core/interface/index_param.h:162-175]().

Sources: [src/include/zvec/core/interface/index_param.h:162-175]()

### DiskANN
A disk-resident Approximate Nearest Neighbor (ANN) algorithm designed for large-scale vector search where high-dimensional vectors reside on disk while compressed vectors or graph structures are kept in memory.
*   **Implementation**: `DiskAnnIndexParam` [python/zvec/model/param/__init__.pyi:140-174]().

Sources: [python/zvec/model/param/__init__.pyi:140-174]()

### io_uring backend
A high-performance asynchronous I/O interface provided by the Linux kernel, utilized by storage engines and DiskANN reader paths to reduce system call overhead during vector fetching.
*   **Implementation**: Storage and I/O options in `StorageOptions` [src/include/zvec/core/interface/index_param.h:40-52]().

Sources: [src/include/zvec/core/interface/index_param.h:40-52]()

---

## Subsystem Terminology & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **WAL** | Write-Ahead Log: Guarantees durability by logging write operations prior to memory/index application. | [src/db/index/storage/wal/wal_file.h:1]() |
| **FTS** | Full-Text Search: Native keyword-based search and tokenization on string fields. | [src/db/index/column/fts_column/fts_column_indexer.h:1]() |
| **BM25** | Best Match 25: Scoring function used during FTS execution to rank document relevance. | [src/db/index/column/fts_column/fts_indexer.h:1]() |
| **turbo** | The `zvec_turbo` library providing SIMD-accelerated distance kernels and quantizers. | [src/turbo/turbo.cc:1]() |
| **ailego** | The `zvec_ailego` utility library providing concurrency primitives, file helpers, and logging. | [src/db/collection.cc:27-32]() |
| **manifest** | Persistent metadata file recording collection schema, active segments, and global states. | [src/db/index/common/meta.h:1]() |
| **VersionManager** | Component coordinating atomic version transitions across segment snapshots and writes. | [src/db/index/common/version_manager.h:1]() |

Sources: [src/db/collection.cc:27-32](), [src/db/index/common/meta.h:1](), [src/db/index/common/version_manager.h:1](), [src/db/index/storage/wal/wal_file.h:1]()

---

## Memory & Storage Management

`zvec` employs memory backend abstractions to balance performance and resource limits across storage tiers.

### Memory Backend Mapping

```mermaid
graph TD
    subgraph "Memory_Backend_Space"
        A["kMMAP"]
        B["kBufferPool"]
        C["kMemory"]
    end

    subgraph "Implementation_Entities"
        A1["MmapForwardStore"]
        B1["BufferPoolForwardStore"]
        C1["MemoryForwardStore"]
    end

    subgraph "Consumer_Space"
        E["SegmentImpl"]
        F["VectorColumnIndexer"]
    end

    A --> A1
    B --> B1
    C --> C1
    A1 --> E
    B1 --> E
    C1 --> E
    E --> F
```
Sources: [src/db/index/segment/segment.cc:56-60](), [src/db/index/segment/segment.cc:152-168]()

---

## Internal Constants

| Constant | Purpose | Code Pointer |
| :--- | :--- | :--- |
| `MAX_DIMENSION` | Maximum supported dimension limit for dense vector fields (65536). | [src/include/zvec/core/interface/index_param.h:31]() |
| `RABITQ_SUPPORTED` | Build-time conditional compilation flag for RaBitQ hardware acceleration. | [src/db/index/segment/segment.cc:40]() |

Sources: [src/include/zvec/core/interface/index_param.h:31](), [src/db/index/segment/segment.cc:40]()