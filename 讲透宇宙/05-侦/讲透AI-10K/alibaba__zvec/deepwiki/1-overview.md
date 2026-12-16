<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/zvec · page 1 Overview · fetched 2026-11-19 -->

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

